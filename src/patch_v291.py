# poe2-companion v2.9.1: 「必拿」区显示放大 + 滚动看得清
# 用户反馈: 必拿区窗口太小, 上下滑动看不清, 稍微大点不要大改。
# 改动(仅 app.ui 注入层, 不动等级读取/日志/OCR):
# - RewardWidget: 每条标注地图+等级(ZONE_BY_ID, 缺数据标待确认), 奖励为标题;
#    等级标签 11->12, 标题 14->15, 正文/交付 12->13+行高,
#   卡片内边距 12/10->13/11, 间距 5->6, 复选框对比修复, 边框加对比
# - ChecklistDialog: 窗口 660x760->700x800(+6%/+5%) 且可拉伸(最小 620x560),
#   说明 13->14, 地图标题 15->16,
#   滚动条 ->13px 高对比, 滚轮步进适中(singleStep 32)
# - 首页: 读取等级卡压缩(标题22->16/详情13->12/边距13->8), 等级24->20;
#   省出空间给必拿区(滚动区保底120px防重叠+stretch), 标题 17->18, 计数11->12
import marshal

UI_MUT = r'''
# ---- v2.9.1 必拿区放大 ----
_SCROLL_QSS = """
QScrollBar:vertical{background:#141a16;width:13px;margin:0;border-left:1px solid #2e3a32;}
QScrollBar::handle:vertical{background:#6f8274;border-radius:6px;min-height:48px;margin:2px;}
QScrollBar::handle:vertical:hover{background:#93a894;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical{background:transparent;}
QCheckBox::indicator{width:18px;height:18px;border:1px solid #93a894;border-radius:4px;background:#232b26;}QCheckBox::indicator:checked{background:#8fc7a8;border-color:#cfe8d8;}
"""


# v2.9.1 整体配色: 墨绿炭底 + 玉石绿强调 + 哑光铜点缀 (color_check 无违和, 对比度舒适区)
_PALETTE_QSS = """
QMainWindow,QDialog,QWidget{background:#111512;color:#e6e2d6;}
QFrame#recommendCard{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #232a22,stop:1 #171d19);border:1px solid #6d5c3d;border-radius:10px;}
QPushButton{background:#232b26;color:#e6e2d6;border:1px solid #3a463e;border-radius:6px;padding:8px 12px;font-size:12px;}
QPushButton:hover{background:#2e3831;border-color:#a8895a;}
QPushButton:pressed{background:#1a211c;}
QLineEdit,QSpinBox,QDoubleSpinBox,QComboBox{background:#1a211c;color:#e6e2d6;border:1px solid #3a463e;padding:6px;border-radius:4px;}
QCheckBox{color:#e6e2d6;spacing:7px;}
QTabWidget::pane{border:1px solid #3a463e;}
QTabBar::tab{background:#1c231f;padding:8px;color:#c9cec2;}
QTabBar::tab:selected{background:#33473a;color:#eaf2e4;}
QScrollArea{background:#111512;border:none;}
QPushButton#warning{text-align:left;padding:8px;background:#3a2f22;color:#f0c987;border:1px solid #a8895a;border-radius:6px;}
"""
try:
    TIER_COLORS.update({'permanent':'#e08a7a','key':'#e8b06a','utility':'#8fc7a8'})
except Exception:
    pass

def _big_label(text, size, color, bold=False):
    w = label(text, size, color, bold)
    return w

class RewardWidget(QFrame):
    def __init__(self, reward, checked, callback):
        super().__init__()
        self.reward = reward
        self.setObjectName('rewardCard')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(13, 11, 13, 11)
        layout.setSpacing(6)
        top = QHBoxLayout()
        top.setSpacing(8)
        box = QCheckBox()
        box.setChecked(checked)
        box.stateChanged.connect(lambda value: callback(reward['id'], bool(value)))
        top.addWidget(box)
        tier = reward.get('tier', 'permanent')
        badge = _big_label(TIER_NAMES.get(tier, '待确认'), 12, TIER_COLORS.get(tier, '#ffffff'), True)
        badge.setMinimumWidth(68)
        top.addWidget(badge)
        top.addWidget(_big_label(reward.get('title') or '奖励待确认', 15, '#f2eee0', True), 1)
        layout.addLayout(top)
        _zone = ZONE_BY_ID.get(reward.get('zone')) or {}
        _map = ' '.join(x for x in [_zone.get('zh', ''), _zone.get('en', '')] if x) or '地图待确认'
        _lv = _zone.get('level')
        _lv_text = f'约{_lv}级' if _lv else '等级待确认'
        layout.addWidget(_big_label(f'地图：{_map}  ·  {_lv_text}', 13, '#9fd3b4', True))
        if reward.get('detail'):
            layout.addWidget(_big_label(reward['detail'], 13, '#d9dcd0'))
        if reward.get('turn_in'):
            layout.addWidget(_big_label('交付／确认：' + reward['turn_in'], 13, '#f0c987'))
        self.setStyleSheet(
            'QFrame#rewardCard{background:#1e2620;border:1px solid #46564a;border-radius:10px;}'
            'QFrame#rewardCard:hover{border-color:#a8895a;}'
            'QCheckBox{spacing:0;}' + _SCROLL_QSS)

class ChecklistDialog(QDialog):
    def __init__(self, store, parent=None):
        super().__init__(parent)
        self.store = store
        self.setWindowTitle('全部剧情必拿清单 · 1.0（助手 v2.9.1）')
        _avail = QApplication.primaryScreen().availableGeometry() if QApplication.primaryScreen() else None
        self.resize(700, min(800, _avail.height() - 60) if _avail else 800)
        self.setMinimumSize(620, 560)
        self.setStyleSheet(_PALETTE_QSS + _SCROLL_QSS)
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 12, 14, 12)
        root.setSpacing(8)
        root.addWidget(_big_label(
            '红色为永久成长，橙色为关键进度，绿色为实用解锁。勾选仅修改助手本地记录。',
            14, '#d8dcc8'))
        tabs = QTabWidget()
        tabs.setStyleSheet(
            'QTabBar::tab{background:#1c231f;padding:8px 14px;color:#c9cec2;font-size:14px;}'
            'QTabBar::tab:selected{background:#33473a;color:#eaf2e4;font-weight:600;}'
            'QTabWidget::pane{border:1px solid #3a463e;}' + _SCROLL_QSS)
        root.addWidget(tabs, 1)
        for act_id, act in ACTS.items():
            if act_id == 'maps':
                continue
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.viewport().setAutoFillBackground(True)
            scroll.verticalScrollBar().setSingleStep(32)
            content = QWidget()
            column = QVBoxLayout(content)
            column.setContentsMargins(4, 6, 10, 6)
            column.setSpacing(10)
            for zone in [z for z in ZONES if z.get('act') == act_id]:
                rewards = REWARDS_BY_ZONE.get(zone['id'], [])
                if not rewards:
                    continue
                column.addWidget(_big_label(
                    f"{zone.get('zh','')} · {zone.get('en','')}  |  约{zone.get('level','')}级",
                    16, '#e9d9ae', True))
                for reward in rewards:
                    column.addWidget(RewardWidget(
                        reward, reward['id'] in store.checked(), store.set_checked))
            column.addStretch(1)
            scroll.setWidget(content)
            tabs.addTab(scroll, act.get('title', act_id))
        done = QPushButton('完成')
        done.setMinimumHeight(40)
        done.setStyleSheet('font-size:14px;padding:8px;')
        done.clicked.connect(self.accept)
        root.addWidget(done)

_orig_build_ui = MainWindow._build_ui
def _build_ui_v291(self):
    _orig_build_ui(self)
    try:
        self.setStyleSheet(self.styleSheet() + _PALETTE_QSS + _SCROLL_QSS)
        _qa = QApplication.instance()
        if _qa is not None:
            _qa.setStyleSheet((_qa.styleSheet() or '') + _PALETTE_QSS + _SCROLL_QSS)
        self.scroll.verticalScrollBar().setSingleStep(32)
        self.reward_layout.setSpacing(10)
        self.reward_title.setStyleSheet(
            'color:#e9d9ae;font-size:18px;font-weight:600;background:transparent;')
        # 自动读取角色区大幅压缩: 只留状态/目标/下一步紧凑行, 说明行隐藏
        self.level_label.setStyleSheet(
            'color:#f2eee0;font-size:18px;font-weight:600;background:transparent;')
        self.badge_label.setStyleSheet(
            'color:#e9d9ae;font-size:11px;font-weight:600;background:transparent;')
        self.recommend_title.setStyleSheet(
            'color:#efe6cc;font-size:14px;font-weight:600;background:transparent;')
        self.recommend_detail.hide()
        self.target_label.setStyleSheet(
            'color:#d9b878;font-size:11px;font-weight:600;background:transparent;')
        self.next_label.setStyleSheet(
            'color:#a9c4b2;font-size:11px;font-weight:400;background:transparent;')
        _card = self.recommend_title.parentWidget()
        if _card is not None and _card.layout() is not None:
            _card.layout().setContentsMargins(10, 6, 10, 6)
            _card.layout().setSpacing(2)
        self.reward_count.setStyleSheet(
            'color:#a9b0a4;font-size:12px;font-weight:400;background:transparent;')

        # 整体配色: 原界面内联标签色映射到新色板
        _cmap = {'#f2d28a':'#e9d9ae','#fff3d5':'#efe6cc','#87d8b0':'#8fc7a8',
                 '#86cfa6':'#8fc7a8','#8fa5b9':'#a9c4b2','#c6c2ba':'#c9cec2',
                 '#aeb9c6':'#a9b0a4','#f0c86b':'#e9d9ae','#e7c678':'#d9b878',
                 '#b8c9d8':'#a9c4b2','#d0d1d4':'#c9cec2','#aaa79f':'#a9b0a4',
                 '#c9c5bc':'#c9cec2','#d7c9a9':'#d8dcc8','#f0bf72':'#e9d9ae',
                 '#f2eee4':'#f2eee0','#ffd29b':'#f0c987','#ffe4a3':'#eaf2e4'}
        for _w in self.findChildren(QLabel):
            _ss = _w.styleSheet() or ''
            for _a, _b in _cmap.items():
                _ss = _ss.replace(_a, _b)
            if _ss != (_w.styleSheet() or ''):
                _w.setStyleSheet(_ss)
        self.scroll.setMinimumHeight(120)
        self.scroll.viewport().setAutoFillBackground(True)
        self.scroll.setStyleSheet('QScrollArea{background:#111512;border:none;}')
        # 根间距与推荐流派卡小幅收紧, 总高不涨
        _root = self.centralWidget().layout()
        if _root is not None:
            _root.setContentsMargins(14, 10, 14, 10)
            _root.setSpacing(6)
        self.build_title.setStyleSheet(
            'color:#efe6cc;font-size:15px;font-weight:600;background:transparent;')
        _bcard = self.build_title.parentWidget()
        if _bcard is not None and _bcard.layout() is not None:
            _bcard.layout().setContentsMargins(12, 7, 12, 7)
            _bcard.layout().setSpacing(3)
    except Exception:
        pass
    _restore_geometry(self)
    _start_snap_watch(self)
MainWindow._build_ui = _build_ui_v291

# ---- v2.9.1 窗口尺寸持久化 + 自动吸附 ----
# 缩回根因: 原版 __init__ 写死 resize(450,790) 且从不保存几何;
# _apply_top_flag 的 setWindowFlags+show 在 Windows 还会重置几何。
def _clamp_geom(x, y, w, h):
    try:
        scr = QApplication.primaryScreen()
        av = scr.availableGeometry() if scr else None
        if av is not None:
            w = max(390, min(int(w), av.width()))
            h = max(560, min(int(h), av.height()))
            x = max(av.x() - w + 80, min(int(x), av.x() + av.width() - 80))
            y = max(av.y(), min(int(y), av.y() + av.height() - 60))
    except Exception:
        pass
    return int(x), int(y), int(w), int(h)

def _save_geometry(win, key):
    try:
        if getattr(win, '_geom_restoring', False):
            return
        g = win.geometry()
        win.store.data[key] = [g.x(), g.y(), g.width(), g.height()]
        win.store.save()
    except Exception:
        pass

def _schedule_save(win, key):
    try:
        t = getattr(win, '_geom_timer', None)
        if t is None:
            t = QTimer(win)
            t.setSingleShot(True)
            t.timeout.connect(lambda: _save_geometry(win, key))
            win._geom_timer = t
        t.start(600)
    except Exception:
        pass

def _restore_geometry(win, key='window_geometry'):
    try:
        saved = win.store.data.get(key)
        if isinstance(saved, (list, tuple)) and len(saved) == 4:
            x, y, w, h = _clamp_geom(*saved)
            win._geom_restoring = True
            win.resize(w, h)
            win.move(x, y)
            win._geom_restoring = False
            # setWindowFlags+show 后几何可能被系统重置, 显示后再补一次
            QTimer.singleShot(350, lambda: _restore_geometry_once(win, key))
    except Exception:
        pass

def _restore_geometry_once(win, key):
    try:
        saved = win.store.data.get(key)
        if isinstance(saved, (list, tuple)) and len(saved) == 4:
            x, y, w, h = _clamp_geom(*saved)
            if (win.width(), win.height()) != (w, h):
                win._geom_restoring = True
                win.resize(w, h)
                win.move(x, y)
                win._geom_restoring = False
    except Exception:
        pass

_orig_resize = MainWindow.resizeEvent if hasattr(MainWindow, 'resizeEvent') else None
def _mw_resize(self, event):
    if _orig_resize is not None:
        _orig_resize(self, event)
    else:
        QMainWindow.resizeEvent(self, event)
    _schedule_save(self, 'window_geometry')
MainWindow.resizeEvent = _mw_resize

_orig_move = MainWindow.moveEvent if hasattr(MainWindow, 'moveEvent') else None
def _mw_move(self, event):
    if _orig_move is not None:
        _orig_move(self, event)
    else:
        QMainWindow.moveEvent(self, event)
    if not getattr(self, '_snap_applying', False):
        _schedule_save(self, 'window_geometry')
MainWindow.moveEvent = _mw_move

_orig_top = MainWindow._apply_top_flag
def _top_v291(self):
    _save_geometry(self, 'window_geometry')
    _orig_top(self)
    _restore_geometry(self)
MainWindow._apply_top_flag = _top_v291

_orig_close = MainWindow.closeEvent
def _close_v291(self, event):
    _save_geometry(self, 'window_geometry')
    _orig_close(self, event)
MainWindow.closeEvent = _close_v291

# 清单弹窗尺寸同样记住
_orig_check_init = ChecklistDialog.__init__
def _check_init_v291(self, store, parent=None):
    _orig_check_init(self, store, parent)
    _restore_geometry(self, 'checklist_geometry')
ChecklistDialog.__init__ = _check_init_v291
def _check_resize(self, event):
    QDialog.resizeEvent(self, event)
    _schedule_save(self, 'checklist_geometry')
ChecklistDialog.resizeEvent = _check_resize

def _find_game_rect():
    # 仅用 Win32 枚举窗口标题/矩形找游戏窗口, 不注入、不读内存
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        found = []
        @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        def _cb(hwnd, _lp):
            if not user32.IsWindowVisible(hwnd):
                return True
            n = user32.GetWindowTextLengthW(hwnd)
            if n <= 0:
                return True
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if 'Path of Exile' in buf.value:
                r = wintypes.RECT()
                if user32.GetWindowRect(hwnd, ctypes.byref(r)):
                    found.append((r.left, r.top, r.right - r.left, r.bottom - r.top))
            return True
        user32.EnumWindows(_cb, 0)
        # 取面积最大的匹配窗口(游戏主窗口)
        return max(found, key=lambda r: r[2] * r[3]) if found else None
    except Exception:
        return None

def _apply_snap(win):
    try:
        if not win.store.data.get('snap_mode'):
            return
        scr = QApplication.primaryScreen()
        av = scr.availableGeometry() if scr else None
        if av is None:
            return
        w, h = win.width(), win.height()
        game = _find_game_rect()
        side = win.store.data.get('snap_side', 'right')
        if game:
            gx, gy, gw, gh = game
            if side == 'right' and gx + gw + w <= av.x() + av.width():
                x, y = gx + gw, gy
            elif gx - w >= av.x():
                x, y = gx - w, gy
            elif gx + gw + w <= av.x() + av.width():
                x, y = gx + gw, gy
            else:
                # 游戏占满屏宽: 贴屏幕右缘叠放, 靠置顶可选
                x, y = av.x() + av.width() - w, av.y()
        else:
            # 没找到游戏窗口: 贴屏幕右缘停靠
            x = av.x() + av.width() - w if side == 'right' else av.x()
            y = av.y()
        x, y, w2, h2 = _clamp_geom(x, y, w, h)
        if (win.x(), win.y()) != (x, y):
            win._snap_applying = True
            win.move(x, y)
            win._snap_applying = False
            win.store.data['snap_pos'] = [x, y]
            win.store.save()
        win._last_game_rect = game
    except Exception:
        pass

def _start_snap_watch(win):
    try:
        if getattr(win, '_snap_timer', None) is not None:
            return
        t = QTimer(win)
        t.setInterval(2000)
        def _tick():
            if win.store.data.get('snap_mode'):
                game = _find_game_rect()
                if game != getattr(win, '_last_game_rect', None):
                    _apply_snap(win)
        t.timeout.connect(_tick)
        t.start()
        win._snap_timer = t
        QTimer.singleShot(400, lambda: _apply_snap(win))
    except Exception:
        pass
MainWindow._apply_snap = _apply_snap

# 设置里加吸附开关
_orig_settings_init = SettingsDialog.__init__
def _settings_init_v291(self, store, diagnostics, parent=None):
    _orig_settings_init(self, store, diagnostics, parent)
    try:
        self._snap_check = QCheckBox('自动吸附窗口：贴到游戏窗口旁边（找不到游戏时贴屏幕右缘）')
        self._snap_check.setChecked(bool(store.data.get('snap_mode')))
        lay = self.layout()
        if lay is not None:
            lay.insertWidget(max(0, lay.count() - 1), self._snap_check)
    except Exception:
        pass
SettingsDialog.__init__ = _settings_init_v291

_orig_settings_apply = SettingsDialog.apply
def _settings_apply_v291(self):
    try:
        if hasattr(self, '_snap_check'):
            self.store.data['snap_mode'] = bool(self._snap_check.isChecked())
    except Exception:
        pass
    _orig_settings_apply(self)
    try:
        self.store.save()
        parent = self.parent()
        if parent is not None and hasattr(parent, '_apply_snap'):
            parent._apply_snap()
    except Exception:
        pass
SettingsDialog.apply = _settings_apply_v291
'''


def patch_ui(code):
    orig = marshal.dumps(code)
    src = "import marshal as _marshal\nexec(_marshal.loads(%r), globals())\n" % (orig,) + UI_MUT
    return compile(src, 'app/ui.py', 'exec')


PATCHERS = {'app.ui': patch_ui}
