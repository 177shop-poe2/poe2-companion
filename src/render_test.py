import marshal, os, sys, types
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ---- stub data modules with realistic content ----
data = types.ModuleType('data')
data.ACTS = {
    'act1': {'title': '第一章 · 维尔克拉斯', 'fast': 13, 'steady': 15, 'next': 'act2'},
    'act2': {'title': '第二章 · 瓦斯蒂里', 'fast': 28, 'steady': 30, 'next': 'act3'},
    'maps': {'title': '异界', 'fast': 65, 'steady': 65, 'next': None},
}
data.ZONES = [
    {'id': 'clearfell', 'en': 'Clearfell', 'zh': '皆伐', 'act': 'act1', 'level': 2, 'aliases': [], 'farm': False},
    {'id': 'hunting', 'en': 'Hunting Grounds', 'zh': '猎场', 'act': 'act1', 'level': 10, 'aliases': [], 'farm': False},
    {'id': 'freythorn', 'en': 'Freythorn', 'zh': '弗雷索恩', 'act': 'act1', 'level': 11, 'aliases': [], 'farm': False},
    {'id': 'ogham_farm', 'en': 'Ogham Farmlands', 'zh': '奥格姆农地', 'act': 'act1', 'level': 12, 'aliases': [], 'farm': False},
    {'id': 'ogham_village', 'en': 'Ogham Village', 'zh': '奥格姆村', 'act': 'act1', 'level': 13, 'aliases': [], 'farm': False},
    {'id': 'ogham_manor', 'en': 'Ogham Manor', 'zh': '奥格姆宅第', 'act': 1 and 'act1', 'level': 15, 'aliases': [], 'farm': False},
]
def _r(rid, zone, title, detail, tier='permanent', turn_in=''):
    return {'id': rid, 'zone': zone, 'title': title, 'detail': detail, 'tier': tier, 'turn_in': turn_in}
data.REWARDS = [
    _r('r1', 'clearfell', '+10% 冰霜抗性', '击败腐朽狼群之主贝伊拉，拾取并使用奖励道具。'),
    _r('r2', 'hunting', '+2 武器组天赋点', '击败鸦铃，拾取专精之书。', turn_in='右键使用专精之书后才真正获得点数。'),
    _r('r3', 'freythorn', '+30 精魂', '净化仪式祭坛，击败迷雾之王。', turn_in='使用盛放魔髓，确认精魂已经增加。'),
    _r('r4', 'ogham_farm', '+2 武器组天赋点', '在记录点附近房屋内找到乌娜的鲁特琴。', turn_in='回城交给乌娜，再使用专精之书。'),
    _r('r5', 'ogham_village', '解锁拆解台', '找到伦利的锻造工具。', 'utility', '回城交给伦利；同联盟通常只需解锁一次。'),
    _r('r6', 'ogham_manor', '+2 武器组天赋点', '击败宅第深处的伯爵，拾取专精之书并使用。'),
]
data.ZONE_BY_ID = {z['id']: z for z in data.ZONES}
data.REWARDS_BY_ZONE = {}
for r in data.REWARDS:
    data.REWARDS_BY_ZONE.setdefault(r['zone'], []).append(r)
data.SOURCES = []
sys.modules['data'] = data

builds = types.ModuleType('builds')
builds.BUILDS = {}; builds.CLASS_ORDER = []; builds.CLASS_NAMES = {}
builds.RELEASE_1_0 = '1.0'; builds.class_key = lambda x: None
sys.modules['builds'] = builds
talents = types.ModuleType('talents')
talents.TALENT_ROUTES = {}; talents.STAGE_NAMES = {}
talents.routes_for_class = lambda k: []; talents.image_for_route = lambda r: None
talents.talent_asset = lambda *a: None
sys.modules['talents'] = talents
engine = types.ModuleType('engine')
engine.recommend = lambda *a: None; engine.rewards_for_zone = lambda z: []
engine.find_zone = lambda z: None; engine.zone_name = lambda z: ''
engine.infer_act = lambda lv: 'act1'
sys.modules['engine'] = engine
readers = types.ModuleType('readers')
readers.OCRReader = object; readers.LogReader = object
readers.find_log_file = lambda: None
sys.modules['readers'] = readers
state = types.ModuleType('state')
class FakeStore:
    def __init__(self): self._checked = {'r1'}; self.data = {}
    def checked(self): return set(self._checked)
    def set_checked(self, rid, val):
        (self._checked.add if val else self._checked.discard)(rid)
    def save(self): pass
