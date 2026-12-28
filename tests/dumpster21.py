"""Check the restored 5 x 5 dumpster against native pose data in a local LakeSnes snapshot."""
import sys
sys.path.insert(0,'.')
from emu import *
import emu as e
boot(sys.argv[1])
def read(buf,a,n=2):
 return int.from_bytes(bytes(buf[a:a+n]),'little')
def pc(a):return ((a>>1)&0x3f8000)+(a&32767)
pose=pc(read(e.rom,pc(0x808180)+0x536*3//2,3))
for cpu in (0,1):
 restore(Path("load08b1400.state").read_bytes())
 e.ram[0x1f3e:0x1f40]=[1,0]
 e.ram[0x1e1e:0x1e20]=[cpu,0]
 keys=Path("load08b1400.keys").read_bytes()
 for i in range(23):
  run(keys[2*i],0 if cpu else keys[2*i+1])
 actor=next(a for a in range(0xc97,0x161b,116) if read(e.ram,a+26)==0x536)
 base=read(e.ram,actor+0x3f)
 entries=set()
 for s in range(128):
  h=(int(e.oam[512+s//4])>>(2*(s%4)))&3
  if h==2:entries.add((int(e.oam[s*4]),int(e.oam[s*4+1]),read(e.oam,s*4+2)&511))
 for j in range(25):
  flag,x,y,t=struct.unpack_from('<HhhH',e.rom,pose+11+j*8)
  assert flag==255
  assert (184+x,129+y,base+t) in entries,(cpu,j,x,y,t,base)
 if '--shots' in sys.argv:snap('dumpster21-'+str(cpu))
 print("PASS full dumpster",cpu,25)
