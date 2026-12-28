import sys
sys.path.insert(0,'.')
"""Replay the local LakeSnes encounter captures with either pad mode.
Report updates, display intervals over the tile limit and full OAM intervals.
"""
from emu import *
import emu as e
boot(sys.argv[1])
def w(a):return int.from_bytes(e.ram[a:a+2].tobytes(),'little')
def wr(a,v):e.ram[a:a+2]=[v&255,v>>8&255]
totals=[0,0,0]
for stage,frames in [('06',[400,500,700,800]),('0a',[100,200,300,400,500]),('08',[1400,1500,1600,1700])]:
 for cpu in (0,1):
  stats=[]
  for f in frames:
   base=Path('load'+stage+'b'+str(f))
   restore(base.with_suffix('.state').read_bytes())
   keys=base.with_suffix('.keys').read_bytes()
   assert len(keys)==200
   wr(0x1f3e,1)
   wr(0x1e1e,cpu)
   a0=w(0xa0)
   over=full=0
   for a,b in zip(keys[::2],keys[1::2]):
    out=run(a,0 if cpu else b)
    over+=out[4]
    full+=int(w(0x72)>=128)
   assert w(0xa0e)==int(stage,16) and 0<w(0xa0)-a0<=100
   stats.append((w(0xa0)-a0,over,full))
  result=list(map(sum,zip(*stats)))
  print(stage,'CPU' if cpu else 'PAD',stats,result,flush=True)
  totals=[a+b for a,b in zip(totals,result)]
print('PASS benchmark',sys.argv[1],totals)
