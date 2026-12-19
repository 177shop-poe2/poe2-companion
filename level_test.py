import os, subprocess, sys, time, glob
from pathlib import Path
from PIL import ImageGrab
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SHOTS=Path('level-shots'); SHOTS.mkdir(exist_ok=True)
LOG=[]
import atexit; atexit.register(lambda:(SHOTS/'log.txt').write_text('\n'.join(LOG),encoding='utf-8'))
def log(*a):
    s=' '.join(str(x) for x in a); print(s,flush=True); LOG.append(s)
def shot(n):
    time.sleep(1); ImageGrab.grab(all_screens=True).save(SHOTS/n); log('shot',n)
def win_texts():
    from pywinauto import Desktop
    texts=[]
    for w in Desktop(backend='uia').windows():
        t=w.window_text() or ''
        if 'Beta' in t:
            texts.append(t)
            try:
                for d in w.descendants():
                    try:
                        tx=d.window_text()
                        if tx: texts.append(tx)
                    except Exception: pass
            except Exception: pass
    return texts
# fake Client.txt in Documents + env
docs=Path.home()/'Documents'/'My Games'/'Path of Exile 2'/'logs'
docs.mkdir(parents=True,exist_ok=True)
client=docs/'Client.txt'
client.write_text('2026/12/20 06:00:00 1 abc [INFO Client 999] : OldMonk (Monk) is now level 26\n',encoding='utf-8')
log('client',client)
exe=glob.glob('pkg/**/*.exe',recursive=True)[0]; log('exe',exe)
env=dict(os.environ); env['POE2_CLIENT_TXT']=str(client)
p=subprocess.Popen([os.path.abspath(exe)],cwd=str(Path(exe).parent),env=env)
time.sleep(16); log('alive',p.poll() is None); shot('01-initial-oldchar.png')
log('texts1',[t for t in win_texts() if any(k in t for k in ('26','41','42','OldMonk','等級','等级','Level'))][:20])
# append TC level line, fullwidth parens variant, different character (rebind)
with open(client,'a',encoding='utf-8') as f:
    f.write('2026/12/20 06:01:00 2 abc [INFO Client 999] : MaoMerc（傭兵）現在等級為 41 級\n')
time.sleep(5); shot('02-after-tc-41.png')
t2=win_texts(); log('texts2',[t for t in t2 if '41' in t][:20])
assert any('41' in t for t in t2),'level 41 not shown after TC line'
log('PASS TC 41 recognised + rebind')
with open(client,'a',encoding='utf-8') as f:
    f.write('2026/12/20 06:02:00 3 abc [INFO Client 999] : MaoMerc (傭兵) 現在等級 42\n')
    f.write('2026/12/20 06:02:30 4 abc [INFO Client 999] #路人: MaoMerc (傭兵) 現在等級為 99 級\n')
time.sleep(5); shot('03-after-tc-42-spoof99.png')
t3=win_texts(); log('texts3',[t for t in t3 if '42' in t or '99' in t][:20])
assert any('42' in t for t in t3),'level 42 not shown'
assert not any(t.strip()=='99' for t in t3),'chat spoof 99 accepted'
log('PASS TC 42 recognised, chat spoof blocked')
p.terminate()
print('LEVEL TEST PASS')
