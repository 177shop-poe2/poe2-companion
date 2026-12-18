# 流放之路2开荒助手 / PoE2 Leveling Companion / 流亡黯道2開荒助手

**简体中文 | [English](#english) | [繁體中文](#繁體中文)**

当前版本 / Current version / 目前版本：**v2.9.6**（预览版 / Preview / 預覽版）

下载 / Download / 下載：[v2.9.6 Release](https://github.com/177shop-poe2/poe2-companion/releases/tag/v2.9.6-preview) · [全部版本 All releases](https://github.com/177shop-poe2/poe2-companion/releases)

---

## 简体中文

Windows 绿色版开荒助手，解压即用，不用安装。

### 下载与使用
### 下载方式（任选其一）
1. **GitHub Release 直链**：[PoE2Companion_2.9.6_Windows_x64.zip](https://github.com/177shop-poe2/poe2-companion/releases/download/v2.9.6-preview/PoE2Companion_2.9.6_Windows_x64.zip)（点开直接下载）
2. **GitHub Release 页面**：[v2.9.6-preview](https://github.com/177shop-poe2/poe2-companion/releases/tag/v2.9.6-preview) · [全部版本](https://github.com/177shop-poe2/poe2-companion/releases)
3. **网站工具页**：[177shop.com 工具页](https://177shop.com/poe2-tools.html)（开荒助手主推入口，跳 GitHub 下载）
4. **离线包**：上面的 zip 本身就是绿色离线包，解压即用不用联网；过滤器离线版在 [releases/filter-v2](https://github.com/177shop-poe2/poe2-companion/tree/main/releases/filter-v2)（exe 版与离线 HTML 版）

1. 下载 `PoE2Companion_2.9.6_Windows_x64.zip`，完整解压，不要在压缩包内直接运行，不要只把 exe 拖走（exe 必须和 `_internal` 文件夹在一起）。
2. 运行 `流放之路2开荒助手.exe`。
3. 自动查找 Client.txt（Steam 国际服 / 国服 / 台服），升级、换图自动同步等级与地图；没找到时在设置里手动选择。OCR 为兜底识别。
4. 界面语言：简体 / English / 繁體，可自动识别客户端语言，也可手动切换。

### 功能
- 必拿区占界面约三分之二，地图、拿的东西、Boss 名字高亮加粗；识别等级等放三分之一小字区。
- 十职业推荐开荒流派齐全：战士盾墙/猛击、游侠冰射、女巫召唤、佣兵地炼/冰喷、僧侣冰喷/元素、术士火花/冰霜、猎魔人投射物、德鲁伊植物法术、决斗者近战生存、暗影闪避暴击。
- 推荐流派处有【前期推荐装备】词条与【技能辅助搭配】，随识别职业切换。
- 前期剧情天赋图在上方原有「天赋图片」入口：自动按识别职业打开对应图（65 点，只有前期剧情，后期/异界天赋没有提供），也可手动切换十职业。图为 GGG 官方 1.0 天赋树数据、177shop 渲染，非毕业树，点前在游戏内核对。
- 吸附游戏窗口、窗口大小位置保存、等级检测、过滤器入口。
- 只读游戏日志：不读写游戏内存，不注入，不自动点击，不发送游戏输入，不修改游戏文件。

⚠️ v2.9.6 为预览版，Windows 实机待验证；如遇启动或识别问题，请到 Issues 反馈。

### 过滤器工具（免费）
- 在线制作：[177shop.com 过滤器制作](https://177shop.com/poe2-filter-maker.html)（简体 / 繁體 / English）
- 下载目录：[releases/filter-v2](https://github.com/177shop-poe2/poe2-companion/tree/main/releases/filter-v2)
- 物价为 2026-12-17/18 快照，非实时价格。

配套网站：[177shop.com](https://177shop.com/)。非官方粉丝工具，与 Grinding Gear Games 无关。

---

## English

A portable Windows leveling companion for Path of Exile 2. Unzip and run, no installation.

### Download and use
### Download options (pick any)
1. **GitHub Release direct link**: [PoE2Companion_2.9.6_Windows_x64.zip](https://github.com/177shop-poe2/poe2-companion/releases/download/v2.9.6-preview/PoE2Companion_2.9.6_Windows_x64.zip)
2. **GitHub Release page**: [v2.9.6-preview](https://github.com/177shop-poe2/poe2-companion/releases/tag/v2.9.6-preview) · [All releases](https://github.com/177shop-poe2/poe2-companion/releases)
3. **Website tools page**: [177shop.com Tools](https://177shop.com/en/poe2-tools.html) (featured companion entry, links to GitHub)
4. **Offline pack**: the zip above is a portable offline pack, unzip and run with no network needed; offline loot filter versions are in [releases/filter-v2](https://github.com/177shop-poe2/poe2-companion/tree/main/releases/filter-v2) (exe and offline HTML)

1. Download `PoE2Companion_2.9.6_Windows_x64.zip` from the [v2.9.6 Release](https://github.com/177shop-poe2/poe2-companion/releases/tag/v2.9.6-preview) and extract it fully. Do not run it inside the zip and do not move the exe alone (it must stay with the `_internal` folder).
2. Run the exe.
3. It auto-finds Client.txt (international / China / Taiwan clients) and syncs level and zone on level-up and zone change. Pick the file manually in settings if not found. OCR is a fallback.
4. UI languages: Simplified Chinese / English / Traditional Chinese, with auto-detection of the game client language and manual switching.

### Features
- Must-take rewards take about two thirds of the window; map, reward and Boss names are highlighted and bold. Level detection and other info sit in the smaller third.
- Recommended leveling builds for all ten classes: Warrior Shield Wall/Slam, Ranger Ice Shot, Witch Minions, Mercenary Ground Ignite/Ice Spray, Monk Ice Spray/Elemental, Sorceress Spark/Frost, Huntress Projectiles, Druid Plant Spells, Duelist Melee/Survival, Shadow Evasion/Crit.
- Each build shows early gear affixes and skill/support links, switching with the detected class.
- Early campaign passive trees are in the original Talent Images viewer at the top: it opens your detected class automatically (65 points, campaign only, no endgame/atlas tree provided), and you can switch between all ten classes. Rendered by 177shop from GGG official 1.0 passive tree data; not a finished endgame tree, check in game before allocating.
- Dock-to-game window mode, window size/position saving, level detection, loot filter shortcut.
- Read-only: no game memory access, no injection, no auto-clicking, no game input, no game file changes.

⚠️ v2.9.6 is a preview build pending real Windows verification. Please report startup or detection issues in Issues.

### Loot filter tool (free)
- Online maker: [177shop.com Filter Maker](https://177shop.com/en/poe2-filter-maker.html)
- Downloads: [releases/filter-v2](https://github.com/177shop-poe2/poe2-companion/tree/main/releases/filter-v2)
- Prices are a 2026-12-17/18 snapshot, not live prices.

Website: [177shop.com](https://177shop.com/en/). Unofficial fan tool, not affiliated with Grinding Gear Games.

---

## 繁體中文

Windows 免安裝版開荒助手，解壓即可使用，不用安裝。台服《流亡黯道2》與國際服繁體介面皆可。

### 下載與使用
### 下載方式（任選其一）
1. **GitHub Release 直鏈**：[PoE2Companion_2.9.6_Windows_x64.zip](https://github.com/177shop-poe2/poe2-companion/releases/download/v2.9.6-preview/PoE2Companion_2.9.6_Windows_x64.zip)（點開直接下載）
2. **GitHub Release 頁面**：[v2.9.6-preview](https://github.com/177shop-poe2/poe2-companion/releases/tag/v2.9.6-preview) · [全部版本](https://github.com/177shop-poe2/poe2-companion/releases)
3. **網站工具頁**：[177shop.com 工具頁](https://177shop.com/zh-tw/poe2-tools.html)（開荒助手主推入口，跳 GitHub 下載）
4. **離線包**：上面的 zip 本身就是免安裝離線包，解壓即用不用連網；過濾器離線版在 [releases/filter-v2](https://github.com/177shop-poe2/poe2-companion/tree/main/releases/filter-v2)（exe 版與離線 HTML 版）

1. 下載 `PoE2Companion_2.9.6_Windows_x64.zip`，完整解壓，不要在壓縮包內直接執行，不要只把 exe 拖走（exe 必須和 `_internal` 資料夾在一起）。
2. 執行 exe。
3. 自動尋找 Client.txt（台服 / 國際服 / 國服），升級、換圖自動同步等級與地圖；找不到時在設定裡手動選擇。OCR 為備援辨識。
4. 介面語言：簡體 / English / 繁體，可自動辨識遊戲客戶端語言，也可手動切換。

### 功能
- 必拿區佔介面約三分之二，地圖、拿的東西、Boss 名字高亮加粗；辨識等級等放在三分之一小字區。
- 十職業推薦開荒流派齊全，隨辨識職業自動切換，推薦流派處有【前期推薦裝備】詞綴與【技能輔助搭配】。
- 前期劇情天賦圖在上方原有「天賦圖片」入口：自動按辨識職業開啟對應圖（65 點，只有前期劇情，後期/異界天賦沒有提供），也可手動切換十職業。圖為 GGG 官方 1.0 天賦樹資料、177shop 渲染，非畢業樹，點之前請在遊戲內核對。
- 吸附遊戲視窗、視窗大小位置保存、等級偵測、過濾器入口。
- 只讀遊戲紀錄：不讀寫遊戲記憶體，不注入，不自動點擊，不傳送遊戲輸入，不修改遊戲檔案。

⚠️ v2.9.6 為預覽版，Windows 實機待驗證；如遇啟動或辨識問題，請到 Issues 回報。

### 過濾器工具（免費）
- 線上製作：[177shop.com 過濾器製作](https://177shop.com/zh-tw/poe2-filter-maker.html)
- 下載目錄：[releases/filter-v2](https://github.com/177shop-poe2/poe2-companion/tree/main/releases/filter-v2)
- 物價為 2026-12-17/18 快照，非即時價格。

配套網站：[177shop.com](https://177shop.com/zh-tw/)。非官方粉絲工具，與 Grinding Gear Games 無關。
