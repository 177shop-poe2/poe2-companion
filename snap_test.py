# Windows GUI snap test: no-game free drag -> fake game window dock -> game moves follow -> game closes free
import os, subprocess, sys, time, glob, ctypes
from pathlib import Path
from PIL import ImageGrab
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
SHOTS = Path('snap-shots'); SHOTS.mkdir(exist_ok=True)
import atexit; atexit.register(lambda: (SHOTS/'log.txt').write_text('\n'.join(LOG),encoding='utf-8'))
LOG = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); LOG.append(s)
def shot(name):
    time.sleep(1); img = ImageGrab.grab(all_screens=True); img.save(SHOTS / name); log('shot', name, img.size)

def move_win(w,x,y):
    ctypes.windll.user32.SetWindowPos(w.handle,0,x,y,0,0,0x0001|0x0004)  # NOSIZE|NOZORDER
def main_rect():
    from pywinauto import Desktop
    for w in Desktop(backend='uia').windows():
        t = w.window_text() or ''
        if 'Beta' in t and ('开荒助手' in t or 'Companion' in t or '工具箱' in t):
            r = w.rectangle(); return w, (r.left, r.top, r.right, r.bottom)
    return None, None

exe = glob.glob('pkg/**/*.exe', recursive=True)[0]
log('exe', exe)
# ensure snap on: default on; clear saved geometry influence by fresh profile on runner
p = subprocess.Popen([os.path.abspath(exe)], cwd=str(Path(exe).parent))
time.sleep(14)
log('proc alive', p.poll() is None)
w, r0 = main_rect(); log('main initial rect', r0)
assert w, 'main window not found'
shot('01-nogame-initial.png')
# 1) no game: move companion to (200,150), wait >2 timer ticks, must stay (not lock top-right)
move_win(w,200,30)
time.sleep(3)
_, r1 = main_rect(); log('after manual move nogame', r1)
shot('02-nogame-dragged.png')
assert abs(r1[0]-200) <= 40 and abs(r1[1]-30) <= 40 and r1[0] < 400, f'no-game lock bug: {r1}'
log('PASS no-game free drag, not locked top-right')

# 2) fake game 640x420 at (0,0) (runner screen 1024x768)
fake_code = (
    "import tkinter as tk\n"
    "root=tk.Tk(); root.title('Path of Exile 2'); root.geometry('640x420+0+0')\n"
    "tk.Label(root,text='FAKE GAME WINDOW Path of Exile 2',font=('Arial',28)).pack(pady=40)\n"
    "root.mainloop()\n"
)
Path('fake_game.py').write_text(fake_code, encoding='utf-8')
g = subprocess.Popen([sys.executable, 'fake_game.py'])
time.sleep(4)
_, r2 = main_rect(); log('after fake game appears companion', r2)
shot('03-game-docked.png')
# docked beside game: left edge approx game right edge (1280) or overlay inside right edge if screen narrow
screen_w = ctypes.windll.user32.GetSystemMetrics(0)
log('screen_w', screen_w)
comp_w = r2[2]-r2[0]
expected_right_dock = 640
expected_overlay = 640-comp_w
assert min(abs(r2[0]-expected_right_dock), abs(r2[0]-expected_overlay)) <= 40, f'not docked beside game: {r2}'
assert abs(r2[1]-0) <= 40, f'not aligned game top: {r2}'
log('PASS docked beside fake game')

# 3) move fake game to (100,60): companion must follow
from pywinauto import Desktop
gw = None
for win in Desktop(backend='uia').windows():
    if (win.window_text() or '').startswith('Path of Exile 2'):
        gw = win; break
assert gw, 'fake game window not found'
move_win(gw,50,40)
time.sleep(3)
_, r3 = main_rect(); log('after game moved companion', r3)
shot('04-game-moved-follow.png')
assert min(abs(r3[0]-(50+640)), abs(r3[0]-(50+640-comp_w))) <= 40, f'did not follow game move x: {r3}'
assert abs(r3[1]-40) <= 40, f'did not follow game move y: {r3}'
log('PASS follows game move')

# 4) close game: companion free again
g.terminate()
time.sleep(2)
w, _ = main_rect(); move_win(w,250,20); time.sleep(3)
_, r4 = main_rect(); log('after game closed manual move', r4)
shot('05-game-closed-free.png')
assert abs(r4[0]-250) <= 40 and abs(r4[1]-20) <= 40 and r4[0] < 450, f'locked after game close: {r4}'
log('PASS free after game closes')
log('ALL SNAP TESTS PASS', 'proc alive', p.poll() is None)
(SHOTS / 'log.txt').write_text('\n'.join(LOG), encoding='utf-8')
