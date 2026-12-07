"""Antigravity run_workflow script: translates missing_ui.json and missing_names.json into zhCN.

Invoke via run_workflow with Args={"work_dir": "<abs_path_to_work_dir>"}.
Uses staggered waves of 3 research agents with retries and per-batch checkpointing.
"""

import asyncio
import json
import pathlib
import re

WORK_DIR = pathlib.Path(args["work_dir"]).resolve()
BATCH_DIR = WORK_DIR / "batches"
BATCH_DIR.mkdir(parents=True, exist_ok=True)
LOCALES = pathlib.Path(WORKSPACES[0]) / "OneForAll" / "Locales"

SCHEMA = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "zh": {"type": "string"},
        },
        "required": ["id", "zh"],
    },
}

RECIPE_PREFIXES = {
    "Pattern: ": "图样：",
    "Plans: ": "设计图：",
    "Formula: ": "公式：",
    "Schematic: ": "结构图：",
    "Recipe: ": "配方：",
    "Manual: ": "手册：",
    "Design: ": "图鉴：",
}


def parse_lua_table(path):
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r'\[("(?:[^"\\]|\\.)*")\]\s*=\s*("(?:[^"\\]|\\.)*")')
    return {m.group(1): m.group(2) for m in pattern.finditer(text)}


def chunk_list(lst, size):
    return [lst[i:i + size] for i in range(0, len(lst), size)]


async def run_batch_with_retry(cache_name, pos_in_wave, role_title, prompt, expected_len):
    cache_file = BATCH_DIR / f"{cache_name}.json"
    if cache_file.exists():
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        if len(data) >= expected_len:
            log(f"{role_title}: loaded {len(data)} from cache")
            return data
    if pos_in_wave > 0:
        await asyncio.sleep(pos_in_wave * 2.0)
    last_err = None
    for attempt in range(3):
        try:
            res = await agent(
                prompt,
                schema=SCHEMA,
                role=role_title,
                type_name="research",
            )
            cache_file.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
            return res
        except Exception as e:
            last_err = e
            log(f"{role_title} attempt {attempt + 1} failed: {e}")
            await asyncio.sleep(2.0 * (attempt + 1))
    raise last_err


# --- Phase 1: UI Strings ---
missing_ui_path = WORK_DIR / "missing_ui.json"
missing_ui = json.loads(missing_ui_path.read_text(encoding="utf-8")) if missing_ui_path.exists() else []
translated_ui = {}
ui_missing_ids = []

if missing_ui:
    for idx, item in enumerate(missing_ui):
        item["id"] = idx
    ui_batches = list(enumerate(chunk_list(missing_ui, 125)))
    ui_waves = chunk_list(ui_batches, 3)

    def make_ui_prompt(batch_idx, batch):
        lines = [
            f'{item["id"]}: {json.dumps(item["en"], ensure_ascii=False)}  (de: {json.dumps(item["de_ref"], ensure_ascii=False)})'
            for item in batch
        ]
        payload = "\n".join(lines)
        return f"""Translate UI strings for the World of Warcraft Classic (WoW Forever) addon "OneForAll" into Simplified Chinese (zhCN).

Rules:
1. Use authentic WoW Classic Chinese (国服经典旧世/怀旧服) terminology:
   - Armory -> 英雄榜, Gear Planner -> 配装规划器, Quality of Life -> 便捷功能, Library Books -> 藏书馆书籍
   - Hunter Pets -> 猎人宠物, Talent Trees -> 天赋树, Dungeons & Raids -> 地下城与团队副本, Professions -> 专业技能
   - Merchant's Favor -> 商人恩惠, Attunements -> 开门任务/进本任务, Run Tracker -> 副本计时器, Run History -> 副本记录
   - Loot Rolls -> 拾取掷骰, Wishlist -> 心愿单, Skill-Up -> 冲级, Craft List -> 制作清单
   - Keep slash commands (`/ofa`, `/thank`, `/reload`), addon names (`OneForAll`, `Auctionator`, `Baganator`), URLs, and brand names (`Discord`, `CurseForge`, `WoW Forever`) untranslated.
2. CRITICAL: Preserve ALL format specifiers (`%s`, `%d`, `%%`, `%.1f`, etc.) with exact count and types!
3. CRITICAL: Preserve ALL Lua escape sequences (`\\n`, `\\"`, `\\\\`) and WoW color codes (`|cFF......`, `|r`)! Avoid unescaped ASCII double quotes.
4. Return a JSON array `[{{"id": <int>, "zh": "<translation>"}}]` with EXACTLY one entry for every id in this batch.

Batch {batch_idx + 1}/{len(ui_batches)} ({len(batch)} items):
{payload}
"""

    ui_map = {}
    for w_idx, wave in enumerate(ui_waves):
        phase(f"UI Wave {w_idx + 1}/{len(ui_waves)}")
        wave_results = await parallel(
            list(enumerate(wave)),
            lambda item: run_batch_with_retry(
                f"ui_batch_{item[1][0]}",
                item[0],
                f"UI {item[1][0] + 1}/{len(ui_batches)}",
                make_ui_prompt(item[1][0], item[1][1]),
                len(item[1][1]),
            ),
        )
        for batch_res in wave_results:
            for entry in batch_res:
                ui_map[entry["id"]] = entry["zh"]
        log(f"UI Wave {w_idx + 1} done: {len(ui_map)}/{len(missing_ui)}")

    for item in missing_ui:
        if item["id"] in ui_map:
            translated_ui[item["key_lua"]] = ui_map[item["id"]]
        else:
            ui_missing_ids.append(item["id"])

