import os, subprocess, sys, time, glob
from pathlib import Path
from PIL import ImageGrab
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
SHOTS=Path('complete-shots'); SHOTS.mkdir(exist_ok=True)
LOG=[]
import atexit; atexit.register(lambda:(SHOTS/'log.txt').write_text('\n'.join(LOG),encoding='utf-8'))
def log(*a):
    s=' '.join(str(x) for x in a); print(s,flush=True); LOG.append(s)
def shot(n):
    time.sleep(1); ImageGrab.grab(all_screens=True).save(SHOTS/n); log('shot',n)
def texts():
    from pywinauto import Desktop
    out=[]
    for w in Desktop(backend='uia').windows():
        try:
            for c in w.descendants():
                try:
                    t=(c.window_text() or '').strip()
                    if t: out.append(t)
                except Exception: pass
        except Exception: pass
    return out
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
exe=glob.glob('pkg/**/*.exe',recursive=True)[0]; log('exe',exe)
p=subprocess.Popen([os.path.abspath(exe)],cwd=str(Path(exe).parent))
time.sleep(14); log('alive',p.poll() is None); shot('01-main.png')
clicked=find_click(['天赋图片','Passive tree','天賦圖片'],'talent-btn')
time.sleep(6); shot('02-talent-rebuild.png')
t=texts(); joined='\n'.join(t)
log('talent-texts',[x[:160] for x in t if any(k in x for k in ('Mobalytics','2026-12','原文','Stampede','kingkongor','P4wnyhof','DEADRABB1T'))][:30])
assert clicked,'talent button not found'
assert 'Mobalytics' in joined,'source platform not shown in talent window'
assert '2026-12-1' in joined,'source date not shown'
assert ('原文' in joined),'original link notice not shown'
assert ('截图' in joined or 'Screenshots' in joined),'screenshot caption not shown'
assert 'campaign_' not in joined and '0.5.5' not in joined,'old generic/old version still shown'
log('PASS talent window shows new route source+date, no old generic')
# switch route/class if combobox present: click second route-ish control is fragile; screenshot zoom instead
find_click(['放大'],'zoom-in'); time.sleep(2); shot('03-talent-zoom.png')
p.terminate(); print('TALENT COMPLETE TEST PASS')
