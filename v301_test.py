# v2.9.10 Windows test: class lock (ascendancy), Auto removed, BD jump removed, route i18n
import os, subprocess, sys, time, glob, ctypes, json, shutil
from pathlib import Path
from PIL import ImageGrab
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SHOTS=Path('v301-shots'); SHOTS.mkdir(exist_ok=True)
LOG=[]
import atexit; atexit.register(lambda:(SHOTS/'log.txt').write_text('\n'.join(LOG),encoding='utf-8'))
def log(*a):
    s=' '.join(str(x) for x in a); print(s,flush=True); LOG.append(s)
def shot(n):
    time.sleep(1); ImageGrab.grab(all_screens=True).save(SHOTS/n); log('shot',n)
def all_texts():
    from pywinauto import Desktop
    out=[]
    for w in Desktop(backend='uia').windows():
        try:
            t=w.window_text() or ''
            if t: out.append(t)
            for c in w.descendants():
                try:
                    tx=(c.window_text() or '').strip()
                    if tx: out.append(tx)
                except Exception: pass
        except Exception: pass
    return out
def main_win():
    from pywinauto import Desktop
    for w in Desktop(backend='uia').windows():
        t=w.window_text() or ''
        if ('開荒助手' in t or '开荒助手' in t or 'Companion' in t) and '流亡黯道2' != t.strip():
            r=w.rectangle(); return w,(r.left,r.top,r.right,r.bottom),t
    return None,None,''
def find_click(keywords,tag):
    from pywinauto import Desktop
    for w in Desktop(backend='uia').windows():
        try: ctrls=w.descendants()
        except Exception: continue
        for c in ctrls:
            try:
                t=c.window_text() or ''
                if any(k in t for k in keywords) and c.is_visible():
                    log(tag,'found',repr(t[:140])); c.click_input(); return t
            except Exception: continue
    log(tag,'NOT-FOUND',keywords); return None

def click_exact(names,tag):
    from pywinauto import Desktop
    for w in Desktop(backend='uia').windows():
        try: ctrls=w.descendants()
        except Exception: continue
        for c in ctrls:
            try:
                t=(c.window_text() or '').strip()
                if t in names and c.is_visible():
                    log(tag,'exact',repr(t)); c.click_input(); return t
            except Exception: continue
    log(tag,'EXACT-NOT-FOUND',names); return None

exe=os.path.abspath(glob.glob('pkg/**/*.exe',recursive=True)[0]); log('exe',exe)
docs=Path.home()/'Documents'/'My Games'/'Path of Exile 2'/'logs'
docs.mkdir(parents=True,exist_ok=True)
client=docs/'Client.txt'

def launch(lang, home_name, client_text):
    home=Path(home_name)
    if home.exists(): shutil.rmtree(home)
    home.mkdir(parents=True)
    (home/'state.json').write_text(json.dumps({'log_path':r'C:\nonexistent-old\Client.txt','snap_mode':True,'auto_ocr':True}),encoding='utf-8')
    client.write_text(client_text,encoding='utf-8')
    env=dict(os.environ); env['POE2_CLIENT_TXT']=str(client); env['POE2_COMPANION_HOME']=str(home.resolve()); env['POE2COMPANION_LANG']=lang
    p=subprocess.Popen([exe],cwd=str(Path(exe).parent),env=env)
    time.sleep(10)
    click_exact(['是','Yes','確定','确定'],'bind-confirm-'+lang); time.sleep(4); log('alive',lang,p.poll() is None)
    assert p.poll() is None, 'app exited '+lang
    return p

# ---- TW run: ascendancy log line locks mercenary/Tactician route ----
p=launch('tw','test-home-tw',
 '2026/12/21 01:00:00 1 abc [INFO Client 999] : MaoMerc（戰術大師）現在等級為 42 級\n'
 '2026/12/21 01:00:10 1 abc [INFO Client 999] : 您已進入獅眼守望。\n')
shot('01-main-tw.png')
texts=all_texts(); joined='\n'.join(texts)
log('version',[t[:80] for t in texts if '3.0.' in t][:5])
assert '3.0.1' in joined,'v3.0.1 not shown'
assert '42' in joined,'log level 42 not shown'
for bad in ('補充識別','补充识别','Backup detection','自動掃描','自动扫描'):
    assert bad not in joined,'Auto entry still present: '+bad
assert 'Auto' not in texts,'Auto button still on main: '+repr(texts[:20])
assert '等待識別職業' not in joined and '等待识别职业' not in joined,'main recommendation not following class: '+joined[:800]
log('PASS tw launch, log level follow, no Auto entry on main')

# settings: no auto-scan switch / interval
assert find_click(['設定','设置','Settings'],'settings-btn'); time.sleep(3); shot('02-settings-tw.png')
st='\n'.join(all_texts())
for bad in ('自動掃描','自动扫描','掃描間隔','扫描间隔','Auto-scan','吸附'):
    assert bad not in st,'settings residue: '+bad
log('PASS settings Auto/snap entries removed')
find_click(['取消','Cancel','關閉','关闭','Close'],'settings-close'); time.sleep(2)

