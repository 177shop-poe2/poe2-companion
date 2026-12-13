# 把 patch_home 注入 v2.7 exe 的 PYZ 并重打包 zip -> v2.8
# 保持 CArchive 条目顺序与 pyi-contents-directory _internal 选项不变（v2.5/2.6 教训）
import hashlib, io, marshal, struct, sys, types, zipfile, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from patch_v29 import PATCHERS

SRC_ZIP = Path(__file__).parent / 'release/PoE2Companion_2.8_Windows_x64.zip'
OUT_ZIP = Path(__file__).parent / 'release/PoE2Companion_2.9_Windows_x64.zip'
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
        elen = 18 + len(name_b)
        elen = (elen + 15) // 16 * 16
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
    patched = []
    for name, (typ, epos, length) in toc:
        raw = pyz[epos:epos + length]
        if name in PATCHERS:
            code = marshal.loads(zlib.decompress(raw))
            code = PATCHERS[name](code)
            raw = zlib.compress(marshal.dumps(code))
            patched.append(name)
        new_toc.append((name, (typ, pos, len(raw))))
        out += raw
        pos += len(raw)
    out[8:12] = struct.pack('!I', pos)
    out += marshal.dumps(new_toc)
    print('patched modules:', patched)
    return bytes(out)


def main():
    zin = zipfile.ZipFile(SRC_ZIP)
    exe_name = [n for n in zin.namelist() if n.endswith('.exe')][0]
    exe = zin.read(exe_name)
    prefix, entries, pyver, pylib = parse_carchive(exe)
    print('entries:', [(e[0], e[1]) for e in entries])
    assert any(e[0] == 'pyi-contents-directory _internal' for e in entries), 'contents-directory option missing!'
    for e in entries:
        if e[1] == 'z':
            e[3] = patch_pyz(e[3])
            e[4] = len(e[3])
    new_exe = build_carchive(prefix, entries, pyver, pylib)
    # 自检：重新解析
    _, entries2, _, _ = parse_carchive(new_exe)
    assert [e[0] for e in entries2] == [e[0] for e in entries]
    with zipfile.ZipFile(OUT_ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
        for item in zin.infolist():
            data = new_exe if item.filename == exe_name else zin.read(item.filename)
            zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    h = hashlib.sha256(OUT_ZIP.read_bytes()).hexdigest()
    print('out:', OUT_ZIP, OUT_ZIP.stat().st_size)
    print('sha256:', h)
    (OUT_ZIP.parent / 'v29.sha256').write_text(h + '\n')


if __name__ == '__main__':
    main()
