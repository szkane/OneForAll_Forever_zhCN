---
name: update-zhcn-release
description: >-
  End-to-end weekly update workflow for OneForAll_Forever_zhCN: syncs a new upstream
  CurseForge zip from cf_version/, re-applies zhCN fork patches (OneForAll.toc, Locale.lua),
  extracts and translates new UI strings and entity names, rebuilds and verifies zhCN.lua
  and Names_zhCN.lua, updates README.md, installs to the local WoW Forever AddOns folder
  for testing, and commits, pushes, and publishes the GitHub Release pack.
---

# Weekly OneForAll zhCN Update Workflow

Use this workflow whenever a new upstream CurseForge archive (`cf_version/OneForAll-<VERSION>.zip`) is downloaded and the user wants to update the `zhCN` fork, test it in WoW, and publish a new release.

## Prerequisites

- New upstream archive placed in `cf_version/OneForAll-<VERSION>.zip` (ignored by `.gitignore`).
- Local WoW Forever client AddOns directory (macOS): `/Applications/World of Warcraft/_forever_/Interface/AddOns/OneForAll/`.
- `gh` CLI authenticated for `szkane/OneForAll_Forever_zhCN` (for publishing GitHub Releases).

## Workflow Steps

### Step 1: Sync Upstream Files & Extract Missing Strings

Run `sync_upstream.py` to:
1. Auto-detect the latest `cf_version/OneForAll-*.zip` (or pass `--zip <path>`).
2. Extract to a scratch work directory and `rsync -a --delete` into `OneForAll/` while preserving `Locales/zhCN.lua` and `Locales/Names_zhCN.lua`.
3. Re-apply the fork patches idempotently to `OneForAll/OneForAll.toc` and `OneForAll/Locales/Locale.lua`.
4. Extract `missing_ui.json` (new UI strings vs `deDE.lua`) and `missing_names.json` (new entity names vs union of upstream `Names_{deDE,esES,frFR,ptBR}.lua`) into `--work-dir`.

```bash
python3 .agents/skills/update-zhcn-release/scripts/sync_upstream.py \
  --work-dir <SCRATCH_DIR>/update_work
```

Check the printed summary (`ui_missing`, `names_missing`, `version`).

### Step 2: Translate Missing UI Strings & Entity Names

- **If `ui_missing == 0` and `names_missing == 0`**: skip directly to Step 3.
- **If small diff** (e.g. `<= 40` total missing items): you may translate `missing_ui.json` / `missing_names.json` directly into `translated_ui.json` / `translated_names.json` in `<SCRATCH_DIR>/update_work`.
- **Otherwise**: run the parallel translation workflow with `run_workflow`:
  - `ScriptPath`: `<WORKSPACE>/.agents/skills/update-zhcn-release/scripts/translate_workflow.py`
  - `Args`: `{"work_dir": "<SCRATCH_DIR>/update_work"}`
  - The workflow translates UI strings and entity names in staggered waves of 3 `research` agents (with retry and per-batch checkpointing under `work_dir/batches/`) and automatically derives recipe-prefixed entity names (`Pattern:`, `Plans:`, `Formula:`, `Schematic:`, `Recipe:`, `Manual:`, `Design:`) from their base item translations.

#### Translation Standards
- Use official WoW Classic Simplified Chinese (国服经典旧世/怀旧服) terminology:
  - `Armory` → `英雄榜`, `Gear Planner` → `配装规划器`, `Quality of Life` → `便捷功能`
  - `Library Books` → `藏书馆书籍`, `Hunter Pets` → `猎人宠物`, `Talent Trees` → `天赋树`
  - `Dungeons & Raids` → `地下城与团队副本`, `Professions` → `专业技能`, `Merchant's Favor` → `商人恩惠`
  - `Run Tracker` → `副本计时器`, `Run History` → `副本记录`, `Loot Rolls` → `拾取掷骰`
- Preserve all format specifiers (`%s`, `%d`, `%%`, `%.1f`), Lua escapes (`\n`, `\"`), and WoW color codes (`|cFF......`, `|r`).
- Keep slash commands (`/ofa`, `/reload`), addon names (`OneForAll`, `Auctionator`, `Baganator`), and brand names (`Discord`, `CurseForge`, `WoW Forever`) untranslated.

### Step 3: Rebuild Locale Files, Update README & Verify

Run `build_and_verify.py` to:
1. Rebuild `OneForAll/Locales/zhCN.lua` using `deDE.lua` as structural template (preserving section comments and exact key order).
2. Rebuild `OneForAll/Locales/Names_zhCN.lua` by merging existing `zhCN` entries with newly translated names (keeping custom/boss/pet/book entries so there are zero regressions).
3. Update version and string/name counts in both Chinese and English sections of `README.md`.
4. Verify:
   - 100% key parity between `zhCN.lua` and `deDE.lua`, 0 malformed Lua lines.
   - Format specifier consistency across `zhCN.lua`.
   - 100% coverage of all 4 upstream `Names_*.lua` files in `Names_zhCN.lua`, 0 malformed Lua lines.
   - `OneForAll.toc` version and `zhCN` entries, and `Locale.lua` `zhCN` patches.

```bash
python3 .agents/skills/update-zhcn-release/scripts/build_and_verify.py \
  --work-dir <SCRATCH_DIR>/update_work
```

### Step 4: Copy to WoW Forever AddOns Folder for In-Game Testing

Sync `OneForAll/` to the local WoW Forever AddOns directory so the user can test in-game before committing:

```bash
rsync -a --delete OneForAll/ "/Applications/World of Warcraft/_forever_/Interface/AddOns/OneForAll/"
```

**STOP and wait for user confirmation** that the in-game test passes before committing, pushing, or publishing the GitHub Release. Remind the user to restart the WoW client if new `.lua` files were added to `OneForAll.toc`.

### Step 5: Commit & Push

After user confirmation:

```bash
git add OneForAll README.md
git commit -m "Update OneForAll to <VERSION> with zhCN localization and names database" \
  -m "Co-authored-by: gemini-code-assist[bot] <176961590+gemini-code-assist[bot]@users.noreply.github.com>"
git push origin main
```

### Step 6: Package & Publish GitHub Release

1. Package `OneForAll-v<VERSION>-zhCN.zip` in `<SCRATCH_DIR>` (excluding macOS metadata):

```bash
zip -r -q <SCRATCH_DIR>/OneForAll-v<VERSION>-zhCN.zip OneForAll -x "*.DS_Store" "*__MACOSX*"
```

2. Generate release notes in `<SCRATCH_DIR>/release_notes_<VERSION>.md` summarizing:
   - Upstream version `<VERSION>`
   - UI strings total & newly added count
   - Entity names total & newly added count
   - Install & language-switch instructions
3. Publish to GitHub Releases as `--latest`:

```bash
gh release create v<VERSION>-zhCN <SCRATCH_DIR>/OneForAll-v<VERSION>-zhCN.zip \
  --title "OneForAll v<VERSION> 简体中文版" \
  --notes-file <SCRATCH_DIR>/release_notes_<VERSION>.md \
  --latest
```
