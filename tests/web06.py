from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1
start(2,1,0)
def wr(a,v):c.c_uint16.from_address(ram+a).value=v
wr(0xa8c,14);wr(0xa10,0x4000)
for i in range(2500):
    run(1,8 if i%39==8 else 0)
    if w(0xa0e)==14 and w(0xa10)==0 and w(0x1e24) and w(p)&1:break
run(70);s=save()
for n in range(0,18,2):
 restore(s)
 wr(0xb0e,n);wr(0xb18+n,2)
 run(4);orig=c.string_at(ram+0x490,32)
 overlap=art=web=live=bad=0
 for t in range(625):
    run(1,2048 if t<6 else 0,256 if t%100<45 else 0)
    live+=0xc97<=w(0x9c6)<0x161b
    bad+=orig!=c.string_at(ram+0x490,32)
    targets=[w(i+4) for i in range(0xc97,0x161b,116) if w(i)&1 and w(i+31)==0x1ec0 and w(i+26)]
    art+=w(0xc97+26)!=0
    web+=bool(targets)
    overlap+=any(j not in (0x806,0x808,0x80a,0x80c,0x812,0x814) for j in targets)
    assert all(w(j)==0x8000 for j in (0x1be0,0x1be2,0x1be4,0x1be6))
 print(n,live,web,art,overlap,bad,flush=True)
 assert live and web and not overlap and not bad
