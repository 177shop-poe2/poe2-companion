# 流放之路2开荒助手

Windows绿色版工具，当前版本：2.9（1.0新赛季版）。

## 下载
前往 [Releases](https://github.com/177shop-poe2/poe2-companion/releases/latest) 下载 `PoE2Companion_2.9_Windows_x64.zip`。

## 使用
1. 完整解压ZIP，不要在压缩包内直接运行，不要只把exe拖走（exe必须和`_internal`文件夹在一起，否则报python313.dll找不到）。
2. 退出旧版助手，运行`流放之路2开荒助手.exe`。
3. Steam国际服不用设置：启动自动查找Client.txt（注册表+全部Steam库，含C盘默认安装），升级/换图自动同步，不用开人物面板。没找到时在设置里点自动查找或手动选择；OCR为兜底。
4. 天赋图片：滚轮缩放，左键拖动。补充识别：打开人物界面后按Alt＋鼠标左键。

## 功能
- 只读游戏日志，自动同步升级和地图信息（Steam国际服自动查找）。
- 屏幕OCR补充识别等级与职业。
- 等级总览、地图推荐、永久／进度奖励提醒。
- 十职业天赋路线（含决斗者/暗影1.0新职业），14张本地天赋图。
- 首页直接显示推荐流派/学什么技能/辅助宝石顺序/天赋方向，识别到职业后自动切换本职业（天赋图片、职业成长弹窗同样自动按本职业）；僧侣优先：冰川之刺＋冰冷同调→集中范围，连击终结不插主攻。
- 首页可手动填等级（填一次，之后升级由日志自动跟随）；1.0六章剧情：第五章奥瑞亚+第六章区域与必拿奖励（+40精魂/+5%生命/武器组天赋点）；老赛季内容已移除。

![首页界面](shots/v28-home.png)

## 只读边界
不读写游戏内存，不注入，不自动点击，不发送游戏输入，不修改游戏文件。

## 当前绿色包校验
SHA256：`19c5b07b7d1b77a2181117e5abd75038eef4c9125698bbb465e8a8fddf0e64e9`

## 过滤器工具（免费）

- 在线制作：[177shop.com 过滤器制作工具](https://177shop.com/poe2-filter-maker.html)（简体 / 繁體 / English）
- 下载目录：[releases/filter-v2](https://github.com/177shop-poe2/poe2-companion/tree/main/releases/filter-v2)
  - Windows exe 版：`177shop-filter-v2-windows.zip`
  - 离线非 exe 版：`filter-zh.html` / `filter-zh-tw.html` / `filter-en.html`
  - 免费配置包：`177shop-filter-config-pack-v2.zip`（样本过滤器 + 129 件通货 S/A/B/C/D/E 分级表 CSV/JSON + 说明）
- 物价为 2026-12-17/18 快照，**非实时价格**，请按市价调整阈值后重新导出。

## 支持与高级版（Pro 预告）

- 开荒助手与过滤器工具**免费使用**，不设付费墙，现有功能不会因为将来推出高级版而被收回。
- 自愿支持入口（Ko-fi / GitHub Sponsors）**尚未开通**，收款方式确认后会在这里和 `.github/FUNDING.yml` 同步公布；在此之前不要向任何冒名链接付款。
- 高级版（Pro）仍在规划中：设想方向是过滤器配置包的赛季更新与更细的分级预设。**尚未上线、尚未定价、没有发售日期**，请不要为未上线功能预付。
- 配套网站：[177shop.com 流放2工具箱](https://177shop.com/) —— 开荒攻略、职业攻略、进度工具与第三方工具导航，简体 / 繁體 / English 三语。

非官方粉丝工具，与 Grinding Gear Games 无关。
