import pathlib, re, sys

files = list(pathlib.Path(".").rglob("CmdEntryPoint.java"))
total = 0
for f in files:
    s = f.read_text()
    s = re.sub(r"\b(\w+)\.setFlags\(", r"\1.addFlags(", s)
    s, n = re.subn(r"^([ \t]*)(\w+)\.setPackage\(.*\);[ \t]*$",
                   lambda m: f"{m[0]}\n{m[1]}{m[2]}.addFlags(0x10000000); // FLAG_RECEIVER_FOREGROUND",
                   s, flags=re.M)
    f.write_text(s)
    total += n
    print(f, n)
if not total:
    sys.exit("Gagal: setPackage tidak ditemukan")
