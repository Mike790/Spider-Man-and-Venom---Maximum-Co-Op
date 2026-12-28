from emu import *
import emu as e
boot(sys.argv[1])
state=Path(sys.argv[2]).read_bytes()
r=e.ram
def word(a):return int(r[a])+int(r[a+1])*256
def check(label):
    print(label,*[hex(word(a)) for a in (0xa0e,0x1e24,0x1e1c,0x990,0x1f03e,0xb7c,0x1e81,0xb60,0x1e65,0xa10,0x9a8)],flush=True)
for key in (B,Y,A,X):
    restore(state)
    run(key,key,n=8)
    check('button '+str(key))
    snap('pair'+str(key))
restore(state)
run(R,L,n=25)
print('crossing',word(0xb41),word(0x1e46),word(0xb7c),word(0x1e81))
for n in (1,2,3):
    restore(state)
    if n&1:r[0x990]=1;r[0xb7c]=4
    if n&2:r[0x1f03e]=1;r[0x1e81]=4
    run(R,R,n=72)
    for t in range(1100):
        run()
        if not word(0x1e24):break
    check(f'low life {n} after {t}')
    x=word(0xb41)
    run(R if n==2 else 0,R if n==1 else 0,n=16)
    print('survivor dx',word(0xb41)-x)
    run(n=320)
    check('later')
    snap('life'+str(n))
    if n==3:
        for t in range(850):run(START if t%30==5 else 0)
        check('continue')
        snap('continued')
