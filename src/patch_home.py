# poe2-companion v2.8 补丁：在 v2.7 打包字节码上改首页
# - 首页直接显示推荐流派/学什么技能/辅助/天赋方向（识别职业后自动切换，refresh_all 驱动）
# - 删「1.0前瞻」按钮，换 177shop.com 入口链接按钮
# - 首页手动填等级（填一次，之后日志升级自动跟随；on_log_level 不变）
# - 天赋/职业成长弹窗原已按 store.character_class 自动选职业，保持不变
# 实现：整段替换 MainWindow._build_ui 与 MainWindow.refresh_all 的 code object，
# 其余模块与原功能（OCR/日志/地图/必拿）不动。
import types

NEW_METHODS_SRC = r'''
def _build_ui(self):
    central = QWidget()
    self.setCentralWidget(central)
    root = QVBoxLayout(central)
    root.setContentsMargins(16, 14, 16, 14)
    root.setSpacing(8)
    header = QHBoxLayout()
    title_box = QVBoxLayout()
    title_box.addWidget(label('流放之路2 · 开荒助手', 21, '#f2d28a', True))
    title_box.addWidget(label('只读屏幕／日志  ·  无注入  ·  不修改游戏', 11, '#86cfa6'))
    header.addLayout(title_box, 1)
    settings = QPushButton('设置')
    settings.clicked.connect(self.open_settings)
    header.addWidget(settings)
    root.addLayout(header)
    self.status_label = label('正在启动只读监测…', 11, '#8fa5b9')
    root.addWidget(self.status_label)
    stats = QHBoxLayout()
    self.level_label = label('等级 --', 24, '#ffffff', True)
    stats.addWidget(self.level_label)
    stats.addStretch(1)
    # 手动填等级：填一次即可，之后升级由日志自动跟随
    stats.addWidget(label('手动等级', 11, '#8fa5b9'))
    self.level_spin = QSpinBox()
    self.level_spin.setRange(0, 100)
    self.level_spin.setMaximumWidth(68)
    self.level_spin.setSpecialValueText('未填')
    self.level_spin.setToolTip('日志只在升级时写等级。先手动填当前等级，之后升级自动跟随，不用再填。')
    _lv = self.store.data.get('level')
    self.level_spin.setValue(int(_lv) if _lv else 0)
    def _manual_level(value):
        if value:
            self.store.data.update({'level': int(value), 'level_source': '手动填写（之后日志升级自动跟随）'})
            self.store.save()
            self.refresh_all()
    self.level_spin.valueChanged.connect(_manual_level)
    stats.addWidget(self.level_spin)
    self.act_label = label('章节未识别', 14, '#c6c2ba', True)
    stats.addWidget(self.act_label)
    root.addLayout(stats)
    self.area_label = label('当前地图：等待日志或画面识别', 13, '#aeb9c6')
    root.addWidget(self.area_label)
    self.class_label = label('职业：等待自动识别', 14, '#87d8b0', True)
    root.addWidget(self.class_label)
    tools = QHBoxLayout()
    overview_button = QPushButton('等级总览')
    overview_button.clicked.connect(self.open_overview)
    tools.addWidget(overview_button)
    build_button = QPushButton('职业成长／装备')
    build_button.clicked.connect(self.open_build_guide)
    tools.addWidget(build_button)
    talent_button = QPushButton('天赋图片')
    talent_button.clicked.connect(self.open_talent_guide)
    tools.addWidget(talent_button)
    site_button = QPushButton('177shop.com 工具站')
    site_button.setToolTip('打开 https://177shop.com（工具/攻略/过滤器制作）')
    site_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl('https://177shop.com')))
    tools.addWidget(site_button)
    root.addLayout(tools)
    # 首页流派/技能/辅助/天赋推荐卡（按识别到的职业自动切换）
    build_card = QFrame()
    build_card.setObjectName('recommendCard')
    build_layout = QVBoxLayout(build_card)
    build_layout.setContentsMargins(14, 10, 14, 10)
    build_layout.setSpacing(4)
    self.build_title = label('推荐流派：等待识别职业', 16, '#fff3d5', True)
    build_layout.addWidget(self.build_title)
    self.build_detail = label('识别到职业后，这里直接显示学什么技能、辅助宝石顺序和天赋方向。也可以在设置里校正职业。', 12, '#d0d1d4')
    build_layout.addWidget(self.build_detail)
    root.addWidget(build_card)
    card = QFrame()
    card.setObjectName('recommendCard')
    card_layout = QVBoxLayout(card)
    card_layout.setContentsMargins(14, 13, 14, 13)
    self.badge_label = label('等待同步', 11, '#f0c86b', True)
    card_layout.addWidget(self.badge_label)
    self.recommend_title = label('请先同步角色等级', 22, '#fff3d5', True)
    card_layout.addWidget(self.recommend_title)
    self.recommend_detail = label('启动后自动读取；升级由游戏日志自动同步，无需记得按刷新。', 13, '#d0d1d4')
    card_layout.addWidget(self.recommend_detail)
    info_row = QHBoxLayout()
    self.target_label = label('目标：—', 12, '#e7c678', True)
    info_row.addWidget(self.target_label)
    info_row.addStretch(1)
    card_layout.addLayout(info_row)
    self.next_label = label('下一步：—', 12, '#b8c9d8')
    card_layout.addWidget(self.next_label)
    root.addWidget(card)
    self.warning = QPushButton('')
    self.warning.setObjectName('warning')
    self.warning.setStyleSheet('QPushButton#warning{text-align:left;padding:8px;background:#492f25;color:#ffd29b;border:1px solid #9a603e;border-radius:6px;}')
    self.warning.clicked.connect(self.warning.hide)
    self.warning.hide()
    root.addWidget(self.warning)
    reward_header = QHBoxLayout()
    self.reward_title = label('当前地图必拿', 17, '#f2d28a', True)
    reward_header.addWidget(self.reward_title)
    reward_header.addStretch(1)
    all_button = QPushButton('全部清单')
    all_button.clicked.connect(self.open_checklist)
    reward_header.addWidget(all_button)
    root.addLayout(reward_header)
    self.reward_count = label('', 11, '#aaa79f')
    root.addWidget(self.reward_count)
    self.scroll = QScrollArea()
    self.scroll.setWidgetResizable(True)
    self.scroll.setFrameShape(QFrame.NoFrame)
    self.reward_content = QWidget()
    self.reward_layout = QVBoxLayout(self.reward_content)
    self.reward_layout.setContentsMargins(0, 0, 0, 0)
    self.reward_layout.setSpacing(8)
    self.scroll.setWidget(self.reward_content)
    root.addWidget(self.scroll, 1)
    root.addWidget(label('补充识别：打开游戏人物界面 → Alt＋鼠标左键', 11, '#87d8b0'))
    buttons = QHBoxLayout()
    scan = QPushButton('补充识别  Alt＋左键')
    scan.setToolTip('先打开游戏人物界面，让等级和职业可见，再按Alt＋鼠标左键。')
    scan.clicked.connect(self.request_scan)
    buttons.addWidget(scan, 1)
    self.mode_button = QPushButton('')
    self.mode_button.clicked.connect(self.toggle_mode)
    buttons.addWidget(self.mode_button)
    root.addLayout(buttons)
    self.setStyleSheet("""
            QMainWindow,QDialog,QWidget{background:#11141a;color:#ddd;}
            QFrame#recommendCard{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #29251d,stop:1 #1a2028);border:1px solid #76653e;border-radius:10px;}
            QPushButton{background:#272d36;color:#eee;border:1px solid #414a58;border-radius:6px;padding:8px 12px;font-size:12px;}
            QPushButton:hover{background:#35404d;border-color:#b89553;} QPushButton:pressed{background:#1b2027;}
            QLineEdit,QSpinBox,QDoubleSpinBox,QComboBox{background:#1c222b;color:#eee;border:1px solid #3b4654;padding:6px;border-radius:4px;}
            QCheckBox{color:#ddd;spacing:7px;} QTabWidget::pane{border:1px solid #3a414c;} QTabBar::tab{background:#242b34;padding:8px;color:#ddd;}
            QTabBar::tab:selected{background:#51442b;color:#ffe4a3;} QScrollBar:vertical{background:#171b21;width:10px;} QScrollBar::handle:vertical{background:#4b5563;border-radius:5px;}
        """)


def refresh_all(self):
    level = self.store.data.get('level')
    zone_id = self.store.data.get('zone_id')
    area_level = self.store.data.get('area_level')
    rec = recommend(level, zone_id, area_level, self.store.data.get('mode', 'fast'))
    self.level_label.setText('等级 ' + (str(level) if level else '--'))
    if getattr(self, 'level_spin', None) is not None and level:
        self.level_spin.blockSignals(True)
        self.level_spin.setValue(int(level))
        self.level_spin.blockSignals(False)
    character_class = self.store.data.get('character_class') or '等待自动识别'
    self.class_label.setText('职业：' + character_class + '｜推荐已切换')
    self.act_label.setText(rec.act_title)
    zone = ZONE_BY_ID.get(zone_id)
    self.area_label.setText('当前地图：' + f'{zone_name(zone_id)}' + ('｜实际区域等级 ' + str(area_level) if area_level else ''))
    self.badge_label.setText(rec.badge)
    self.recommend_title.setText(rec.title)
    self.recommend_detail.setText(rec.detail)
    self.target_label.setText('目标：' + rec.target)
    self.next_label.setText('下一步：' + rec.next_zone)
    self.mode_button.setText('模式：' + ('稳健' if self.store.data.get('mode') == 'steady' else '极速'))
    # 首页流派/技能/辅助/天赋：按识别到的职业自动切换
    try:
        key = class_key(character_class)
        build = BUILDS.get(key) if key else None
        if build:
            self.build_title.setText('推荐流派：' + build.get('title', ''))
            lines = []
            if build.get('skills'):
                lines.append('学什么技能：' + build['skills'])
            if build.get('weapon'):
                lines.append('武器：' + build['weapon'])
            routes = TALENT_ROUTES.get(key) or []
            if routes:
                route = routes[0]
                stage = infer_act(level) if level else 'act1'
                if stage not in (route.get('stages') or {}):
                    stage = 'late' if stage not in ('maps',) else 'maps'
                advice = (route.get('stages') or {}).get(stage) or ''
                lines.append('天赋（自动按本职业）：' + route.get('name', '') + '｜' + STAGE_NAMES.get(stage, stage) + '：' + advice)
            if build.get('defense'):
                lines.append('属性/防御：' + build['defense'])
            self.build_detail.setText('\n'.join(lines))
        else:
            self.build_title.setText('推荐流派：等待识别职业')
            self.build_detail.setText('识别到职业后，这里直接显示学什么技能、辅助宝石顺序和天赋方向。也可以在设置里校正职业。')
    except Exception:
        pass
    self.refresh_rewards()
'''


def _new_codes():
    mod = compile(NEW_METHODS_SRC, 'app/ui.py', 'exec')
    return {k.co_name: k for k in mod.co_consts if isinstance(k, types.CodeType)}


def patch_ui(code):
    new = _new_codes()

    def rec(c):
        consts = []
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                if c.co_name == 'MainWindow' and k.co_name in new:
                    consts.append(new[k.co_name])
                else:
                    consts.append(rec(k))
            else:
                consts.append(k)
        return c.replace(co_consts=tuple(consts))

    return rec(code)


PATCHERS = {'app.ui': patch_ui}
