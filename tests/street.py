from smoke import *
start(2,0,1)
def play(at,t):
    def xy(a):return (word(a+6)+word(a+10),word(a+10))
    x,y=xy(at)
    if 1415<x-256<1510 and word(0x4e)>1200 and y<290:return 160
    enemies=[a for a in range(0xc97,0x161b,116) if word(a)&1 and word(a+4)>=0x8040 and 0<word(a+65)<0x8000]
    if not enemies:return 64 if word(0x1c56)==0x45 else 128
    def distance(a):
        u,v=xy(a)
        return abs(u-x)+abs(v-y)*2
    target=min(enemies,key=distance)
    u,v=xy(target);dx=u-x;dy=v-y;ad=abs(dx)
    turn=bool(word(at)&0x4000)!=(dx<0)
    key=(64 if dx<0 else 128) if ad>45 or turn else 0
    if abs(dy)>6:key|=32 if dy>0 else 16
    if ad<53 and abs(dy)<16 and t%6<3:key|=2
    return key
for t in range(14000):
    if word(0xa0e)!=2:
        print(t,hex(word(0xa0e)),flush=True)
        if word(0xa0e)==4 or word(0x1e12)!=0xc0de:break
    if t in (6900,8500):
        print([(hex(a),hex(word(a)),hex(word(a+4)),word(a+6),word(a+10),word(a+65),hex(word(a+37))) for a in range(0xc97,0x161b,116) if word(a)&1])
        print([(hex(a),hex(word(a))) for a in (0x1c56,0x1c6a,0x1c6c,0xaa2,0xaa4,0xa56,0xa82,0x1a1e,0x1a24,0x1a2e,0x1a44,0xa84,0x4e,0x0b45,0x1e4a)])
    if t%500==0:
        print(t,*[word(i) for i in [0x4e,0xb41,0x1e46,0x990,0x1f03e,0xb7c,0x1e81,0x1e24,0x1e1c,0xa10,0xa0]],flush=True)
        run(snap=f'bot{t}')
    run(1,play(0xb3b,t),play(0x1e40,t+2))
assert word(0xa0e)==4, 'Street was not cleared'
run(550,snap='next')
status(999)
assert word(0xa0e)==4 and word(0x1e24)==1
core.retro_unload_game()
core.retro_deinit()