state.StateStore = FakeStore
sys.modules['state'] = state

app_pkg = types.ModuleType('app'); app_pkg.__path__ = []
sys.modules['app'] = app_pkg
for _n in ['data', 'builds', 'talents', 'engine', 'readers', 'state']:
    sys.modules['app.' + _n] = sys.modules[_n]
    setattr(app_pkg, _n, sys.modules[_n])

from PySide6.QtWidgets import QApplication, QLabel, QScrollArea
app = QApplication(sys.argv)
app.setStyleSheet('QWidget{background:#11141a;color:#ddd;}')

orig_code = marshal.loads(open('app_ui.marshal', 'rb').read())

def render(code, out):
    g = {'__name__': 'app.ui'}
    exec(code, g)
    store = FakeStore()
    dlg = g['ChecklistDialog'](store)
    dlg.show()
    app.processEvents()
    labels = dlg.findChildren(QLabel)
    sizes = sorted({l.font().pixelSize() if l.font().pixelSize() > 0 else -1 for l in labels})
    # stylesheet font sizes
    import re
    qss_sizes = sorted({int(m) for l in labels for m in re.findall(r'font-size:(\d+)px', l.styleSheet())})
    scrolls = [x for x in dlg.findChildren(QScrollArea) if x.isVisible()]
    bar_w = scrolls[0].verticalScrollBar().width() if scrolls else -1
    step = scrolls[0].verticalScrollBar().singleStep() if scrolls else -1
    print(out, 'window', dlg.width(), 'x', dlg.height(),
          'label qss sizes', qss_sizes, 'scrollbar width', bar_w, 'singleStep', step)
    dlg.grab().save(out)
    dlg.close()
    return g

g0 = render(orig_code, 'shot-before.png')

from patch_v291 import patch_ui
g = render(patch_ui(orig_code), 'shot-after.png')

# functional: checkbox toggle + scroll works
store = FakeStore()
dlg = g['ChecklistDialog'](store)
dlg.show(); app.processEvents()
from PySide6.QtWidgets import QCheckBox
boxes = dlg.findChildren(QCheckBox)
boxes[1].setChecked(True); app.processEvents()
print('toggle r2 checked ->', 'r2' in store.checked())
scroll = [x for x in dlg.findChildren(QScrollArea) if x.isVisible()][0]
bar = scroll.verticalScrollBar()
print('scroll range', bar.minimum(), bar.maximum())
bar.setValue(bar.maximum()); app.processEvents()
print('scrolled to', bar.value())
dlg.resize(620, 560); app.processEvents()
dlg.grab().save('shot-after-small.png')
print('small window ok', dlg.width(), dlg.height())

# scroll-to-bottom with overflowing content
for i in range(20):
    data.REWARDS.append(_r(f'x{i}', 'ogham_manor', f'额外奖励{i}', '填充内容用于撑高列表，验证滚动到底。'))
    data.REWARDS_BY_ZONE.setdefault('ogham_manor', []).append(data.REWARDS[-1])
dlg2 = g['ChecklistDialog'](FakeStore())
dlg2.resize(700, 560); dlg2.show(); app.processEvents()
bar2 = [x for x in dlg2.findChildren(QScrollArea) if x.isVisible()][0].verticalScrollBar()
print('overflow scroll range', bar2.minimum(), bar2.maximum())
bar2.setValue(bar2.maximum()); app.processEvents()
print('scrolled to bottom', bar2.value(), '== max', bar2.value() == bar2.maximum())
dlg2.grab().save('shot-after-bottom.png')
for i,sc in enumerate(dlg2.findChildren(QScrollArea)):
    b=sc.verticalScrollBar(); print('scroll',i,'range',b.minimum(),b.maximum(),'visible',sc.isVisible(),'content h',sc.widget().height(),'viewport h',sc.viewport().height())


