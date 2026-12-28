import ctypes as c,sys,struct
from pathlib import Path
from PIL import Image
import numpy as np
lib=c.CDLL(str(Path('probe.dll').resolve()))
lib.ptr.restype=c.c_void_p
B,Y,SEL,START,U,D,L,R,A,X,LB,RB=[1<<i for i in range(12)]
def boot(path='base.sfc'):
 global rom,ram,vram,pal,oam
 rom=Path(path).read_bytes()
 assert lib.init(rom,len(rom))
 ram,vram,pal,oam=[np.ctypeslib.as_array((c.c_ubyte*n).from_address(lib.ptr(i))) for i,n in enumerate([131072,65536,512,544])]
def run(p=0,q=0,log=False,n=1):
 global steps,bus
 out=(c.c_uint*6)()
 for _ in range(n):lib.frame(p,q,int(log),out)
 if log:
  steps=list(struct.iter_unpack('<II5HBB',c.string_at(lib.ptr(4),out[0]*20)))
  bus=list(struct.iter_unpack('<4I',c.string_at(lib.ptr(5),out[1]*16)))
 return list(out)
def snap(name=None):
 b=c.create_string_buffer(512*480*4);lib.pixels(b)
 im=Image.frombytes('RGB',(512,480),b.raw,'raw','XBGR').resize((256,240),0).crop((0,8,256,232))
 if name:im.save(str(name)+'.png')
 return im
def save():
 b=c.create_string_buffer(lib.save(None));lib.save(b);return b.raw
def restore(b):assert lib.restore(b,len(b))&255
def test():
 boot(sys.argv[1] if len(sys.argv)>1 else 'base.sfc')
 sheet=Image.new('RGB',(1024,896))
 for i in range(800):
  run(START if i%30==10 and i<480 else R if i>500 else 0)
  if i%50==49:
   k=i//50; sheet.paste(snap(),(k%4*256,k//4*224))
   Path(f'f{i}.state').write_bytes(save())
 sheet.save('sheet.png')
if __name__=='__main__':test()

