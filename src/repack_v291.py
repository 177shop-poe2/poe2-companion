# v2.9 -> v2.9.1: 仅注入 app.ui 必拿区放大补丁, 其余条目原样
import hashlib, marshal, struct, sys, zipfile, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from patch_v291 import PATCHERS

SRC = Path('/home/hatch/workspace/poe2-companion-src/release/PoE2Companion_2.9_Windows_x64.zip')
OUT = Path(__file__).parent / 'PoE2Companion_2.9.1_Windows_x64.zip'
MAGIC = b'MEI\014\013\012\013\016'


def parse_carchive(data):
    pos = data.rfind(MAGIC)
    assert pos > 0
    pkglen, tocpos, toclen, pyver = struct.unpack('!IIII', data[pos + 8:pos + 24])
    pylib = data[pos + 24:pos + 88]
    start = len(data) - pkglen
    toc = data[start + tocpos:start + tocpos + toclen]
    entries, off = [], 0
    while off < len(toc):
        elen, = struct.unpack('!I', toc[off:off + 4])
        epos, clen, ulen = struct.unpack('!III', toc[off + 4:off + 16])
        cflag, typ = toc[off + 16], chr(toc[off + 17])
        name = toc[off + 18:off + elen].split(b'\0')[0].decode()
        raw = data[start + epos:start + epos + clen]
        entries.append([name, typ, cflag, raw, ulen])
        off += elen
    return data[:start], entries, pyver, pylib


def build_carchive(prefix, entries, pyver, pylib):
    body, toc, pos = b'', b'', 0
    for name, typ, cflag, raw, ulen in entries:
        name_b = name.encode() + b'\0'
        elen = (18 + len(name_b) + 15) // 16 * 16
        toc += struct.pack('!III', elen, pos, len(raw)) + struct.pack('!I', ulen)
        toc += bytes([cflag, ord(typ)]) + name_b.ljust(elen - 18, b'\0')
        body += raw
        pos += len(raw)
    pkglen = len(body) + len(toc) + 88
    cookie = MAGIC + struct.pack('!IIII', pkglen, len(body), len(toc), pyver) + pylib
    return prefix + body + toc + cookie


def patch_pyz(pyz):
    assert pyz[:4] == b'PYZ\0'
    header = pyz[:12]
    tocoff, = struct.unpack('!I', pyz[8:12])
    toc = marshal.loads(pyz[tocoff:])
    out, new_toc, pos = bytearray(header), [], 12
    patched, changed = [], []
    for name, (typ, epos, length) in toc:
        raw = pyz[epos:epos + length]
        if name in PATCHERS:
            code = marshal.loads(zlib.decompress(raw))
            new_raw = zlib.compress(marshal.dumps(PATCHERS[name](code)))
            if new_raw != raw:
                changed.append(name)
            raw = new_raw
            patched.append(name)
        new_toc.append((name, (typ, pos, len(raw))))
        out += raw
        pos += len(raw)
    out[8:12] = struct.pack('!I', pos)
    out += marshal.dumps(new_toc)
    return bytes(out), patched, changed


def main():
    zin = zipfile.ZipFile(SRC)
    exe_name = [n for n in zin.namelist() if n.endswith('.exe')][0]
    prefix, entries, pyver, pylib = parse_carchive(zin.read(exe_name))
    patched = changed = None
    for e in entries:
        if e[1] == 'z':
            raw = zlib.decompress(e[3]) if e[2] else e[3]
            new_pyz, patched, changed = patch_pyz(raw)
            e[3] = zlib.compress(new_pyz) if e[2] else new_pyz
            e[4] = len(new_pyz)
    new_exe = build_carchive(prefix, entries, pyver, pylib)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = new_exe if item.filename == exe_name else zin.read(item.filename)
            zout.writestr(item, data)
    print('patched modules:', patched, 'changed:', changed)
    print('out:', OUT, OUT.stat().st_size)
    print('sha256:', hashlib.sha256(OUT.read_bytes()).hexdigest())
    # verify: entry list identical, only exe differs
    z2 = zipfile.ZipFile(OUT)
    assert zin.namelist() == z2.namelist(), 'entry list changed!'
    diff = [i1.filename for i1, i2 in zip(zin.infolist(), z2.infolist()) if i1.CRC != i2.CRC]
    print('zip entries:', len(zin.namelist()), 'differing entries:', diff)


if __name__ == '__main__':
    main()
