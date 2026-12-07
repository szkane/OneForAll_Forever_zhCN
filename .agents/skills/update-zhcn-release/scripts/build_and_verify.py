#!/usr/bin/env python3
"""Rebuild zhCN.lua and Names_zhCN.lua, update README.md, and verify integrity."""

import argparse
import json
import pathlib
import re
import sys

ENTRY_RE = re.compile(r'^(\s*)\[("(?:[^"\\]|\\.)*")\]\s*=\s*("(?:[^"\\]|\\.)*")(,?\s*(?:--.*)?)$')
TABLE_RE = re.compile(r'\[("(?:[^"\\]|\\.)*")\]\s*=\s*("(?:[^"\\]|\\.)*")')
# Match real printf-style specifiers (avoiding literal "20% durability" or "0 % hidden")
FMT_RE = re.compile(r"%(?:%|[+\-#0]*(?:\d+)?(?:\.\d+)?[diouxXeEfFgGsq])")


def parse_lua_table(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")
    return {m.group(1): m.group(2) for m in TABLE_RE.finditer(text)}


def sanitize_lua_val(raw_val: str) -> str:
    s = raw_val.replace("\r\n", "\\n").replace("\n", "\\n")
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            out.append(c)
            out.append(s[i + 1])
            i += 2
        elif c == '"':
            out.append('\\"')
            i += 1
        else:
            out.append(c)
            i += 1
    return '"' + "".join(out) + '"'


def read_toc_version(toc_path: pathlib.Path) -> str:
    m = re.search(r"^##\s*Version:\s*(.+?)\s*$", toc_path.read_text(encoding="utf-8"), re.MULTILINE)
    if not m:
        raise RuntimeError(f"Could not find ## Version in {toc_path}")
    return m.group(1).strip()


def rebuild_zhcn_ui(locales_dir: pathlib.Path, version: str, new_ui: dict):
    zh_old = parse_lua_table(locales_dir / "zhCN.lua")
    de_lines = (locales_dir / "deDE.lua").read_text(encoding="utf-8").splitlines()

    out_lines = []
    kept = 0
    added = 0
    missing = []

    for idx, line in enumerate(de_lines):
        if idx == 0 and line.startswith("--"):
            out_lines.append(f"-- Simplified Chinese (zhCN, {version}). Key = the English text in the code, value = Chinese.")
            continue
        if idx == 1 and line.startswith("--"):
            out_lines.append("-- The table is only made when Chinese is chosen (Locales/Locale.lua).")
            continue
        if "FLT.LOCALES.deDE" in line:
            out_lines.append(line.replace("FLT.LOCALES.deDE", "FLT.LOCALES.zhCN"))
            continue
        m = ENTRY_RE.match(line)
        if m:
            indent, key_lua, _, trailing = m.group(1), m.group(2), m.group(3), m.group(4)
            if key_lua in zh_old:
                val_lua = zh_old[key_lua]
                kept += 1
            elif key_lua in new_ui:
                val_lua = sanitize_lua_val(new_ui[key_lua])
                added += 1
            else:
                missing.append(key_lua)
                val_lua = key_lua
            out_lines.append(f"{indent}[{key_lua}] = {val_lua}{trailing}")
        else:
            out_lines.append(line)

    (locales_dir / "zhCN.lua").write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    return kept, added, missing


def rebuild_names_zhcn(locales_dir: pathlib.Path, version: str, new_names: dict):
    zh_old = parse_lua_table(locales_dir / "Names_zhCN.lua")
    merged = dict(zh_old)
    added = 0
    for k, v in new_names.items():
        if k not in merged:
            merged[k] = sanitize_lua_val(v)
            added += 1

    lines = [
        "local _, FLT = ...",
        f"-- QuestieDB + WoW Forever {version} - complete generated names table for zhCN.",
        "-- Names of quests, NPCs, objects, items, bosses, trainers and flight spots in zhCN.",
        "-- Made into a table only when this language is chosen (Locales/Locale.lua FLT.Name).",
        "FLT.NAME_LOCALES = FLT.NAME_LOCALES or {}",
        "FLT.NAME_LOCALES.zhCN = function() return {",
    ]
    for k in sorted(merged.keys()):
        lines.append(f"[{k}]={merged[k]},")
    lines.append("} end")
    lines.append("")

    (locales_dir / "Names_zhCN.lua").write_text("\n".join(lines), encoding="utf-8")
    return len(zh_old), added, len(merged)


def update_readme(readme_path: pathlib.Path, version: str, ui_total: int, names_total: int):
    text = readme_path.read_text(encoding="utf-8")
    ui_str = f"{ui_total:,}"
    names_str = f"{names_total:,}"

    text = re.sub(r"(当前同步版本：\*\*v)[0-9.]+(\*\*)", rf"\g<1>{version}\g<2>", text)
    text = re.sub(r"(Current synced version: \*\*v)[0-9.]+(\*\*)", rf"\g<1>{version}\g<2>", text)
    text = re.sub(r"(完整翻译全部 \*\*)[0-9,]+( 条\*\*插件界面词条)", rf"\g<1>{ui_str}\g<2>", text)
    text = re.sub(r"(translation of all \*\*)[0-9,]+(\*\* UI strings)", rf"\g<1>{ui_str}\g<2>", text)
    text = re.sub(r"(内置 \*\*)[0-9,]+( 条\*\*简体中文名称映射)", rf"\g<1>{names_str}\g<2>", text)
    text = re.sub(r"(Names_zhCN\.lua`\)\*\*: \*\*)[0-9,]+(\*\* localized entity names)", rf"\g<1>{names_str}\g<2>", text)

    readme_path.write_text(text, encoding="utf-8")


def verify_lua_table(path: pathlib.Path, expected_func: str):
    text = path.read_text(encoding="utf-8")
    assert expected_func in text, f"Missing {expected_func} in {path}"
    keys = []
    bad_lines = []
    for lineno, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("--") or s.startswith("local ") or s.startswith("FLT.") or s == "} end":
            continue
        m = ENTRY_RE.match(line)
        if not m:
            bad_lines.append((lineno, line))
            continue
        keys.append((m.group(2), m.group(3), lineno))
    return keys, bad_lines


def main():
    parser = argparse.ArgumentParser(description="Rebuild zhCN locale files, update README, and verify.")
    parser.add_argument("--work-dir", help="Scratch directory containing translated_ui.json and translated_names.json")
    parser.add_argument("--verify-only", action="store_true", help="Only run verification checks without rebuilding")
    args = parser.parse_args()

    repo_root = pathlib.Path.cwd()
    ofa_dir = repo_root / "OneForAll"
    locales_dir = ofa_dir / "Locales"
    version = read_toc_version(ofa_dir / "OneForAll.toc")

    if not args.verify_only:
        if not args.work_dir:
            raise ValueError("--work-dir is required unless --verify-only is set")
        work_dir = pathlib.Path(args.work_dir).resolve()
        ui_json = work_dir / "translated_ui.json"
        names_json = work_dir / "translated_names.json"
        new_ui = json.loads(ui_json.read_text(encoding="utf-8")) if ui_json.exists() else {}
        new_names = json.loads(names_json.read_text(encoding="utf-8")) if names_json.exists() else {}

        ui_kept, ui_added, ui_missing = rebuild_zhcn_ui(locales_dir, version, new_ui)
        print(f"Rebuilt zhCN.lua: kept={ui_kept}, added={ui_added}, missing={len(ui_missing)}, total={ui_kept + ui_added}")
        if ui_missing:
            print(f"ERROR: {len(ui_missing)} UI keys still missing!", file=sys.stderr)
            sys.exit(1)

        n_kept, n_added, n_total = rebuild_names_zhcn(locales_dir, version, new_names)
        print(f"Rebuilt Names_zhCN.lua: kept={n_kept}, added={n_added}, total={n_total}")

        update_readme(repo_root / "README.md", version, ui_kept + ui_added, n_total)
        print(f"Updated README.md for v{version} ({ui_kept + ui_added:,} UI, {n_total:,} names)")

    # --- Verification ---
    zh_keys, zh_bad = verify_lua_table(locales_dir / "zhCN.lua", "FLT.LOCALES.zhCN = function() return {")
    de_keys, _ = verify_lua_table(locales_dir / "deDE.lua", "FLT.LOCALES.deDE = function() return {")
    nzh_keys, nzh_bad = verify_lua_table(locales_dir / "Names_zhCN.lua", "FLT.NAME_LOCALES.zhCN = function() return {")

    assert len(zh_bad) == 0, f"Malformed lines in zhCN.lua: {zh_bad[:5]}"
    assert len(nzh_bad) == 0, f"Malformed lines in Names_zhCN.lua: {nzh_bad[:5]}"
    assert {k for k, _, _ in zh_keys} == {k for k, _, _ in de_keys}, "Key mismatch between zhCN.lua and deDE.lua!"

    fmt_mismatches = []
    for k, v, lineno in zh_keys:
        kf = FMT_RE.findall(k[1:-1])
        vf = FMT_RE.findall(v[1:-1])
        if kf != vf:
            fmt_mismatches.append((lineno, k, v, kf, vf))
    if fmt_mismatches:
        print(f"WARNING: {len(fmt_mismatches)} format specifier differences (review if non-literal %):")
        for item in fmt_mismatches[:10]:
            print(" ", item)

    all_upstream_names = set()
    for loc in ("deDE", "esES", "frFR", "ptBR"):
        ks, _ = verify_lua_table(locales_dir / f"Names_{loc}.lua", f"FLT.NAME_LOCALES.{loc}")
        all_upstream_names |= {k for k, _, _ in ks}
    missing_names = all_upstream_names - {k for k, _, _ in nzh_keys}
    assert len(missing_names) == 0, f"Names_zhCN.lua missing {len(missing_names)} keys from upstream union!"

    toc = (ofa_dir / "OneForAll.toc").read_text(encoding="utf-8")
    assert f"## Version: {version}" in toc
    assert "Locales\\zhCN.lua" in toc
    assert "Locales\\Names_zhCN.lua" in toc

    loc_lua = (locales_dir / "Locale.lua").read_text(encoding="utf-8")
    assert '{ key = "zhCN", label = "简体中文" }' in loc_lua
    assert 'zhTW = "zhCN"' in loc_lua
    assert 'lang == "zhCN"' in loc_lua

    print(
        f"VERIFICATION PASSED for v{version}: "
        f"zhCN.lua={len(zh_keys)} keys, Names_zhCN.lua={len(nzh_keys)} keys "
        f"(100% of {len(all_upstream_names)} upstream union), 0 malformed lines."
    )


if __name__ == "__main__":
    main()
