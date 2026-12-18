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
QScrollBar:vertical{background:#14181f;width:13px;margin:0;border-left:1px solid #2c333f;}
QScrollBar::handle:vertical{background:#7d8aa0;border-radius:6px;min-height:48px;margin:2px;}
QScrollBar::handle:vertical:hover{background:#a8b6cc;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical{background:transparent;}
QCheckBox::indicator{width:18px;height:18px;}
"""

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
        top.addWidget(_big_label(reward.get('title') or '奖励待确认', 15, '#f6f1e6', True), 1)
        layout.addLayout(top)
        _zone = ZONE_BY_ID.get(reward.get('zone')) or {}
        _map = ' '.join(x for x in [_zone.get('zh', ''), _zone.get('en', '')] if x) or '地图待确认'
        _lv = _zone.get('level')
        _lv_text = f'约{_lv}级' if _lv else '等级待确认'
        layout.addWidget(_big_label(f'地图：{_map}  ·  {_lv_text}', 13, '#9fc7e8', True))
        if reward.get('detail'):
            layout.addWidget(_big_label(reward['detail'], 13, '#d8d3c8'))
        if reward.get('turn_in'):
            layout.addWidget(_big_label('交付／确认：' + reward['turn_in'], 13, '#f5c87e'))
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
        self.resize(700, min(800, _avail.height() - 60) if _avail else 800)
        self.setMinimumSize(620, 560)
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 12, 14, 12)
        root.setSpacing(8)
        root.addWidget(_big_label(
            '红色为永久成长，橙色为关键进度，蓝色为实用解锁。勾选仅修改助手本地记录。',
            14, '#e2d3ac'))
        tabs = QTabWidget()
        tabs.setStyleSheet(
            'QTabBar::tab{background:#242b34;padding:8px 14px;color:#ddd;font-size:14px;}'
            'QTabBar::tab:selected{background:#51442b;color:#ffe4a3;font-weight:600;}'
            'QTabWidget::pane{border:1px solid #3a414c;}' + _SCROLL_QSS)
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
                    16, '#f0cd82', True))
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
        self.setStyleSheet(self.styleSheet() + _SCROLL_QSS)
        self.scroll.verticalScrollBar().setSingleStep(32)
        self.reward_layout.setSpacing(10)
        self.reward_title.setStyleSheet(
            'color:#f2d28a;font-size:18px;font-weight:600;background:transparent;')
        # 读取等级卡压缩, 空间让给必拿区
        self.level_label.setStyleSheet(
            'color:#ffffff;font-size:20px;font-weight:600;background:transparent;')
        self.recommend_title.setStyleSheet(
            'color:#fff3d5;font-size:16px;font-weight:600;background:transparent;')
        self.recommend_detail.setStyleSheet(
            'color:#d0d1d4;font-size:12px;font-weight:400;background:transparent;')
        self.target_label.setStyleSheet(
            'color:#e7c678;font-size:11px;font-weight:600;background:transparent;')
        self.next_label.setStyleSheet(
            'color:#b8c9d8;font-size:11px;font-weight:400;background:transparent;')
        _card = self.recommend_title.parentWidget()
        if _card is not None and _card.layout() is not None:
            _card.layout().setContentsMargins(12, 8, 12, 8)
            _card.layout().setSpacing(3)
        self.reward_count.setStyleSheet(
            'color:#aaa79f;font-size:12px;font-weight:400;background:transparent;')
        self.scroll.setMinimumHeight(120)
        self.scroll.viewport().setAutoFillBackground(True)
        self.scroll.setStyleSheet('QScrollArea{background:#11141a;border:none;}')
        # 根间距与推荐流派卡小幅收紧, 总高不涨
        _root = self.centralWidget().layout()
        if _root is not None:
            _root.setContentsMargins(14, 10, 14, 10)
            _root.setSpacing(6)
        self.build_title.setStyleSheet(
            'color:#fff3d5;font-size:15px;font-weight:600;background:transparent;')
        _bcard = self.build_title.parentWidget()
        if _bcard is not None and _bcard.layout() is not None:
            _bcard.layout().setContentsMargins(12, 7, 12, 7)
            _bcard.layout().setSpacing(3)
    except Exception:
        pass
MainWindow._build_ui = _build_ui_v291
'''


def patch_ui(code):
    orig = marshal.dumps(code)
    src = "import marshal as _marshal\nexec(_marshal.loads(%r), globals())\n" % (orig,) + UI_MUT
    return compile(src, 'app/ui.py', 'exec')


PATCHERS = {'app.ui': patch_ui}