# ---- home before/after (original MainWindow._build_ui, 450x790) ----
def render_home(g, out):
    mw = g['MainWindow'].__new__(g['MainWindow'])
    from PySide6.QtWidgets import QMainWindow
    QMainWindow.__init__(mw)
    mw.store = FakeStore()
    mw._build_ui()
    mw.resize(450, 790)
    mw.badge_label.setText('自动只读识别中')
    mw.recommend_title.setText('正在自动读取角色等级')
    mw.recommend_detail.setText('游戏升级日志会自动同步。需要补充时：打开游戏人物界面，让等级和职业可见，再按Alt+鼠标左键。')
    mw.target_label.setText('目标：等待首次识别')
    mw.next_label.setText('下一步：—')
    mw.reward_count.setText('3项')
    for r in data.REWARDS[:3]:
        mw.reward_layout.addWidget(g['RewardWidget'](r, r['id'] in mw.store.checked(), mw.store.set_checked))
    mw.reward_layout.addStretch(1)
    mw.show(); app.processEvents(); mw.resize(451,790); app.processEvents(); mw.resize(450,790); app.processEvents()
    card_h = mw.recommend_title.parentWidget().height()
    print(out, 'minHint', mw.minimumSizeHint().width(), mw.minimumSizeHint().height(), 'scroll y', mw.scroll.y(), 'window', mw.width(), mw.height(), 'read-card h', card_h,
          'scroll h', mw.scroll.height(), 'scroll viewport', mw.scroll.viewport().height())
    print(' labels', [(l.text()[:12], l.y(), l.height()) for l in mw.findChildren(QLabel) if '补充识别：' in l.text()])
    print(' content', mw.reward_content.geometry(), 'viewport', mw.scroll.viewport().geometry(), 'bar max', mw.scroll.verticalScrollBar().maximum())
    mw.grab().save(out)
    mw.close()
    return card_h, mw.scroll.height()

render_home(g0, 'shot-home-before.png')
render_home(g, 'shot-home-after.png')

# ---- v2.9.1 snap/geometry tests ----
print('--- geometry/snap ---')
store2 = FakeStore(); store2.data = {'window_geometry':[10,10,500,700]}
mw = g['MainWindow'].__new__(g['MainWindow'])
from PySide6.QtWidgets import QMainWindow as _QMW
_QMW.__init__(mw); mw.store = store2; mw._build_ui(); mw.show(); app.processEvents()
print('restored geometry', mw.width(), mw.height(), mw.x(), mw.y())
mw.resize(540, 760); app.processEvents()
import time; time.sleep(0.8); app.processEvents()
print('saved after resize', store2.data.get('window_geometry'))
mw2 = g['MainWindow'].__new__(g['MainWindow']); _QMW.__init__(mw2); mw2.store = store2; mw2._build_ui(); mw2.show(); app.processEvents()
print('restart restored', mw2.width(), mw2.height())
# snap: no game window offscreen -> dock right edge
store2.data['snap_mode'] = True
mw2._apply_snap(); app.processEvents()
av = app.primaryScreen().availableGeometry()
print('snap pos', mw2.x(), mw2.y(), 'screen right edge', av.x()+av.width(), 'win right', mw2.x()+mw2.width())
# settings checkbox
try:
    sd = g['SettingsDialog'](store2, lambda: 'diag', mw2)
    print('settings snap checkbox', hasattr(sd, '_snap_check'), sd._snap_check.isChecked() if hasattr(sd,'_snap_check') else None)
    sd._snap_check.setChecked(False); sd.apply(); app.processEvents()
    print('snap_mode after apply off', store2.data.get('snap_mode'))
except Exception as e:
    print('settings test error', type(e).__name__, e)
# home proportions after compression
render_home(g, 'shot-home-after.png')
print('debug mw size', mw.width(), mw.height(), 'restoring', getattr(mw,'_geom_restoring',None), 'timer', getattr(mw,'_geom_timer',None))
mw.resize(520,720); app.processEvents(); print('after resize2', mw.width(), mw.height())
import time; time.sleep(0.9); app.processEvents(); print('saved2', store2.data.get('window_geometry'))
# filter integration: buttons exist + sample saves to disk (HOME redirected)
import tempfile
os.environ['HOME']=tempfile.mkdtemp()
mw3 = g['MainWindow'].__new__(g['MainWindow']); _QMW.__init__(mw3); mw3.store=FakeStore(); mw3._build_ui(); mw3.show(); app.processEvents()
print('filter buttons', hasattr(mw3,'_filter_btn'), hasattr(mw3,'_sample_btn'),
      mw3._filter_btn.text() if hasattr(mw3,'_filter_btn') else None)
mw3._sample_btn.click(); app.processEvents()
from pathlib import Path as _P
_out=_P.home()/'Documents'/'My Games'/'Path of Exile 2'/'177shop-sample.filter'
print('sample saved', _out.exists(), _out.stat().st_size if _out.exists() else None)
