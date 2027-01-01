"""LakeSnes renderer checks. Run with a local probe.dll and the built SFC."""
from pathlib import Path
from struct import unpack_from
import sys
import tempfile
import emu as e
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.repack import pc, LAYOUTS, MIXED

rom=bytearray(Path(sys.argv[1]).read_bytes())
def put(addr,raw):
    off=pc(addr)
    rom[off:off+len(raw)]=raw

# Call the installed FastDraw hook in an isolated copy, polling $80
# for a command between calls. Keep DBR at zero and use mirrored RAM.
put(0x80fffc,bytes.fromhex('00 80'))
put(0x808000,bytes.fromhex('5c 00 80 82'))
put(0x828000,bytes.fromhex('78 18 fb c2 30 a2 00 1e 9a 64 80 a5 80 f0 fc a2 3b 0b 20 28 c1 64 80 80 f2'))
with tempfile.TemporaryDirectory() as temp:
    path=Path(temp)/'draw.sfc'
    path.write_bytes(rom)
    e.boot(path)
    e.run()

def w(a):
    return int(e.ram[a])+256*int(e.ram[a+1])

def wr(a,x):
    e.ram[a:a+2]=[x&255,x>>8&255]

def check(action,x,flip,start):
    a=pc(int.from_bytes(rom[0x180+action//2*3:0x183+action//2*3],'little'))
    x0,x1,y0,_=unpack_from('<hhhh',rom,a)
    expected=[]
    for i in range(40):
        big,dx,dy,tile=unpack_from('<HhhH',rom,a+11+8*i)
        if big&32768:
            break
        size=16 if big else 8
        sx=x+(x1-size-1-dx if flip else x0+dx)
        if -size<sx<256:
            expected.append((sx,152+y0+dy,(tile+0x60)^(0x7000 if flip else 0x3000),size))
    expected=expected[:128-start]
    e.ram[0xfc:0x31c]=0
    for addr,value in [(0x62,x),(0x68,152),(0x6a,0x7000 if flip else 0x3000),
                       (0x70,start*4),(0x72,start),(0xb55,action),(0xb7a,0x60),(0x80,1)]:
        wr(addr,value)
    e.run()
    assert not w(0x80) and w(0x70)==4*w(0x72) and w(0x72)<=128
    actual=[]
    for i in range(start,w(0x72)):
        bits=w(0x2fc+i//4)>>(2*(i%4))
        xy=w(0xfc+i*4)
        actual.append(((xy&255)-256*(bits&1),xy>>8,w(0xfe+i*4),16 if bits&2 else 8))
    assert actual==expected,(hex(action),x,flip,start,len(actual),len(expected),actual[:2],expected[:2])

cases=0
for action in [*LAYOUTS,*MIXED,0x220,0x22e,0x234,0x246,0x158]:
    for x in (-15,-3,0,33,120,249,265):
        for flip in (0,1):
            for start in ([36,95,96,107,116,123,127,128] if action==0x158 else [36,37]):
                check(action,x,flip,start)
                cases+=1
print('PASS rendered OAM',cases)
