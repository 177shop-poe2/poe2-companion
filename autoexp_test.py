# v2.9.9 autoexp Windows test: snap removed, Auto log/OCR/level chain
import os, subprocess, sys, time, glob, ctypes, json
from pathlib import Path
from PIL import ImageGrab
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SHOTS=Path('autoexp-shots'); SHOTS.mkdir(exist_ok=True)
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
        if ('開荒助手' in t or '开荒助手' in t) and '流亡黯道2' != t.strip():
            r=w.rectangle(); return w,(r.left,r.top,r.right,r.bottom),t
    return None,None,''
def move_win(w,x,y):
    ctypes.windll.user32.SetWindowPos(w.handle,0,x,y,0,0,0x0001|0x0004)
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

# isolated state: stale log_path + snap on (old user state)
home=Path('test-home'); home.mkdir(exist_ok=True)
(home/'state.json').write_text(json.dumps({'log_path':r'C:\nonexistent-old\Client.txt','snap_mode':True,'snap_side':'right'}),encoding='utf-8')
docs=Path.home()/'Documents'/'My Games'/'Path of Exile 2'/'logs'
docs.mkdir(parents=True,exist_ok=True)
client=docs/'Client.txt'
client.write_text('2026/12/21 01:00:00 1 abc [INFO Client 999] : OldMonk (Monk) is now level 26\n'
                  '2026/12/21 01:00:10 1 abc [INFO Client 999] : 您已進入克里克島。\n',encoding='utf-8')
exe=glob.glob('pkg/**/*.exe',recursive=True)[0]; log('exe',exe)
env=dict(os.environ); env['POE2_CLIENT_TXT']=str(client); env['POE2_COMPANION_HOME']=str(home.resolve())
p=subprocess.Popen([os.path.abspath(exe)],cwd=str(Path(exe).parent),env=env)
time.sleep(16); log('alive',p.poll() is None); shot('01-main.png')
w,r0,title=main_win(); log('main',repr(title),r0); assert w
w2,_,_=main_win(); texts=[w2.window_text()]+[(c.window_text() or '') for c in w2.descendants()]; joined='\n'.join(texts)
log('version',[t[:100] for t in texts if '2.9.' in t][:10])
assert '2.9.9' in joined,'v2.9.9 not shown'
assert ('等級 26' in joined or '等级 26' in joined or '26' in [x.strip() for x in texts]),'stale log_path blocked Auto: initial level 26 not shown: '+joined[:500]
log('PASS launch v2.9.9 + stale log_path auto-recovery level 26')

# snap removed: fake game appears/moves, companion must NOT dock/follow
move_win(w,200,30); time.sleep(2)
Path('fake_game.py').write_text(
 "import tkinter as tk\nroot=tk.Tk(); root.title('流亡黯道2'); root.geometry('900x600+700+100')\n"
 "tk.Label(root,text='等級 41',font=('Microsoft JhengHei',36)).pack(anchor='nw')\n"
 "tk.Label(root,text='傭兵',font=('Microsoft JhengHei',36)).pack(anchor='nw')\nroot.mainloop()\n",encoding='utf-8')
g=subprocess.Popen([sys.executable,'fake_game.py'])
time.sleep(5); _,r1,_=main_win(); log('with game rect',r1); shot('02-game-no-dock.png')
assert abs(r1[0]-200)<=40 and abs(r1[1]-30)<=40,f'snap still docking {r1}'
log('PASS no dock when game appears')
from pywinauto import Desktop
gw=None
for win in Desktop(backend='uia').windows():
    if (win.window_text() or '').strip()=='流亡黯道2': gw=win; break
assert gw,'fake TC game not found'
move_win(gw,600,200); time.sleep(4)
_,r2,_=main_win(); log('game moved rect',r2)
assert abs(r2[0]-200)<=40 and abs(r2[1]-30)<=40,f'snap still following {r2}'
log('PASS no follow when game moves')

# settings: no snap entry
assert find_click(['設定','设置','Settings'],'settings-btn'),'settings button not found'; time.sleep(3); shot('03-settings.png')
st='\n'.join(all_texts())
assert '吸附' not in st and 'Auto-dock' not in st,'snap entry still in settings'
log('PASS settings snap entry removed')
find_click(['取消','Cancel','关闭','Close'],'settings-close'); time.sleep(2)

# OCR Auto: click supplemental scan, TC title + 等級 text
move_win(gw,720,60); mw0,_,_=main_win(); move_win(mw0,20,20); time.sleep(3)
clicked=find_click(['補充識別  Alt','补充识别  Alt'],'scan-btn')
time.sleep(20); shot('04-ocr.png')
ot=all_texts(); oj='\n'.join(ot)
log('ocr texts',[t[:140] for t in ot if any(k in t for k in ('OCR','识别','識別','41','mss','未找到'))][:20])
assert 'mss' not in oj,'mss missing error still present'
assert clicked,'scan button not found'
mw,_,_=main_win(); mt='\n'.join([mw.window_text()]+[(c.window_text() or '') for c in mw.descendants()]); log('main after ocr',mt[:600]); assert ('等級 41' in mt or '等级 41' in mt),'OCR TC level 41 not read'
log('PASS OCR TC level 41')

# talent auto-jump to current class (monk from log)
assert find_click(['天賦圖片','天赋图片'],'talent-btn'),'talent button not found'
time.sleep(4); shot('04b-talent.png')
tt=all_texts(); tj='\n'.join(tt)
log('talent texts',[x[:100] for x in tt if any(k in x for k in ('僧','monk','Monk','天賦','天赋'))][:15])
assert ('僧侶' in tj or '僧侣' in tj or 'monk' in tj.lower()),'talent did not auto-jump to monk'
find_click(['關閉','关闭','Close'],'talent-close'); time.sleep(2)
log('PASS talent auto-jump monk')
# level chain: TC level + zone + spoof + rebind
with open(client,'a',encoding='utf-8') as f:
    f.write('2026/12/21 01:01:00 2 abc [INFO Client 999] : MaoMerc（傭兵）現在等級為 42 級\n')
    f.write('2026/12/21 01:01:10 2 abc [INFO Client 999] : 您已進入獅眼守望。\n')
time.sleep(5); shot('05-tc-42.png')
mw,_,_=main_win(); t2=[mw.window_text()]+[(c.window_text() or '') for c in mw.descendants()]; log('texts42',[x for x in t2 if '42' in x][:10])
assert any('42' in x for x in t2),'TC level 42 not shown'
with open(client,'a',encoding='utf-8') as f:
    f.write('2026/12/21 01:02:00 3 abc [INFO Client 999] #路人: MaoMerc (傭兵) 現在等級為 99 級\n')
    f.write('2026/12/21 01:02:10 3 abc [INFO Client 999] : NewWitch (女巫) 現在等級 7 級\n')
time.sleep(5); shot('06-rebind.png')
mw,_,_=main_win(); t3=[mw.window_text()]+[(c.window_text() or '') for c in mw.descendants()]; j3='\n'.join(t3); log('texts rebind',[x for x in t3 if '99' in x or '7' in x][:10])
assert '99' not in j3,'chat spoof 99 accepted'
assert ('等級 7' in j3 or '等级 7' in j3),'rebind level 7 not shown: '+j3[:500]
log('PASS TC level/zone, spoof blocked, rebind attempted')
g.terminate(); p.terminate()
print('AUTOEXP TEST PASS')
