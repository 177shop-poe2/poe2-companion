# 开荒助手 i18n: 原版界面只换语言, 醒目语言切换条(简/EN/繁), 切换后重启生效
# 原理: 每个 app 模块外层包一层, 启动时读语言配置, 递归替换代码常量字符串后 exec 原模块
import json, marshal
from pathlib import Path

HERE = Path(__file__).parent

# readers 只译显示句, 类名/正则/路径不动(OCR与日志识别靠原文)
READERS_EN = {
 '只读信息通道：Client.txt 追加读取 + 游戏窗口OCR。无注入、无内存访问、无游戏输入。':
 'Read-only: Client.txt tail + game window OCR. No injection, no memory access, no game input.',
 '只读日志已连接｜升级与换图自动同步': 'Log connected | level-ups and zone changes auto-sync',
 '只读画面识别完成': 'Screen OCR done',
 '启动时只读最后一段日志，各取最近一次升级与换图，避免重放整份历史。':
 'On start, reads only the log tail for the latest level-up and zone change.',
 '日志暂不可读：': 'Log unreadable: ',
 '未找到 Client.txt；仅使用OCR（设置里点「自动查找」可重试）':
 'Client.txt not found; OCR only (retry Auto-find in Settings)',
 '未找到可见的流放之路2游戏窗口': 'No visible Path of Exile 2 window found',
 '本次画面未读到等级或已知区域；日志仍会自动同步升级与换图':
 'No level or known zone read this time; log still auto-syncs',
 'OCR失败：': 'OCR failed: ',
 '解析游戏自动写出的升级系统消息；不发送/whois，也不操作聊天框。':
 'Parses level-up system messages; never sends /whois or touches chat.',
 '返回 (区域原文, 区域等级)，普通日志返回 (None, None)。':
 'Returns (zone text, area level); (None, None) for normal lines.',
 'OCR首次加载中（单线程小区域，仅在本机E盘运行）…': 'OCR loading first time (single-thread, local only)…',
}
READERS_TW = {
 '只读信息通道：Client.txt 追加读取 + 游戏窗口OCR。无注入、无内存访问、无游戏输入。':
 '唯讀資訊通道：Client.txt 追加讀取 + 遊戲視窗OCR。無注入、無記憶體存取、無遊戲輸入。',
 '只读日志已连接｜升级与换图自动同步': '唯讀日誌已連接｜升級與換圖自動同步',
 '只读画面识别完成': '唯讀畫面辨識完成',
 '未找到可见的流放之路2游戏窗口': '未找到可見的流亡黯道2遊戲視窗',
 '启动时只读最后一段日志，各取最近一次升级与换图，避免重放整份历史。':
 '啟動時唯讀最後一段日誌，各取最近一次升級與換圖，避免重放整份歷史。',
 '日志暂不可读：': '日誌暫不可讀：',
 '未找到 Client.txt；仅使用OCR（设置里点「自动查找」可重试）':
 '未找到 Client.txt；僅使用OCR（設定裡點「自動尋找」可重試）',
 '本次画面未读到等级或已知区域；日志仍会自动同步升级与换图':
 '本次畫面未讀到等級或已知區域；日誌仍會自動同步升級與換圖',
 'OCR失败：': 'OCR失敗：',
 '解析游戏自动写出的升级系统消息；不发送/whois，也不操作聊天框。':
 '解析遊戲自動寫出的升級系統訊息；不發送/whois，也不操作聊天框。',
 '返回 (区域原文, 区域等级)，普通日志返回 (None, None)。':
 '回傳 (區域原文, 區域等級)，普通日誌回傳 (None, None)。',
 'OCR首次加载中（单线程小区域，仅在本机E盘运行）…': 'OCR首次載入中（單執行緒小區域，僅在本機執行）…',
}

