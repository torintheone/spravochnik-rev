import struct, zipfile, sys, os

B = sys.argv[1]  # build dir


def pad4(b):
    return b + b"\0" * ((4 - len(b) % 4) % 4)


def strpool(strings):
    data = b""
    offs = []
    for s in strings:
        e = s.encode("utf-8")
        offs.append(len(data))
        data += bytes([len(s), len(e)]) + e + b"\0"
    data = pad4(data)
    hdr = 28
    start = hdr + 4 * len(strings)
    size = start + len(data)
    return struct.pack("<HHIIIIII", 1, hdr, size, len(strings), 0, 0x100, start, 0) + b"".join(struct.pack("<I", o) for o in offs) + data


def arsc():
    gpool = strpool(["res/drawable/icon.png"])
    types = strpool(["drawable"])
    keys = strpool(["icon"])
    spec = struct.pack("<HHIBBHI", 0x0202, 16, 20, 1, 0, 0, 1) + struct.pack("<I", 0)
    cfg = struct.pack("<I", 64) + b"\0" * 60
    entries = struct.pack("<HHI", 8, 0, 0) + struct.pack("<HBBI", 8, 0, 0x03, 0)
    thdr = 20 + 64
    tstart = thdr + 4
    ttype = struct.pack("<HHIBBHII", 0x0201, thdr, tstart + len(entries), 1, 0, 0, 1, tstart) + cfg + struct.pack("<I", 0) + entries
    name = os.environ.get("PKG","ru.angio.rev").encode("utf-16-le")
    name = name + b"\0" * (256 - len(name))
    phdr = 288
    typeoff = phdr
    keyoff = phdr + len(types)
    body = types + keys + spec + ttype
    pkg = struct.pack("<HHII", 0x0200, phdr, phdr + len(body), 0x7F) + name + struct.pack("<IIIII", typeoff, 1, keyoff, 1, 0) + body
    assert len(struct.pack("<HHII", 0x0200, phdr, 0, 0x7F) + name + struct.pack("<IIIII", 0, 0, 0, 0, 0)) == 288
    total = 12 + len(gpool) + len(pkg)
    return struct.pack("<HHII", 0x0002, 12, total, 1) + gpool + pkg


out = sys.argv[2]
items = [("resources.arsc", arsc(), zipfile.ZIP_STORED),
         ("res/drawable/icon.png", open(os.path.join(B, "icon.png"), "rb").read(), zipfile.ZIP_STORED),
         ("AndroidManifest.xml", open(os.path.join(B, "AndroidManifest.bin"), "rb").read(), zipfile.ZIP_DEFLATED),
         ("classes.dex", open(os.path.join(B, "classes.dex"), "rb").read(), zipfile.ZIP_DEFLATED),
         *[("assets/" + n, open(os.path.join(B, "assets", n), "rb").read(), zipfile.ZIP_STORED if n.endswith(".woff2") else zipfile.ZIP_DEFLATED) for n in sorted(os.listdir(os.path.join(B, "assets")))]]
with open(out, "wb") as fh:
    z = zipfile.ZipFile(fh, "w")
    for name, data, ct in items:
        zi = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
        zi.compress_type = ct
        if ct == zipfile.ZIP_STORED:
            pos = fh.tell() + 30 + len(name.encode())
            zi.extra = b"\0" * ((4 - pos % 4) % 4)
        z.writestr(zi, data)
    z.close()
print("ok", out)
