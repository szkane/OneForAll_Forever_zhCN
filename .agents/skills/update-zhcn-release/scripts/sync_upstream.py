#!/usr/bin/env python3
"""Sync upstream OneForAll zip from cf_version/, re-apply zhCN patches, and extract missing strings."""

import argparse
import json
import pathlib
import re
import subprocess
import sys
import zipfile


def parse_version_tuple(path: pathlib.Path):
    m = re.search(r"OneForAll-(\d+(?:\.\d+)*)\.zip$", path.name)
    if not m:
        return (0,)
    return tuple(int(p) for p in m.group(1).split("."))


def find_latest_zip(repo_root: pathlib.Path) -> pathlib.Path:
    cf_dir = repo_root / "cf_version"
    zips = sorted(cf_dir.glob("OneForAll-*.zip"), key=parse_version_tuple)
    if not zips:
        raise FileNotFoundError(f"No OneForAll-*.zip found in {cf_dir}")
    return zips[-1]


def parse_lua_table(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r'\[("(?:[^"\\]|\\.)*")\]\s*=\s*("(?:[^"\\]|\\.)*")')
    entries = {}
    order = []
    for m in pattern.finditer(text):
        k, v = m.group(1), m.group(2)
        if k not in entries:
            order.append(k)
        entries[k] = v
    return entries, order


def patch_toc(toc_path: pathlib.Path):
    text = toc_path.read_text(encoding="utf-8")
    if "Locales\\zhCN.lua" in text and "Locales\\Names_zhCN.lua" in text:
        return False
    anchor = "Locales\\Names_ptBR.lua"
    if anchor not in text:
        raise RuntimeError(f"Could not find {anchor} in {toc_path}")
    text = text.replace(
        anchor,
        f"{anchor}\nLocales\\zhCN.lua\nLocales\\Names_zhCN.lua",
        1,
    )
    toc_path.write_text(text, encoding="utf-8")
    return True


def patch_locale_lua(locale_path: pathlib.Path):
    text = locale_path.read_text(encoding="utf-8")
    changed = False

    if 'key = "zhCN"' not in text:
        target = '{ key = "ptBR", label = "Português (Brasil)" } }'
        replacement = '{ key = "ptBR", label = "Português (Brasil)" },\n  { key = "zhCN", label = "简体中文" } }'
        if target not in text:
            raise RuntimeError(f"Could not find ptBR entry in FLT.LANGUAGES in {locale_path}")
        text = text.replace(target, replacement, 1)
        changed = True

    if 'zhTW = "zhCN"' not in text:
        target = 'local CLIENT_ALIAS = { esMX = "esES", enGB = "enUS" }'
        replacement = 'local CLIENT_ALIAS = { esMX = "esES", enGB = "enUS", zhTW = "zhCN" }'
        if target not in text:
            raise RuntimeError(f"Could not find CLIENT_ALIAS in {locale_path}")
        text = text.replace(target, replacement, 1)
        changed = True

    if 'lang == "zhCN"' not in text:
        target = 'return lang ~= "enUS" and FLT.ClientLocale() == lang'
        replacement = 'return lang ~= "enUS" and (FLT.ClientLocale() == lang or lang == "zhCN")'
        if target not in text:
            raise RuntimeError(f"Could not find FLT.ClientTexts() return line in {locale_path}")
        text = text.replace(target, replacement, 1)
        changed = True

    if changed:
        locale_path.write_text(text, encoding="utf-8")
    return changed


def read_toc_version(toc_path: pathlib.Path) -> str:
    text = toc_path.read_text(encoding="utf-8")
    m = re.search(r"^##\s*Version:\s*(.+?)\s*$", text, re.MULTILINE)
    if not m:
        raise RuntimeError(f"Could not find ## Version in {toc_path}")
    return m.group(1).strip()


def main():
    parser = argparse.ArgumentParser(description="Sync upstream OneForAll zip and extract missing zhCN strings.")
    parser.add_argument("--zip", dest="zip_path", help="Path to upstream OneForAll-<ver>.zip (defaults to latest in cf_version/)")
    parser.add_argument("--work-dir", required=True, help="Scratch directory for extraction and JSON outputs")
    parser.add_argument("--extract-only", action="store_true", help="Skip rsync/patching; only extract missing UI/names from current OneForAll/")
    args = parser.parse_args()

    repo_root = pathlib.Path.cwd()
    work_dir = pathlib.Path(args.work_dir).resolve()
    work_dir.mkdir(parents=True, exist_ok=True)
    ofa_dir = repo_root / "OneForAll"
    locales_dir = ofa_dir / "Locales"

    if not args.extract_only:
        zip_path = pathlib.Path(args.zip_path).resolve() if args.zip_path else find_latest_zip(repo_root)
        extract_dir = work_dir / "upstream_extracted"
        extract_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)

        src_ofa = extract_dir / "OneForAll"
        if not src_ofa.is_dir():
            raise RuntimeError(f"Expected OneForAll/ inside {zip_path}")

        subprocess.run(
            [
                "rsync", "-a", "--delete",
                "--exclude", "Locales/zhCN.lua",
                "--exclude", "Locales/Names_zhCN.lua",
                f"{src_ofa}/",
                f"{ofa_dir}/",
            ],
            check=True,
        )
        toc_patched = patch_toc(ofa_dir / "OneForAll.toc")
        loc_patched = patch_locale_lua(locales_dir / "Locale.lua")
        print(f"Synced from {zip_path.name} (toc_patched={toc_patched}, locale_patched={loc_patched})")

    version = read_toc_version(ofa_dir / "OneForAll.toc")

    # Extract missing UI strings
    de_ui, de_order = parse_lua_table(locales_dir / "deDE.lua")
    zh_ui, _ = parse_lua_table(locales_dir / "zhCN.lua")
    missing_ui = [
        {"key_lua": k, "en": k[1:-1], "de_ref": de_ui[k][1:-1]}
        for k in de_order
        if k not in zh_ui
    ]
    (work_dir / "missing_ui.json").write_text(
        json.dumps(missing_ui, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Extract missing entity names across union of all upstream Names_*.lua
    all_upstream_names = set()
    for loc in ("deDE", "esES", "frFR", "ptBR"):
        p = locales_dir / f"Names_{loc}.lua"
        if p.exists():
            d, _ = parse_lua_table(p)
            all_upstream_names |= set(d.keys())

    zh_names, _ = parse_lua_table(locales_dir / "Names_zhCN.lua")
    missing_names = [
        {"key_lua": k, "en": k[1:-1]}
        for k in sorted(all_upstream_names)
        if k not in zh_names
    ]
    (work_dir / "missing_names.json").write_text(
        json.dumps(missing_names, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    meta = {
        "version": version,
        "ui_total_upstream": len(de_ui),
        "ui_missing": len(missing_ui),
        "names_total_upstream_union": len(all_upstream_names),
        "names_existing_zh": len(zh_names),
        "names_missing": len(missing_names),
    }
    (work_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
