# v2.9 -> v2.9.1(v291补丁) -> i18n语言切换版, 其余条目原样
import hashlib, marshal, struct, sys, zipfile, zlib
from pathlib import Path

HERE = Path(__file__).parent
V291 = Path('/home/hatch/workspace/proactivity/companion-v291-20261218')
sys.path.insert(0, str(V291)); sys.path.insert(0, str(HERE))
from patch_v291 import PATCHERS as V291_PATCHERS
from patch_i18n import make_patcher
from repack_v291 import parse_carchive, build_carchive

SRC = Path('/home/hatch/workspace/poe2-companion-src/release/PoE2Companion_2.9_Windows_x64.zip')
OUT = HERE / 'PoE2Companion_2.9.1_i18n_Windows_x64.zip'
APP_MODULES = ['app.data', 'app.builds', 'app.talents', 'app.engine',
               'app.readers', 'app.state', 'app.ui', 'app.area_codes']


def patch_pyz(pyz):
    assert pyz[:4] == b'PYZ\0'
    header = bytearray(pyz[:12])
    tocoff, = struct.unpack('!I', pyz[8:12])
    toc = marshal.loads(pyz[tocoff:])
    out, new_toc, pos = bytearray(header), [], 12
    changed = []
    for name, (typ, epos, length) in toc:
        raw = pyz[epos:epos + length]
        if name in APP_MODULES:
            code = marshal.loads(zlib.decompress(raw))
            if name in V291_PATCHERS:
                code = V291_PATCHERS[name](code)
            code = make_patcher(name)(code)
            new_raw = zlib.compress(marshal.dumps(code))
            if new_raw != raw:
                changed.append(name)
            raw = new_raw
        new_toc.append((name, (typ, pos, len(raw))))
        out += raw
        pos += len(raw)
    out[8:12] = struct.pack('!I', pos)
    out += marshal.dumps(new_toc)
    return bytes(out), changed


def main():
    zin = zipfile.ZipFile(SRC)
    exe_name = [n for n in zin.namelist() if n.endswith('.exe')][0]
    prefix, entries, pyver, pylib = parse_carchive(zin.read(exe_name))
    changed = None
    for e in entries:
        if e[1] == 'z':
            raw = zlib.decompress(e[3]) if e[2] else e[3]
            new_pyz, changed = patch_pyz(raw)
            e[3] = zlib.compress(new_pyz) if e[2] else new_pyz
            e[4] = len(new_pyz)
    new_exe = build_carchive(prefix, entries, pyver, pylib)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = new_exe if item.filename == exe_name else zin.read(item.filename)
            zout.writestr(item, data)
        zout.write(HERE / 'README-i18n.md', 'README-i18n.md')
    print('changed modules:', changed)
    print('out:', OUT, OUT.stat().st_size)
    print('sha256:', hashlib.sha256(OUT.read_bytes()).hexdigest())
    print('entries:', len(zin.namelist()))


if __name__ == '__main__':
    main()
