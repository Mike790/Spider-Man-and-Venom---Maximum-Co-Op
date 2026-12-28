from tr import *
boot(sys.argv[1]);restore(Path(sys.argv[2]).read_bytes())
r=e.ram
def w(a):return int(r[a])+int(r[a+1])*256
def set16(a,v):r[a:a+2]=[v&255,v>>8]
for tag in sys.argv[3:]:
 if tag.startswith('mode'):
  set16(0x1e1a,int(tag[4:]));continue
 if tag.startswith('s'):
  restore(Path(tag[1:]+'.state').read_bytes());continue
 stage=w(0xa0e)
 if tag!='next':
  stage=int(tag,16);set16(0xa0e,stage)
  ptr=int.from_bytes(data(0x84c196+stage//2*3,3),'little')
  set16(0xa8c,int.from_bytes(data(ptr+30,2),'little'));set16(0xa12,int.from_bytes(data(0x84c27d+stage,2),'little'))
 set16(0xa10,0x4000)
 last=w(0xa0);print(f'Exit {stage:02X} -> {w(0xa8c):02X}',flush=True)
 for i in range(2500):
  run(START if i%39==8 else 0)
  if i%200==150:snap(f's{stage:02x}-{i}')
  if w(0xa10)==0 and w(0xa0)!=last and w(0xb3b)&1 and i>50 and w(0xa0e)<0x42:
   run(n=65);name=f'load{w(0xa0e):02x}'
   Path(name+'.state').write_bytes(save());snap(name)
   print(i,name,hex(w(0x9a8)),hex(w(0xa8c)),hex(w(0x1e24)),hex(w(0x1e1a)),flush=True);break
  last=w(0xa0)
 else:
  print('timeout',hex(w(0xa0e)),hex(w(0xa10)));break