# talent dialog tw: locked mercenary, localized route/buttons, no BD jump
assert find_click(['天賦圖片','天赋图片'],'talent-btn'); time.sleep(4); shot('03-talent-tw.png')
tt=all_texts(); tj='\n'.join(tt)
log('talent tw texts',[x[:120] for x in tt if any(k in x for k in ('傭兵','戰術','天賦','裝備','技能','已自動','開啟完整','打开完整'))][:20])
assert '已自動對應角色職業' in tj,'lock status not shown tw'
assert '傭兵' in tj,'mercenary class not shown'
assert '電能碎片戰術大師弩' in tj,'localized Tactician route not auto-selected: '+tj[:800]
for bad in ('開啟完整BD','打开完整BD','Open full build','天赋树','技能宝石','电能碎片战术大师','Crossbow Merc is Nuts'):
    assert bad not in tj,'talent residue/mixing: '+bad
for good in ('天賦樹','裝備','技能寶石'):
    assert good in tt,'crop button missing tw: '+good+' texts='+repr(tt[:40])
log('PASS talent tw lock + i18n + no BD jump')
find_click(['關閉','关闭','Close'],'talent-close'); time.sleep(2)

# rebind to monk ascendancy via log, talent follows
with open(client,'a',encoding='utf-8') as f:
    f.write('2026/12/21 01:04:00 2 abc [INFO Client 999] #路人: MaoMerc (傭兵) 現在等級為 99 級\n')
    f.write('2026/12/21 01:04:10 2 abc [INFO Client 999] : Teammate（女巫）現在等級為 88 級\n')
time.sleep(5)
click_exact(['否','No'],'teammate-decline'); time.sleep(3); shot('04a-teammate-ignored.png')
tj0='\n'.join(all_texts()); assert '等級 88' not in tj0 and '等級 99' not in tj0 and '等级 88' not in tj0,'teammate/spoof hijacked: '+tj0[:500]
log('PASS chat spoof + teammate ignored')
with open(client,'a',encoding='utf-8') as f:
    f.write('2026/12/21 01:05:00 2 abc [INFO Client 999] : MaoMonk（夏烏拉信徒）現在等級為 43 級\n')
time.sleep(5); click_exact(['是','Yes'],'switch-confirm'); time.sleep(3); shot('04-rebind-monk.png')
assert find_click(['天賦圖片','天赋图片'],'talent-btn2'); time.sleep(4); shot('05-talent-monk-tw.png')
tt=all_texts(); tj='\n'.join(tt)
log('talent monk texts',[x[:120] for x in tt if any(k in x for k in ('僧侶','夏烏拉','已自動'))][:15])
assert '僧侶' in tj and '混沌陷阱夏烏拉僧侶開荒' in tj,'monk ascendancy route not auto-matched: '+tj[:800]
log('PASS ascendancy rebind monk route')
find_click(['關閉','关闭','Close'],'talent-close2'); time.sleep(2)
p.terminate(); time.sleep(2)

# ---- Unbound: no level line -> honest not-locked ----
p=launch('tw','test-home-unbound','2026/12/21 01:00:10 1 abc [INFO Client 999] : 您已進入獅眼守望。\n')
assert find_click(['天賦圖片','天赋图片'],'talent-unbound'); time.sleep(4); shot('06-talent-unbound-tw.png')
tj='\n'.join(all_texts())
assert '尚未鎖定角色職業' in tj,'unbound status missing: '+tj[:500]
log('PASS unbound honest status')
find_click(['關閉','关闭','Close'],'talent-close3'); time.sleep(2)
p.terminate(); time.sleep(2)

# ---- ZH + EN talent screenshots / button language ----
for lang,shotname,btn,goods,bads in [
 ('zh','07-talent-zh.png','天赋图片',['天赋树','装备','技能宝石','已自动对应角色职业','电能碎片战术大师弩'],['天賦樹','開啟完整BD','Crossbow Merc is Nuts']),
 ('en','08-talent-en.png','Passive',None,['天赋树','天賦樹','打开完整BD','開啟完整BD','电能碎片']),
]:
    _line='2026/12/22 01:00:00 1 abc [INFO Client 999] : 毛佣兵（战术大师）现在等级为 42 级\n2026/12/22 01:00:10 1 abc [INFO Client 999] : 您已进入狮眼守望。\n' if lang=='zh' else '2026/12/21 01:00:00 1 abc [INFO Client 999] : MaoMerc (Tactician) is now level 42\n'
    p=launch(lang,'test-home-'+lang,_line)
    shot('main-'+lang+'.png')
    clicked=find_click([btn,'天赋图片','天賦圖片','Talent','Passive Tree'],'talent-'+lang)
    time.sleep(4); shot(shotname)
    tt=all_texts(); tj='\n'.join(tt)
    log(lang,'talent texts',[x[:110] for x in tt][:25])
    assert clicked,'talent button not found '+lang
    if goods:
        for good in goods: assert good in tj or good in tt,'missing '+lang+' '+good
    for bad in bads: assert bad not in tj,'mixing '+lang+' '+bad
    if lang=='en':
        assert 'Passive tree' in tt and 'Gear' in tt and 'Skill gems' in tt,'en crop buttons missing: '+repr(tt[:40])
        assert 'Crossbow Tactician' in tj,'en route missing'
    log('PASS talent i18n',lang)
    find_click(['關閉','关闭','Close'],'talent-close-'+lang); time.sleep(2)
    p.terminate(); time.sleep(2)

print('V301 TEST PASS')
