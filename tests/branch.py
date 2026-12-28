from tr import *
boot(sys.argv[1])
r=e.ram
def word(a):return int(r[a])+int(r[a+1])*256
def put(a,v):r[a:a+2]=[v&255,v>>8]
for stage in (10,18,32):
 for key in (0,L):
    restore(Path(sys.argv[2]).read_bytes())
    put(0x1e1a,0)
    put(0x1e16,2 if not key else 0)
    put(0xa0e,stage)
    ptr=int.from_bytes(data(0x84c196+stage//2*3,3),'little')
    put(0xa8c,int.from_bytes(data(ptr+30,2),'little'))
    put(0xa12,int.from_bytes(data(0x84c27d+stage,2),'little'))
    put(0xa10,0x4000)
    for i in range(3000):
        run((START if i%39==8 else 0)|(key if word(0x1ccc)==0 and word(0x1cce)==512 and word(0x1cf6)==0 else 0))
        if word(0xa10)==0 and word(0xb3b)&1 and i>100 and word(0xa0e)<0x42:
            run(n=80)
            name=f'branch{stage:02x}-{key}'
            print(name,i,*[hex(word(a)) for a in (0xa0e,0xa8c,0x1e18,0x1e16,0x9a8,0x1f056,0x1e24,0x1f3a)],flush=True)
            Path(name+'.state').write_bytes(save())
            snap(name)
            break
    else:print('timeout',stage,key,hex(word(0xa0e)));snap('timeout')
