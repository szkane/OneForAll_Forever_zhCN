# OneForAll 简体中文版 (`OneForAll_Forever_zhCN`)

<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp; <a href="#english">English</a>
</p>

---

<a id="简体中文"></a>
## 简体中文

适用于 **WoW Forever** 的全能辅助插件 **OneForAll**（无需依赖其他插件）的**完整简体中文汉化版**。

> **项目说明**  
> 原版插件由 **Smoergi** 开发并发布于 [CurseForge](https://www.curseforge.com/wow/addons/oneforall-forever)。  
> 本仓库为独立维护的简体中文汉化版本，持续基于 CurseForge 官方发布包同步更新，为中文玩家提供完整的 **UI 界面与游戏实体中文汉化**。  
> 当前同步版本：**v6.10.0**

### 本仓库的汉化与改动

- **全量 UI 界面汉化（`OneForAll/Locales/zhCN.lua`）**：完整翻译全部 **2,845 条**插件界面词条（涵盖英雄榜、配装规划器、地下城与团队副本、专业技能、便捷功能、天赋树、藏书馆书籍、猎人宠物与设置面板），遵循魔兽世界国服经典旧世/怀旧服官方术语习惯，并严格保留所有格式占位符（`%s`、`%d`、`%%`）与颜色代码。
- **完整游戏实体名称库（`OneForAll/Locales/Names_zhCN.lua`）**：内置 **11,437 条**简体中文名称映射，覆盖任务、NPC、物品、世界对象、副本首领、猎人可驯服野兽与职业训练师（整合 QuestieDB Forever 及经典旧世官方中文词库）。
- **语言注册与加载适配（`OneForAll/Locales/Locale.lua`）**：在语言下拉菜单中新增 `简体中文`（`zhCN`）选项，兼容 `zhTW` 客户端自动映射，并确保在选用简体中文时稳定加载实体名称库。
- **插件清单注册（`OneForAll/OneForAll.toc`）**：按加载顺序注册 `Locales\zhCN.lua` 与 `Locales\Names_zhCN.lua`，不影响原有其他语言支持。

### 插件核心功能

- **配装规划器（Gear Planner）**：点击角色装备栏即可查看当前职业可用的地下城、任务、声望与专业制造提升装备，显示基于当前天赋专精的提升百分比（同时显示在鼠标提示中）；支持心愿单、任务链查询、掉落首领定位、来源筛选与自定义属性权重，并列出适用的附魔、护甲片、瞄准镜及可制造来源。
- **英雄榜 / 军械库（Armory）**：按职业汇总团本、地下城、PvP、制造与世界掉落套装，标记已拥有部件、套装效果与掉落来源；按声望等级展示各阵营声望奖励。
- **地下城与团队副本（Dungeons & Raids）**：内置副本地图与首领头像（副本内按 `M` 查看）、首领等级、掉落与掉率、副本任务及前置任务链（所有接/交任务 NPC 均带地图定位按钮）、副本钥匙与团本开门任务，完整包含 WoW Forever 新增副本。
- **藏书馆书籍（Library Books）**：追踪已收集、未收集的藏书以及获取坐标。
- **专业技能（Professions）**：
  - **冲级助手**：结合 Auctionator 拍卖行价格、商人售价与训练师费用，规划从当前技能点到目标等级的最省钱冲级路线，并支持逐步指引；
  - **制造收益**：对比材料成本与拍卖行售价，筛选值得制造的配方；
  - **制作清单**：统计背包、银行与其他角色库存材料，可在商人处一键购买缺失材料；
  - 支持商人恩惠配方、公会/小号配方查询及最近专业训练师定位。
- **天赋规划器（Talent Trees）**：每职业支持 2 套天赋预设，支持从 `talentsforever.com` / `wowforevertalents.com` 导入与导出构筑；内置训练师技能窗口（同时作为法术书标签页），展示可学习技能、武器技能与职业任务进度。
- **猎人宠物（Hunter Pets）**：展示全宠物家族属性修正、食物喜好、家族技能、各等级技能学习来源、可驯服野兽坐标与稀有野兽推荐。
- **世界地图标记（Map Landmarks）**：在世界地图上标注副本入口、飞行点、飞艇、船只、矿道地铁与藏书馆书籍位置，点击副本入口即可直接打开对应副本页面。
- **便捷功能（Quality of Life）**：分类清晰且支持搜索的可选增强工具（顶部信息栏、世界地图显示使用 OneForAll 的公会成员、自动修理、自动出售垃圾与自定义垃圾列表、隐藏聊天框、经验条显示任务经验、按 Shift 对比装备、鼠标位置显示提示、小地图图标收纳、方形小地图、草药/矿点高亮闪烁、高亮职业颜色、动作条低级法术提醒、弹窗与提醒等），并提供分步引导的欢迎配置向导。
- **界面外观**：现代金色风格，支持调节窗口透明度与 5 种配色小地图图标。

### 下载与安装

#### 方式一：从 Releases 下载（推荐）

1. 前往本仓库的 [Releases 页面](https://github.com/szkane/OneForAll_Forever_zhCN/releases)，下载最新版本的 `OneForAll-v*-zhCN.zip` 压缩包。
2. 解压压缩包，得到 `OneForAll` 文件夹。
3. 将 `OneForAll` 文件夹复制（或覆盖）到你的 WoW Forever 客户端插件目录：
   - **Windows**：`...\World of Warcraft\_forever_\Interface\AddOns\OneForAll`
   - **macOS**：`/Applications/World of Warcraft/_forever_/Interface/AddOns/OneForAll`
4. 请确认目录层级正确：打开 `Interface/AddOns/OneForAll` 后应能直接看到 `OneForAll.toc`（切勿多套一层文件夹）。
5. 启动游戏（如游戏正在运行，首次安装或跨版本更新建议**完全退出游戏后重新登录**）。

#### 方式二：通过 Git 克隆

```bash
git clone https://github.com/szkane/OneForAll_Forever_zhCN.git
```
然后将仓库中的 `OneForAll` 子文件夹复制到上述 `Interface/AddOns/` 目录即可。

### 使用说明

1. **切换为简体中文**：进入游戏后，点击小地图上的 **OneForAll 图标**（或输入 `/ofa`）→ 点击右上角 **设置（齿轮图标）** → **General（常规）** → **Language（语言）** 选择 **`简体中文`** → 点击 **Reload（重载界面）**（或输入 `/reload`）。
2. **常用命令**：

| 命令 | 说明 |
| :--- | :--- |
| `/ofa` | 打开 / 关闭 OneForAll 主窗口 |
| `/ofa craft` | 直接打开专业制作清单 |
| `/ofa scale` | 重置插件窗口缩放比例与高度 |
| `/ofa where` | 打印当前所在地图 ID 与坐标（方便反馈坐标错误） |

更多命令说明可查看插件目录内的 `OneForAll/README.txt`。

### 问题反馈与致谢

- **汉化问题 / 安装问题**：欢迎在本仓库提交 [Issue](https://github.com/szkane/OneForAll_Forever_zhCN/issues)。
- **原版插件与功能建议**：请前往原版 [CurseForge 页面](https://www.curseforge.com/wow/addons/oneforall-forever) 或原作者社区 [Discord](https://discord.gg/bQhjSpdA3S)（`#bug-reports` / `#suggestions`）。

---

<a id="english"></a>
## English

A complete **Simplified Chinese (`zhCN`)** localization edition of **OneForAll**, the all-in-one companion addon for **WoW Forever** (no other addons required).

> **About This Repository**  
> The original **OneForAll** addon is created by **Smoergi** and officially distributed on [CurseForge](https://www.curseforge.com/wow/addons/oneforall-forever).  
> This repository is independently maintained to provide up-to-date **Simplified Chinese UI and game entity localization**, synced from official CurseForge releases.  
> Current synced version: **v6.10.0**

### Localization Changes

- **Full UI Translation (`OneForAll/Locales/zhCN.lua`)**: Complete Simplified Chinese translation of all **2,845** UI strings (Armory, Gear Planner, Dungeons & Raids, Professions, Quality of Life, Talent Trees, Library Books, Hunter Pets, and Settings) following official World of Warcraft Classic Chinese terminology, with all format specifiers (`%s`, `%d`, `%%`) and color codes verified.
- **Game Entity Names Database (`OneForAll/Locales/Names_zhCN.lua`)**: **11,437** localized entity names covering quests, NPCs, items, world objects, dungeon bosses, tameable hunter beasts, and class trainers (combining QuestieDB Forever and Classic Chinese databases).
- **Locale Registration (`OneForAll/Locales/Locale.lua`)**: Registers `简体中文` (`zhCN`) in the language dropdown, aliases `zhTW` to `zhCN`, and ensures localized entity names load reliably when `zhCN` is selected.
- **TOC Registration (`OneForAll/OneForAll.toc`)**: Loads `Locales\zhCN.lua` and `Locales\Names_zhCN.lua` alongside existing languages.

### Core Features

- **Gear Planner** – Click any character slot to browse upgrades from dungeons, quests, reputation, and crafting with `%` upgrade gains for your spec (also in item tooltips), wishlist, quest chains, boss drops, source filters, custom stat weights, and matching enchants/kits/scopes.
- **Armory** – Class item sets (raid, dungeon, PvP, crafted, world) showing owned pieces, set bonuses, drop sources, and reputation rewards by standing.
- **Dungeons & Raids** – Dungeon maps with boss portraits (`M` inside dungeons), boss levels, loot drop rates, quests with chains and map pins for quest givers/turn-ins, keys, raid attunements, and WoW Forever custom dungeons.
- **Library Books** – Track owned and missing books with locations.
- **Professions** – Skill-Up Helper (cheapest leveling path with Auctionator prices), Profit calculator, Crafting List (checks bags, bank, and alts; one-click vendor purchase), Merchant's Favor recipes, guild/alt recipe lookup, and nearest trainers.
- **Talent Trees** – Two saved presets per class, import/export for `talentsforever.com` / `wowforevertalents.com`, plus a trainer spells & class quests overview.
- **Hunter Pets** – Pet families, diets, stat modifiers, abilities and ranks, tameable beast coordinates, and notable rare tames.
- **Map Landmarks** – Dungeon/raid entrances, flight masters, zeppelins, ships, Deeprun Tram, and Library Books on the world map.
- **Quality of Life** – Searchable optional helpers (top info bar, guild members on world map, auto repair, auto sell junk, quest XP on XP bar, Shift item compare, minimap button collector, square minimap, herb/ore sparkles, low spell rank warnings, and more).

### Download & Installation

#### Option 1: Download from Releases (Recommended)

1. Download the latest `OneForAll-v*-zhCN.zip` from the [Releases page](https://github.com/szkane/OneForAll_Forever_zhCN/releases).
2. Extract the archive to obtain the `OneForAll` folder.
3. Copy (or overwrite) the `OneForAll` folder into your WoW Forever `Interface/AddOns/` directory:
   - **Windows**: `...\World of Warcraft\_forever_\Interface\AddOns\OneForAll`
   - **macOS**: `/Applications/World of Warcraft/_forever_/Interface/AddOns/OneForAll`
4. Verify that `OneForAll.toc` is directly inside `Interface/AddOns/OneForAll/`.
5. Launch the game (a full restart is recommended for first-time installs or version updates).

#### Option 2: Git Clone

```bash
git clone https://github.com/szkane/OneForAll_Forever_zhCN.git
```
Copy the `OneForAll` subfolder into your `Interface/AddOns/` directory.

### Usage

1. **Switch to Simplified Chinese**: Open the addon via the minimap button or `/ofa` → click **Settings** (gear icon) → **General** → **Language** → select **`简体中文`** → click **Reload** (or run `/reload`).
2. **Slash Commands**:
   - `/ofa` – Toggle the main window
   - `/ofa craft` – Open the Crafting List
   - `/ofa scale` – Reset window scale and height
   - `/ofa where` – Print current map ID and coordinates

### Feedback & Credits

- **Chinese localization or installation issues**: Please open an [Issue](https://github.com/szkane/OneForAll_Forever_zhCN/issues) in this repository.
- **Original addon & feature suggestions**: Visit the official [CurseForge page](https://www.curseforge.com/wow/addons/oneforall-forever) or the original author's [Discord](https://discord.gg/bQhjSpdA3S).

---

## License / 开源协议

Copyright (C) 2026 Smoergi. Licensed under the **GNU General Public License v3.0 or later** – see [LICENSE](LICENSE).  
Third-party data and attributions: [`OneForAll/THIRD_PARTY_LICENSES.txt`](OneForAll/THIRD_PARTY_LICENSES.txt) and [`OneForAll/DUNGEON_DATA_SOURCES.txt`](OneForAll/DUNGEON_DATA_SOURCES.txt).
