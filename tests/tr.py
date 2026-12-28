import emu as e
from emu import *
import capstone as cs,collections
ds=[cs.Cs(cs.CS_ARCH_MOS65XX,(32 if True else 0) if i==3 else (0 if i&1 else cs.CS_MODE_MOS65XX_65816_LONG_X) | (0 if i&2 else cs.CS_MODE_MOS65XX_65816_LONG_M)) for i in range(4)]
def off(a):return ((a>>1)&0x3f8000)+(a&32767)
def data(a,n=4):return e.rom[off(a):off(a)+n] if a>>16 not in (126,127) else bytes(e.ram[a&131071:(a&131071)+n])
def ins(a,f):
 b=data(a);f=2 if f==3 and b[0] not in (0xa2,0xa0,0xc0,0xe0) else f;i=next(ds[f].disasm(b,a,1),None)
 return (i.mnemonic+' '+i.op_str,i.size) if i else ('?',1)
def dis(a,end=50,f=0):
 if end<0x8000:end=a+end
 if end<=65535:end+=a&0xff0000
 while a<end:
  t,n=ins(a,f);b=data(a,n);print(f'{a:06x} {b.hex():8} {t}')
  if b[0] in (194,226):
   mask=(b[1]>>4)&3;f=f|mask if b[0]==226 else f&~mask
  a+=n
def line(j):
 a,t,x,y,z,s,d,b,f=e.steps[j];return f'{j:5} {a:06x} {ins(a,f)[0]:17} {x:04x} {y:04x} {z:04x} s{s:04x} d{d:04x} b{b:02x} {f}'
def show(start=0,end=None,cond=lambda j,a:True):
 for j in range(start,end or len(e.steps)):
  if cond(j,e.steps[j][0]): print(line(j))
def hits(a):return [j for j,r in enumerate(e.steps) if r[0]==a]
def find(a,b=0):
 for pc,adr,v,j in e.bus:
  if a<=adr&0x1ffff<=(b or a) and adr<0x1000000:print(line(j-1),f' => {adr:06x} {v:02x}')
def dma():
 for pc,a,v,i in e.bus:
  if a>>24:print(f'{pc:06x} {a&0xffffff:06x} -> {v>>16:02x} {i&65535:04x} len {v&65535:04x} line {i>>16}')
def mem(a,b=128,r=None,stride=16):
 if r is None:r=e.ram
 if b<=a or b<256:b+=a
 for i in range(a,b,stride):print(f'{i:05x}',bytes(r[i:i+stride]).hex(' ',2))
def load(f=2439,rom='base.sfc'):
 boot(rom);restore(save()[:20]+Path(f'f{f}.state').read_bytes()[20:])
def diff(p=R,q=0,n=5):
 s=save();run(n=n);r=e.ram.copy();restore(s);run(p,q,n=n)
 print(' '.join(f'{i:x}:{r[i]:02x}>{e.ram[i]:02x}' for i in np.flatnonzero(r!=e.ram)[:140]))
def calls(start=0,end=None,lim=0):
 seen=collections.Counter()
 for j in range(start,end or len(e.steps)-1):
  a,_,_,_,_,sp,*_=e.steps[j]
  if sp>=lim and data(a)[0] in (32,34,252):
   seen[a]+=1
   if seen[a]<=2: print(line(j),f'=>{e.steps[j+1][0]:06x}')

