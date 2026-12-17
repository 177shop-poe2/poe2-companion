# poe2-companion v2.9.1: 「必拿」区显示放大 + 滚动看得清
# 用户反馈: 必拿那里显示太小, 上下滑动看不清。
# 改动(仅 app.ui 注入层, 不动等级读取/日志/OCR):
# - RewardWidget: 等级标签 11->13, 标题 14->17, 正文/交付 12->14.5(取14)+行高,
#   卡片内边距 12/10->16/13, 间距 5->7, 复选框放大, 边框加对比
# - ChecklistDialog: 窗口 660x760->780x860 且可拉伸(最小 620x560),
#   说明 13->14.5, 地图标题 15->17, 章节页签字号加大,
#   滚动条 10px->16px 高对比, 滚轮步进加大(singleStep 42)
# - 首页当前地图必拿滚动区: 同款滚动条 + 步进, 标题 17->19
import marshal

UI_MUT = r'''
# ---- v2.9.1 必拿区放大 ----
_SCROLL_QSS = """
QScrollBar:vertical{background:#14181f;width:16px;margin:0;border-left:1px solid #2c333f;}
QScrollBar::handle:vertical{background:#7d8aa0;border-radius:7px;min-height:56px;margin:2px;}
QScrollBar::handle:vertical:hover{background:#a8b6cc;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical{background:transparent;}
QCheckBox::indicator{width:20px;height:20px;border:2px solid #8a97ad;border-radius:4px;background:#14181f;}QCheckBox::indicator:checked{background:#b89553;border-color:#e7c678;}
"""

def _big_label(text, size, color, bold=False):
    w = label(text, size, color, bold)
    w.setStyleSheet(w.styleSheet() + 'line-height:150%;')
    return w

class RewardWidget(QFrame):
    def __init__(self, reward, checked, callback):
        super().__init__()
        self.reward = reward
        self.setObjectName('rewardCard')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 13, 16, 13)
        layout.setSpacing(7)
        top = QHBoxLayout()
        top.setSpacing(10)
        box = QCheckBox()
        box.setChecked(checked)
        box.stateChanged.connect(lambda value: callback(reward['id'], bool(value)))
        top.addWidget(box)
        tier = reward.get('tier', 'permanent')
        badge = _big_label(TIER_NAMES.get(tier, tier), 13, TIER_COLORS.get(tier, '#ffffff'), True)
        badge.setMinimumWidth(86)
        top.addWidget(badge)
        top.addWidget(_big_label(reward.get('title', ''), 17, '#f6f1e6', True), 1)
        layout.addLayout(top)
        if reward.get('detail'):
            layout.addWidget(_big_label(reward['detail'], 14, '#d8d3c8'))
        if reward.get('turn_in'):
            layout.addWidget(_big_label('交付／确认：' + reward['turn_in'], 14, '#f5c87e'))
        self.setStyleSheet(
            'QFrame#rewardCard{background:#20242e;border:1px solid #46536a;border-radius:10px;}'
            'QFrame#rewardCard:hover{border-color:#8a6f3e;}'
            'QCheckBox{spacing:0;}' + _SCROLL_QSS)

class ChecklistDialog(QDialog):
    def __init__(self, store, parent=None):
        super().__init__(parent)
        self.store = store
        self.setWindowTitle('全部剧情必拿清单 · 1.0（助手 v2.9.1）')
        _avail = QApplication.primaryScreen().availableGeometry() if QApplication.primaryScreen() else None
        self.resize(780, min(860, _avail.height() - 60) if _avail else 860)
        self.setMinimumSize(620, 560)
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)
        root.addWidget(_big_label(
            '红色为永久成长，橙色为关键进度，蓝色为实用解锁。勾选仅修改助手本地记录。',
            14, '#e2d3ac'))
        tabs = QTabWidget()
        tabs.setStyleSheet(
            'QTabBar::tab{background:#242b34;padding:10px 16px;color:#ddd;font-size:15px;}'
            'QTabBar::tab:selected{background:#51442b;color:#ffe4a3;font-weight:600;}'
            'QTabWidget::pane{border:1px solid #3a414c;}' + _SCROLL_QSS)
        root.addWidget(tabs, 1)
        for act_id, act in ACTS.items():
            if act_id == 'maps':
                continue
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.verticalScrollBar().setSingleStep(42)
            content = QWidget()
            column = QVBoxLayout(content)
            column.setContentsMargins(4, 6, 10, 6)
            column.setSpacing(12)
            for zone in [z for z in ZONES if z.get('act') == act_id]:
                rewards = REWARDS_BY_ZONE.get(zone['id'], [])
                if not rewards:
                    continue
                column.addWidget(_big_label(
                    f"{zone.get('zh','')} · {zone.get('en','')}  |  约{zone.get('level','')}级",
                    17, '#f0cd82', True))
                for reward in rewards:
                    column.addWidget(RewardWidget(
                        reward, reward['id'] in store.checked(), store.set_checked))
            column.addStretch(1)
            scroll.setWidget(content)
            tabs.addTab(scroll, act.get('title', act_id))
        done = QPushButton('完成')
        done.setMinimumHeight(44)
        done.setStyleSheet('font-size:15px;padding:10px;')
        done.clicked.connect(self.accept)
        root.addWidget(done)

_orig_build_ui = MainWindow._build_ui
def _build_ui_v291(self):
    _orig_build_ui(self)
    try:
        self.setStyleSheet(self.styleSheet() + _SCROLL_QSS)
        self.scroll.verticalScrollBar().setSingleStep(42)
        self.reward_layout.setSpacing(12)
        self.reward_title.setStyleSheet(
            'color:#f2d28a;font-size:19px;font-weight:600;background:transparent;')
    except Exception:
        pass
MainWindow._build_ui = _build_ui_v291
'''


def patch_ui(code):
    orig = marshal.dumps(code)
    src = "import marshal as _marshal\nexec(_marshal.loads(%r), globals())\n" % (orig,) + UI_MUT
    return compile(src, 'app/ui.py', 'exec')


PATCHERS = {'app.ui': patch_ui}
