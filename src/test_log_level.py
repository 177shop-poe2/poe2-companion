import marshal, os, sys, tempfile, threading, time, types
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# reuse render_test stubs by importing its head? simpler: minimal stubs + real PySide6
from PySide6.QtWidgets import QApplication
app = QApplication(sys.argv)
class Stub(types.ModuleType):
    def __getattr__(self,n): return lambda *a,**k: None
pkg=Stub('app'); pkg.__path__=[]; sys.modules['app']=pkg
for n in ['engine','data','builds','talents','state']:
    m=Stub('app.'+n); sys.modules['app.'+n]=m; setattr(pkg,n,m)
sys.modules['app.builds'].CLASS_NAMES={'monk':'僧侣'}
sys.modules['app.builds'].class_key=lambda x: x.strip().lower()
sys.modules['app.engine'].find_zone=lambda z: None
from patch_v291 import patch_readers
orig=marshal.loads(open('app_readers.marshal','rb').read())
g={'__name__':'app.readers','__package__':'app'}
exec(patch_readers(orig), g)
f=g['parse_character_level']
cases=[
 ('2026/12/18 09:00:00 1 abc [INFO Client 999] : MaoMonk (Monk) is now level 27',27),
 ('2026/12/18 09:00:00 1 abc [INFO Client 999] : 毛僧 (僧侣) 现在等级为 28 级',28),
 ('2026/12/18 09:00:00 1 abc [INFO Client 999] : 毛僧 (僧侶) 現在等級為 29 級',29),
 ('2026/12/18 09:00:00 1 abc [INFO Client 999] : 毛僧 (僧侶) 已升至 30 級',30),
 ('2026/12/18 09:00:00 [INFO Client 999] #路人: 毛僧 (僧侶) 現在等級為 99 級',None),
 ('Generating level 27 area "G1_2" with seed 5',None),
]
for line,want in cases:
    got=f(line); print(want,'->',got); assert (got or {}).get('level')==want, line
# simulated log tail: append level line in two chunks (partial line)
fd,path=tempfile.mkstemp(suffix='Client.txt'); os.close(fd)
with open(path,'w',encoding='utf-8') as fh: fh.write('2026/12/18 [INFO Client 1] : start\n')
reader=g['LogReader'](); reader.set_path(path)
seen=[]; reader.level_seen.connect(seen.append); reader.status.connect(lambda m: print('STATUS',m))
t=threading.Thread(target=reader.run,daemon=True); t.start(); time.sleep(1.2); app.processEvents()
with open(path,'a',encoding='utf-8') as fh: fh.write('2026/12/18 [INFO Client 1] : 毛僧 (僧侶) 現在等級為 3')
time.sleep(1.2); app.processEvents()
with open(path,'a',encoding='utf-8') as fh: fh.write('1 級\n')
time.sleep(1.5); app.processEvents()
print('seen after split append:',seen); assert seen and seen[-1]['level']==31
# truncation then new line
with open(path,'w',encoding='utf-8') as fh: fh.write('2026/12/18 [INFO Client 1] : 毛僧 (僧侶) 現在等級為 32 級\n')
time.sleep(1.5); app.processEvents()
print('seen after truncate:',seen)
reader.stop(); print('LOG LEVEL TEST PASS')
for spoof in ['2026/12/18 [INFO Client 9] #路人: MaoMonk (Monk) is now level 99',
              '2026/12/18 [INFO Client 9] @From 路人: MaoMonk (Monk) is now level 98',
              '2026/12/18 [INFO Client 9] %队友: 毛僧 (僧侶) 現在等級為 97 級']:
    assert f(spoof) is None, spoof
print('CHAT SPOOF BLOCKED PASS')
