# Windows GUI screenshot test: main -> talent dialog -> click full-BD link -> browser anchor
import os, subprocess, sys, time, glob
from pathlib import Path
from PIL import ImageGrab
import sys as _s; _s.stdout.reconfigure(encoding='utf-8',errors='replace')
SHOTS = Path('beta-shots'); SHOTS.mkdir(exist_ok=True)
LOG = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); LOG.append(s)
def shot(name):
    time.sleep(1)
    img = ImageGrab.grab(all_screens=True)
    img.save(SHOTS / name); log('shot', name, img.size)
def dump(tag):
    try:
        from pywinauto import Desktop
        for w in Desktop(backend='uia').windows():
            try: log(tag, 'window', repr(w.window_text()), w.rectangle())
            except Exception as e: log(tag, 'window-err', e)
    except Exception as e:
        log(tag, 'dump-err', e)
def find_click(keywords, tag):
    from pywinauto import Desktop
    for w in Desktop(backend='uia').windows():
        try: ctrls = w.descendants()
        except Exception: continue
        for c in ctrls:
            try:
                t = c.window_text() or ''
                if any(k in t for k in keywords) and c.is_visible():
                    log(tag, 'found', repr(t[:120]), c.element_info.control_type, c.rectangle())
                    c.click_input(); return t
            except Exception:
                continue
    log(tag, 'NOT-FOUND', keywords); return None
def dump_texts(tag):
    from pywinauto import Desktop
    seen = []
    for w in Desktop(backend='uia').windows():
        try: ctrls = w.descendants()
        except Exception: continue
        for c in ctrls:
            try:
                t = (c.window_text() or '').strip()
                if t and len(t) < 200 and t not in seen:
                    seen.append(t)
            except Exception: pass
    log(tag, 'texts', ' | '.join(seen[:120]))

exe = glob.glob('pkg/**/*.exe', recursive=True)[0]
log('exe', exe)
p = subprocess.Popen([os.path.abspath(exe)], cwd=str(Path(exe).parent))
time.sleep(12)
log('proc alive', p.poll() is None)
dump('main'); dump_texts('main'); shot('01-main.png')
clicked = find_click(['天赋图片', 'Passive tree', '天賦圖片'], 'talent-btn')
time.sleep(12)
dump('talent'); dump_texts('talent'); shot('02-talent-web-sync.png')
find_click(['放大','Zoom in','+'],'zoom-in')
time.sleep(2); shot('02b-talent-zoom.png'); dump_texts('talent-zoom')
# dump talent dialog controls
from pywinauto import Desktop as _D
for _w in _D(backend='uia').windows():
    if '天赋' in (_w.window_text() or ''):
        for _c in _w.descendants():
            try: log('ctrl', _c.element_info.control_type, repr((_c.window_text() or '')[:80]), _c.rectangle())
            except Exception: pass
clicked2 = find_click(['打开完整BD', 'Open the full build'], 'bd-link')
time.sleep(8)
find_click(['关闭'], 'close-talent')
time.sleep(2)
# minimize main app, bring Edge front, walk welcome Continue steps
from pywinauto import Desktop as _D2
for _w in _D2(backend='uia').windows():
    if 'Beta' in (_w.window_text() or ''):
        try: _w.minimize(); log('main minimized')
        except Exception as e: log('min err', e)
for _w in _D2(backend='uia').windows():
    if 'Edge' in (_w.window_text() or ''):
        try:
            _w.set_focus(); _w.maximize(); log('edge focus', _w.window_text())
        except Exception as e: log('edge focus err', e)
time.sleep(2); shot('03a-edge-welcome.png'); dump_texts('edge')
for _i in range(6):
    if find_click(['Continue', 'Confirm and start browsing', 'Start browsing', 'Get started'], 'edge-continue'):
        time.sleep(3); shot(f'03a-edge-step{_i}.png')
    else:
        break
time.sleep(5)
dump('browser'); dump_texts('browser'); shot('03-browser-anchor.png')
if not clicked2:
    log('fallback open anchor directly')
    os.startfile('https://177shop.com/poe2-class-mercenary.html#gemling-ground-ignite-bd')
    time.sleep(10); dump('browser-fallback'); shot('03b-browser-fallback.png')
log('clicked talent', clicked, 'clicked bd', clicked2, 'proc alive', p.poll() is None)
(SHOTS / 'log.txt').write_text('\n'.join(LOG), encoding='utf-8')
