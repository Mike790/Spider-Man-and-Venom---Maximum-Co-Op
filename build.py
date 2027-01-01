"""Rebuild a normalized ROM and BPS in an isolated temporary directory."""
import argparse, hashlib, shutil, subprocess, tempfile, urllib.request, zipfile, zlib
from pathlib import Path
from src.menu import compile_menu
from src.optimize import optimize
from src.repack import repack

ROOT = Path(__file__).resolve().parent
NAME = "Spider-Man and Venom - Maximum Co-Op v0.26.1"
BASE = "964d21996e385e032b5d18baf716692ba1db780245cd71956c212045c1b8eb9a"
TOOLS = {
    "asar": ("https://github.com/RPGHacker/asar/releases/download/v1.91/asar191.zip",
             "5d40f9cfa574360d8a3f382583556ba8757435274b35207977bf1cf20397b1e7"),
    "flips": ("https://github.com/Sir-Walrus/Flips/releases/download/v198/flips-windows.zip",
              "802bfb315dca08a2f765dd6864472ecbb2b482681045c573d5e4b657b8e5295d")}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def source(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                if info.file_size in (2097152,2097664):
                    b=z.read(info)[-2097152:]
                    if sha(b)==BASE:return b
    else:
        b=path.read_bytes()
        if len(b)==2097664:b=b[512:]
        if sha(b)==BASE:return b
    raise SystemExit("Wrong input. Expected the US dump with SHA256 "+BASE)

def tool(name, supplied, fetch):
    if supplied:return str(supplied.resolve())
    target=ROOT/"tools"/(name+".exe")
    if fetch:
        url,digest=TOOLS[name]
        with urllib.request.urlopen(url,timeout=90) as stream:
            raw=stream.read()
        if sha(raw)!=digest:raise SystemExit("Unexpected tool archive for "+name)
        import io
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            entry,=[p for p in z.namelist() if Path(p).name.lower()==target.name]
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(z.read(entry))
    if target.is_file():return str(target)
    if shutil.which(name):return shutil.which(name)
    raise SystemExit("Provide --"+name+" or --fetch-tools on Windows")

def build():
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    p.add_argument("--out",type=Path,default=ROOT/"build")
    p.add_argument("--asar",type=Path)
    p.add_argument("--flips",type=Path)
    p.add_argument("--fetch-tools",action="store_true")
    args=p.parse_args()
    base=source(args.input)
    asar=tool("asar",args.asar,args.fetch_tools)
    flips=tool("flips",args.flips,args.fetch_tools)
    dest=args.out.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        for path in (ROOT/"src").glob("*.asm"):shutil.copy(path,d)
        packed=repack(base)
        compile_menu(packed,d)
        optimize(packed,d)
        (d/"base.sfc").write_bytes(base)
        (d/"game.sfc").write_bytes(packed+bytes(2097152))
        def run(*argv):subprocess.run(argv,cwd=d,check=True)
        run(asar,"--no-title-check","--symbols=wla","main.asm","game.sfc")
        game=(d/"game.sfc").read_bytes()
        check=int.from_bytes(game[0x7fde:0x7fe0],"little")
        if (len(game)!=4194304 or sum(game)&65535!=check or
            int.from_bytes(game[0x7fdc:0x7fde],"little")^check!=65535):
            raise SystemExit("Invalid ROM size or checksum")
        run(flips,"--create","--bps","base.sfc","game.sfc","game.bps")
        run(flips,"--apply","game.bps","base.sfc","reapplied.sfc")
        if game!=(d/"reapplied.sfc").read_bytes():raise SystemExit("BPS verification failed")
        for ext in (".sfc",".bps",".sym"):
            out=dest/(NAME+ext)
            if out.resolve()==args.input.resolve() or (out.exists() and out.samefile(args.input)):
                raise SystemExit("Refusing to overwrite input")
            buf=(d/("game"+ext)).read_bytes()
            out.write_bytes(buf)
            print(f"{out.name}   SHA256 {sha(buf)}   CRC32 {zlib.crc32(buf):08x}")
        print(f"Verified BPS round trip, SNES checksum {check:04X}")

if __name__=="__main__":build()