(WORK_DIR / "translated_ui.json").write_text(
    json.dumps(translated_ui, ensure_ascii=False, indent=2), encoding="utf-8"
)

# --- Phase 2: Entity Names ---
missing_names_path = WORK_DIR / "missing_names.json"
missing_names = json.loads(missing_names_path.read_text(encoding="utf-8")) if missing_names_path.exists() else []
translated_names = {}
names_missing_ids = []

if missing_names:
    zh_names_existing = parse_lua_table(LOCALES / "Names_zhCN.lua")
    existing_en_set = {k[1:-1] for k in zh_names_existing.keys()}
    missing_set = {item["en"] for item in missing_names}

    to_translate = []
    deferred_recipes = []
    for item in missing_names:
        en = item["en"]
        derived = False
        for pref, zh_pref in RECIPE_PREFIXES.items():
            if en.startswith(pref):
                base = en[len(pref):]
                if base in existing_en_set or base in missing_set:
                    deferred_recipes.append((item["key_lua"], en, zh_pref, base))
                    derived = True
                    break
        if not derived:
            to_translate.append(item)

    for idx, item in enumerate(to_translate):
        item["id"] = idx

    name_batches = list(enumerate(chunk_list(to_translate, 260)))
    name_waves = chunk_list(name_batches, 3)

    def make_names_prompt(batch_idx, batch):
        lines = [f'{item["id"]}: {json.dumps(item["en"], ensure_ascii=False)}' for item in batch]
        payload = "\n".join(lines)
        return f"""Translate World of Warcraft Classic (WoW Forever) entity names (items, quests, NPCs, bosses, world objects, recipes, trainers, herbs/veins) into official Simplified Chinese (zhCN, 国服经典旧世/怀旧服官方译名).

Rules:
1. Use official WoW Classic Chinese (国服) names wherever they exist.
2. For WoW Forever custom NPCs/items/quests, translate naturally in official WoW Classic Chinese style.
3. Recipe prefixes: `Pattern: ` -> `图样：`, `Plans: ` -> `设计图：`, `Formula: ` -> `公式：`, `Schematic: ` -> `结构图：`, `Recipe: ` -> `配方：`, `Manual: ` -> `手册：`, `Design: ` -> `图鉴：`.
4. Avoid unescaped ASCII double quotes (use `\\"` or Chinese quotes).
5. Return a JSON array `[{{"id": <int>, "zh": "<translation>"}}]` with EXACTLY one entry for every id in this batch.

Batch {batch_idx + 1}/{len(name_batches)} ({len(batch)} items):
{payload}
"""

    name_map = {}
    for w_idx, wave in enumerate(name_waves):
        phase(f"Names Wave {w_idx + 1}/{len(name_waves)}")
        wave_results = await parallel(
            list(enumerate(wave)),
            lambda item: run_batch_with_retry(
                f"names_batch_{item[1][0]}",
                item[0],
                f"Names {item[1][0] + 1}/{len(name_batches)}",
                make_names_prompt(item[1][0], item[1][1]),
                len(item[1][1]),
            ),
        )
        for batch_res in wave_results:
            for entry in batch_res:
                name_map[entry["id"]] = entry["zh"]
        log(f"Names Wave {w_idx + 1} done: {len(name_map)}/{len(to_translate)}")

    en_to_zh = {k[1:-1]: v[1:-1] for k, v in zh_names_existing.items()}
    for item in to_translate:
        if item["id"] in name_map:
            zh_val = name_map[item["id"]]
            translated_names[item["key_lua"]] = zh_val
            en_to_zh[item["en"]] = zh_val
        else:
            names_missing_ids.append(item["id"])

    for key_lua, en, zh_pref, base in deferred_recipes:
        if base in en_to_zh:
            translated_names[key_lua] = zh_pref + en_to_zh[base]
        else:
            names_missing_ids.append(en)

(WORK_DIR / "translated_names.json").write_text(
    json.dumps(translated_names, ensure_ascii=False, indent=2), encoding="utf-8"
)

summary = {
    "ui_translated": len(translated_ui),
    "ui_missing": len(ui_missing_ids),
    "names_translated": len(translated_names),
    "names_missing": len(names_missing_ids),
}
log(f"Workflow finished: {summary}")
print(json.dumps(summary, ensure_ascii=False))
