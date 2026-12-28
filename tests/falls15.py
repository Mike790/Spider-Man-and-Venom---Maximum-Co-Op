"""Inject zero and one HP falls after both bosses land."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1


ids = (*range(2,0x24,2),0x26,0x2c,0x2a,*range(0x30,0x42,2))

def wr(a,v):c.c_uint16.from_address(ram+a).value=v
def key(k):
 run(3,k);run(3)
run(1510);run(4,8);run(60)
menu=save()
def start(stage,hero=1,duo=1,cpu=0):
 restore(menu)
 if not duo:key(16)
 if hero:key(128)
 if cpu:key(2)
 for _ in range(ids.index(stage)):key(2048)
 key(8)
 for i in range(1200):
  run(1,8 if i<330 and i%39==8 else 0)
  if w(0xa0)>=12 and w(p)&1:break
def fmt(*a):return ' '.join('%04x'%w(i) for i in a)
def info():
 return fmt(0xa0e,0xa0,0xa82,0x1e24,0x1f3a,0x9a8,0x4e,0x54)+' | '+' | '.join(fmt(*[b+i for i in (0,4,6,8,10,12,0x18,0x25,0x41)]) for b in (p,q))
start(28,int(sys.argv[3]));run(80)
slots=range(0xc97,0x161b,116)
def actors():return [a for a in slots if w(a)&1]
def info(a):return f'{a:x}:'+','.join(f'{w(a+k):x}' for k in [4,6,8,10,0x25,0x27,0x41,0x43])
for t in range(600):
    run()
    bosses={w(a+4):a for a in actors() if 0x8034<=w(a+4)<0x807a}
    if 0x804e in bosses and 0x805c in bosses and all(w(a+8)==0x190 for a in bosses.values()):break
else:raise AssertionError('Both bosses must reach the rooftop')
print('Both landed',t,*(info(a) for a in bosses.values()))
s=save()
for kind,a in bosses.items():
 for hp in (0,1):
    restore(s)
    wr(a+65,hp)
    wr(a+8,0x280)
    for t in range(350):
        run()
        if not w(a)&1 or w(a+4)!=kind:break
    print('Released',hex(kind),hp,t,hex(w(0x1c68)))
    assert t<349 and w(0x1c68)==1
print('PASS roof falls')