# patch_v291 注入文案(不在模块常量清单里)
PATCH_EN = {
 '职业成长／装备': 'Class / Gear', '天赋图片': 'Passive tree',
 '等级总览': 'Levels', '全部清单': 'Checklist', '工具站': 'Tools',
 '交付／确认：': 'Turn in / confirm: ', '保存样本过滤器到游戏目录': 'Save sample filter to game folder',
 '全部剧情必拿清单 · 1.0（助手 v2.9.2）': 'Campaign Must-Grab Checklist · 1.0 (Companion v2.9.2)',
 '只读日志已连接｜升级与换图自动同步': 'Log connected | level-ups and zone changes auto-sync',
 '地图待确认': 'Zone TBC', '地图：': 'Zone: ', '奖励待确认': 'Reward TBC', '完成': 'Done',
 '待确认': 'TBC', '打开过滤器（网站新版）': 'Open Filter Maker (website)',
 '日志暂不可读：': 'Log unreadable: ',
 '未找到 Client.txt；仅使用OCR（设置里点「自动查找」可重试）':
 'Client.txt not found; OCR only (retry Auto-find in Settings)',
 '样本过滤器保存失败：': 'Sample filter save failed: ',
 '样本过滤器已保存：': 'Sample filter saved: ', '等级待确认': 'Level TBC',
 '红色为永久成长，蓝色为关键进度，绿色为实用解锁。勾选仅修改助手本地记录。':
 'Red = permanent growth, blue = key progress, green = utility unlocks. Ticks only change local records.',
 '约': '~', '级': '', '自动吸附窗口：贴到游戏窗口旁边（找不到游戏时贴屏幕右缘）':
 'Auto-dock: stick beside the game window (right screen edge if not found)',
 '，游戏设置里选择它即可': ', then select it in game settings',
 '  |  约': '  |  ~',
}
PATCH_TW = {
 '交付／确认：': '交付／確認：', '保存样本过滤器到游戏目录': '儲存範例過濾器到遊戲目錄',
 '全部剧情必拿清单 · 1.0（助手 v2.9.2）': '全部劇情必拿清單 · 1.0（助手 v2.9.2）',
 '地图待确认': '地圖待確認', '地图：': '地圖：', '奖励待确认': '獎勵待確認',
 '待确认': '待確認', '打开过滤器（网站新版）': '開啟過濾器（網站新版）',
 '样本过滤器保存失败：': '範例過濾器儲存失敗：', '样本过滤器已保存：': '範例過濾器已儲存：',
 '等级待确认': '等級待確認',
 '红色为永久成长，蓝色为关键进度，绿色为实用解锁。勾选仅修改助手本地记录。':
 '紅色為永久成長，藍色為關鍵進度，綠色為實用解鎖。勾選僅修改助手本機記錄。',
 '自动吸附窗口：贴到游戏窗口旁边（找不到游戏时贴屏幕右缘）':
 '自動吸附視窗：貼到遊戲視窗旁邊（找不到遊戲時貼螢幕右緣）',
 '，游戏设置里选择它即可': '，在遊戲設定裡選它即可',
}

WRAPPER = r'''
import marshal as _m, os as _os, types as _types
from pathlib import Path as _Path
_LANG_FILE = _Path.home() / '.poe2companion_lang'
def _detect_client_lang():
    # 自动识别客户端语言: 读 Client.txt 尾部日志格式 (国服简体/台服繁体/国际服英文)
    _cands = []
    _env = _os.environ.get('POE2_CLIENT_TXT')
    if _env:
        _cands.append(_Path(_env))
    _home = _Path.home()
    _cands += [_home / 'Documents' / 'My Games' / 'Path of Exile 2' / 'logs' / 'Client.txt',
               _home / 'Documents' / 'My Games' / 'Path of Exile 2' / 'Client.txt']
    for _drive in ('C:', 'D:', 'E:', 'F:'):
        _cands += [_Path(_drive + '\\WeGameApps\\rail_apps\\流放之路2\\logs\\Client.txt'),
                   _Path(_drive + '\\WeGameApps\\rail_apps\\Path of Exile 2\\logs\\Client.txt'),
                   _Path(_drive + '\\Program Files (x86)\\Grinding Gear Games\\Path of Exile 2\\logs\\Client.txt'),
                   _Path(_drive + '\\Grinding Gear Games\\Path of Exile 2\\logs\\Client.txt'),
                   _Path(_drive + '\\Program Files (x86)\\Steam\\steamapps\\common\\Path of Exile 2\\logs\\Client.txt')]
    _cands = sorted({str(_p): _p for _p in _cands}.values(),
                    key=lambda _p: _p.stat().st_mtime if _p.is_file() else 0, reverse=True)
    for _p in _cands:
        try:
            if not _p.is_file():
                continue
            with open(_p, 'rb') as _f:
                _f.seek(0, 2)
                _size = _f.tell()
                _f.seek(max(0, _size - 262144))
                _text = _f.read().decode('utf-8', 'ignore')
        except Exception:
            continue
        _sys = '\n'.join(_l for _l in _text.splitlines() if '[INFO Client' in _l)
        _en = _sys.count('is now level') + _sys.count('You have entered')
        _tw = sum(_sys.count(_k) for _k in ('現在等級為','目前等級為','進入','現在是'))
        _zh = sum(_sys.count(_k) for _k in ('现在等级为','目前等级为','进入','升到了','已升到','现在是'))
        _best = max((_en, 'en'), (_tw, 'tw'), (_zh, 'zh'))
        if _best[0] > 0:
            return _best[1]
    return None
try:
    _saved = _LANG_FILE.read_text(encoding='utf-8').strip()
except Exception:
    _saved = ''
if _saved in ('zh', 'en', 'tw'):
    _LANG, _LANG_MANUAL = _saved, True
else:
    _LANG = _os.environ.get('POE2COMPANION_LANG') or _detect_client_lang() or 'zh'
    _LANG_MANUAL = False
_DICT = _I18N_DICTS.get(_LANG, {})
_KEYS = sorted((k for k in _DICT if len(k) >= 2), key=len, reverse=True)
def _tr(s):
    if not _DICT or not any('\u4e00' <= c <= '\u9fff' for c in s):
        return s
    if s in _DICT:
        return _DICT[s]
    for k in _KEYS:
        if k in s:
            s = s.replace(k, _DICT[k])
    return s
def _fix_const(x):
    if isinstance(x, str):
        return _tr(x)
    if isinstance(x, tuple):
        return tuple(_fix_const(i) for i in x)
    if hasattr(x, 'co_consts'):
        return x.replace(co_consts=tuple(_fix_const(c) for c in x.co_consts))
    if isinstance(x, bytes) and len(x) > 100:
        try:
            c = _m.loads(x)
        except Exception:
            return x
        if hasattr(c, 'co_consts'):
            return _m.dumps(_fix_const(c))
    return x
exec(_fix_const(_m.loads(_ORIG_BYTES)), globals())
'''

