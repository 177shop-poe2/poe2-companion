# v2.9.8 Windows real test: launch+version/no-Beta, snap, talent, TC level
import os, subprocess, sys, time, glob, ctypes
from pathlib import Path
from PIL import ImageGrab
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SHOTS=Path('v298-shots'); SHOTS.mkdir(exist_ok=True)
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
        if ('开荒助手' in t or 'Companion' in t or '工具箱' in t) and 'Path of Exile 2' != t.strip():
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

docs=Path.home()/'Documents'/'My Games'/'Path of Exile 2'/'logs'
docs.mkdir(parents=True,exist_ok=True)
client=docs/'Client.txt'
client.write_text('2026/12/20 06:00:00 1 abc [INFO Client 999] : OldMonk (Monk) is now level 26\n',encoding='utf-8')
exe=glob.glob('pkg/**/*.exe',recursive=True)[0]; log('exe',exe)
env=dict(os.environ); env['POE2_CLIENT_TXT']=str(client)
p=subprocess.Popen([os.path.abspath(exe)],cwd=str(Path(exe).parent),env=env)
time.sleep(16); log('alive',p.poll() is None); shot('01-main.png')
w,r0,title=main_win(); log('main title',repr(title),'rect',r0)
assert w,'main window not found'
texts=all_texts(); joined='\n'.join(texts)
log('version texts',[t[:120] for t in texts if '2.9.' in t or 'Beta' in t][:20])
assert '2.9.8' in joined,'v2.9.8 not shown'
assert 'Beta' not in joined,'Beta label still shown'
assert '2.9.7' not in joined,'old version still shown'
log('PASS launch, v2.9.8 shown, no Beta')

# snap 1: no game free drag
move_win(w,200,30); time.sleep(3)
_,r1,_=main_win(); log('nogame after move',r1); shot('02-nogame-dragged.png')
assert abs(r1[0]-200)<=40 and abs(r1[1]-30)<=40 and r1[0]<400,f'no-game lock bug {r1}'
log('PASS no-game free drag')
# snap 2: fake game dock + follow
Path('fake_game.py').write_text("import tkinter as tk\nroot=tk.Tk(); root.title('Path of Exile 2'); root.geometry('640x420+0+0')\ntk.Label(root,text='FAKE GAME Path of Exile 2',font=('Arial',28)).pack(pady=40)\nroot.mainloop()\n",encoding='utf-8')
g=subprocess.Popen([sys.executable,'fake_game.py'])
time.sleep(4); _,r2,_=main_win(); log('docked rect',r2); shot('03-game-docked.png')
comp_w=r2[2]-r2[0]
assert min(abs(r2[0]-640),abs(r2[0]-(640-comp_w)))<=40,f'not docked {r2}'
assert abs(r2[1]-0)<=40,f'not top aligned {r2}'
log('PASS docked beside fake game')
from pywinauto import Desktop
gw=None
for win in Desktop(backend='uia').windows():
    if (win.window_text() or '').strip()=='Path of Exile 2': gw=win; break
assert gw,'fake game not found'
move_win(gw,50,40); time.sleep(3)
_,r3,_=main_win(); log('follow rect',r3); shot('04-game-moved-follow.png')
assert min(abs(r3[0]-690),abs(r3[0]-(690-comp_w)))<=40,f'no follow x {r3}'
assert abs(r3[1]-40)<=40,f'no follow y {r3}'
log('PASS follows game move')
g.terminate(); time.sleep(2)
w,_,_=main_win(); move_win(w,250,20); time.sleep(3)
_,r4,_=main_win(); log('after game close',r4)
assert abs(r4[0]-250)<=40 and r4[0]<450,f'locked after close {r4}'
log('PASS free after game closes')

# talent
clicked=find_click(['天赋图片','Passive tree','天賦圖片'],'talent-btn')
time.sleep(6); shot('05-talent.png')
t='\n'.join(all_texts())
log('talent texts',[x[:160] for x in t.splitlines() if any(k in x for k in ('Mobalytics','2026-12','原文','截图'))][:20])
assert clicked,'talent button not found'
assert 'Mobalytics' in t and '2026-12-1' in t,'talent source/date missing'
assert ('截图' in t or 'Screenshots' in t),'screenshot caption missing'
assert 'campaign_' not in t and '0.5.5' not in t,'old talent shown'
find_click(['放大'],'zoom-in'); time.sleep(2); shot('06-talent-zoom.png')
log('PASS talent screenshots shown')

# TC level recognition + spoof block
with open(client,'a',encoding='utf-8') as f:
    f.write('2026/12/20 06:01:00 2 abc [INFO Client 999] : MaoMerc（傭兵）現在等級為 41 級\n')
time.sleep(5); shot('07-tc-41.png')
t2=all_texts(); log('texts41',[x for x in t2 if '41' in x][:20])
assert any('41' in x for x in t2),'TC level 41 not shown'
with open(client,'a',encoding='utf-8') as f:
    f.write('2026/12/20 06:02:00 3 abc [INFO Client 999] : MaoMerc (傭兵) 現在等級 42\n')
    f.write('2026/12/20 06:02:30 4 abc [INFO Client 999] #路人: MaoMerc (傭兵) 現在等級為 99 級\n')
time.sleep(5); shot('08-tc-42-spoof99.png')
t3=all_texts(); log('texts42',[x for x in t3 if '42' in x or '99' in x][:20])
assert any('42' in x for x in t3),'TC level 42 not shown'
assert not any(x.strip()=='99' for x in t3),'chat spoof 99 accepted'
log('PASS TC level recognised, spoof blocked')
p.terminate()
print('V298 TEST PASS')
