"""Compare mod menu with a known-good build. CORE ROM V025_ROM."""
from pathlib import Path
import subprocess
import sys
import tempfile
from PIL import Image, ImageChops

def capture():
    from smoke import run, word
    def key(k):
        run(3,k)
        run(3)
    run(220)
    key(8)
    run(60,snap='0')
    for i,k in enumerate((128,16,32,32,32,32),1):
        key(k)
        run(3,snap=str(i))
    assert word(0x1e1e)==4

def compare():
    core,rom,reference=map(Path,sys.argv[1:4])
    with tempfile.TemporaryDirectory() as folder:
        for f,name in [(reference,'ref'),(rom,'test')]:
            out=Path(folder)/name
            out.mkdir()
            subprocess.run([sys.executable,str(Path(__file__).resolve()),str(core.resolve()),
                            str(f.resolve()),'--capture'],cwd=out,check=True)
        for i in range(7):
            with Image.open(Path(folder)/'ref'/f'{i}.png') as a, Image.open(Path(folder)/'test'/f'{i}.png') as b:
                assert a.size==b.size and a.size in ((256,224),(256,239))
                # Mesen-S includes seven extra lines above the active picture.
                y=198+(a.height-224)//2
                diff=ImageChops.difference(a,b)
                diff.paste((0,0,0),(204,y,249,y+7))
                assert not diff.getbbox(),(i,diff.getbbox())
    print('PASS both heroes and all five menu rows')

if __name__=='__main__':
    if sys.argv[-1]=='--capture':
        capture()
    else:
        compare()