LANG_BAR = r'''
# ---- 醒目语言切换条: 简体中文 | English | 繁體中文 ----
try:
    _orig_build_ui_i18n = MainWindow._build_ui
    def _build_ui_i18n(self):
        _orig_build_ui_i18n(self)
        try:
            from PySide6.QtWidgets import QHBoxLayout as _H, QPushButton as _B, QWidget as _W, QLabel as _L
            _bar = _W()
            _lay = _H(_bar)
            _lay.setContentsMargins(10, 8, 10, 8)
            _lay.setSpacing(8)
            _title = _L('🌐')
            _title.setStyleSheet('font-size:14px;font-weight:bold;color:#9fd3b4;')
            _lay.addWidget(_title)
            _cur = _LANG if _LANG_MANUAL else 'auto'
            for _code, _name in (('auto', 'Auto'), ('zh', '简体'), ('en', 'EN'), ('tw', '繁體')):
                _btn = _B(('● ' if _code == _cur else '') + _name)
                _btn.setMinimumHeight(36)
                _btn.setStyleSheet(
                    'font-size:14px;font-weight:bold;border-radius:8px;padding:6px 4px;'
                    + ('background:#2e5a44;color:#ffffff;border:2px solid #9fd3b4;'
                       if _code == _cur else
                       'background:#1e2620;color:#e4e8e2;border:2px solid #7fb69a;'))
                def _make(c=_code):
                    def _go():
                        try:
                            if c == 'auto':
                                _LANG_FILE.unlink(missing_ok=True)
                            else:
                                _LANG_FILE.write_text(c, encoding='utf-8')
                        except Exception:
                            return
                        import subprocess as _sp, sys as _sys
                        try:
                            _sp.Popen([_sys.executable] + _sys.argv[1:])
                        except Exception:
                            pass
                        from PySide6.QtWidgets import QApplication as _QA
                        _QA.quit()
                    return _go
                _btn.clicked.connect(_make())
                _lay.addWidget(_btn, 1)
            _bar.setStyleSheet('background:#16211a;border:2px solid #7fb69a;border-radius:10px;')
            _central = self.centralWidget()
            if _central is not None and _central.layout() is not None:
                _central.layout().insertWidget(0, _bar)
        except Exception:
            pass
    MainWindow._build_ui = _build_ui_i18n
except Exception:
    pass
'''


def load_dicts():
    en = {}
    for f in ('en_dict_content.json', 'en_dict_ui.json'):
        p = HERE / f
        if p.exists():
            en.update(json.loads(p.read_text(encoding='utf-8')))
    en.update(PATCH_EN)
    tw = json.loads((HERE / 'tw_dict.json').read_text(encoding='utf-8'))
    tw.update(PATCH_TW)
    return en, tw


def make_patcher(module_name):
    en, tw = load_dicts()
    if module_name == 'app.readers':
        dicts = {'en': READERS_EN, 'tw': READERS_TW}
    else:
        dicts = {'en': en, 'tw': tw}

    def patch(code):
        orig = marshal.dumps(code)
        src = '_ORIG_BYTES = %r\n_I18N_DICTS = %r\n' % (orig, dicts) + WRAPPER
        if module_name == 'app.data':
            src += "\ntry:\n    if _LANG == 'en':\n        for _z in ZONES:\n            _z['zh'] = ''\nexcept Exception:\n    pass\n"
        if module_name == 'app.ui':
            src += LANG_BAR
        return compile(src, module_name + '_i18n', 'exec')

    return patch
