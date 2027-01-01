"""Generate a bounded unrolled OAM writer from each eligible ROM pose."""
from struct import unpack_from

def optimize(rom,dest):
    from src.hud import generate_hud
    generate_hud(rom,dest)
    def pc(a):return (a>>16&127)*32768+(a&32767)
    plans={}
    table=[]
    for f in range(0x350):
        at=pc(0x808180)+f*3
        a=int.from_bytes(rom[at:at+3],'little')
        for orient in range(4):
            flip,vertical=orient&1,orient&2
            label='0'
            if 0x868000<=a<=0x88ffff and a&0x8000:
                ptr=pc(a)
                x0,x1,y0,y1=unpack_from('<4h',rom,ptr)
                pieces=[]
                # Venom's extended attack includes a trail of small
                # pieces beyond the ordinary 29-piece plan limit.
                extended = 2*f==0x158 and not vertical
                for i in range(34 if extended else 30):
                    flag,dx,dy,tile=unpack_from('<HhhH',rom,ptr+11+i*8)
                    if flag&0x8000:
                        if pieces and not (vertical and len(pieces)>16):
                            # Include the clipped versions used by Shriek and the dumpster.
                            edge = 0x21e<=2*f<=0x246 or 0x350<=2*f<=0x43a or 0x52a<=2*f<=0x53e
                            kind=1 if vertical or (not edge and (a>=0x888000 or len(pieces)>16)) else 2 if 0x3fa<=2*f<=0x43a else 0
                            key=(3 if extended else kind,tuple(pieces))
                            label=plans.setdefault(key,'Pose'+str(len(plans)))
                        break
                    if flag not in (0,255):break
                    # The dumpster has 25 visible pieces followed by a
                    # zero padding record. Keep every column at native X.
                    if 2*f==0x536 and i==25:continue
                    pieces.append((x1-(17 if flag else 9)-dx if flip else x0+dx,y1-(17 if flag else 9)-dy if vertical else y0+dy,tile,flag))
            table.append(label)
    out=['org $C38000','DrawPlans:']
    for label in table:out+=[' dl '+label,' db $00']
    sizes=list(dict.fromkeys(tuple(bool(t[3]) for t in plan) for _,plan in plans))
    # All-large clipped poses can set size bits in one transaction.
    sizes=[(True,)*n for n in range(30)]+[s for s in sizes if not all(s)]
    out+=['Masks:']
    for flags in sizes:
        for start in range(4):
            mask=sum(2<<(2*(i+start)) for i,large in enumerate(flags) if large)
            out+=[' db '+','.join(str(b) for b in mask.to_bytes(8,'little'))]
    # Index by the low OAM byte offset (four bytes per OBJ).
    out+=['HighIndex:']
    for i in range(128):
        out+=[' dw %d,%d'%(i//4,0)]
    out+=['HighBits:']
    for i in range(128):
        out+=[' dw %d,%d'%(1<<(2*(i%4)),2<<(2*(i%4)))]
    # Equal IDs encode equal three-byte graphics pointers. Pose zero
    # is the special empty resident and gets its own ID.
    out+=['SheetID:', ' dw 0']
    ids={}
    for f in range(1,0x34a):
        at=pc(0x808180)+f*3
        addr=int.from_bytes(rom[at:at+3],'little')
        sheet=rom[pc(addr)+8:pc(addr)+11] if addr else None
        out+=[' dw '+str(ids.setdefault(sheet,len(ids)+1))]
    out+=['assert pc() <= $C3D000']
    bank=0xc4
    used=0
    for (fallback,pieces),name in plans.items():
        vertical_clip=fallback==2
        bounded=fallback==3
        if bounded:
            # Masks are eight bytes even if the small tail extends
            # beyond the 29th slot. It must have no more large bits.
            assert not any(t[3] for t in pieces[29:])
        fallback=fallback==1
        strip=not vertical_clip and not fallback and len(pieces)<=25 and all(t[3] for t in pieces)
        size=98+len(pieces)*(20 if fallback else 84 if strip else 115)
        if used==0 or used+size>=32768:
            if used:out+=['assert pc() <= $%02XFFFF'%bank];bank+=1
            if bank==0xef:bank=0xf2
            out+=['org $%02X8000'%bank]
            used=0
        used+=size
        assert bank<=0xff
        xs,ys,_,flags=zip(*pieces)
        idx=sizes.index(tuple(map(bool,flags)))
        def imm(v):return '#$%04X'%(v&65535)
        assert max(xs)-min(xs)<256 and max(ys)-min(ys)<256
        # Negative Y is legal down to -32. The packed add wraps Y.
        out+=[name+':',' ldy $70',' cpy '+imm(513-4*len(pieces)),' bcc .space',
              ' brl .edge' if bounded else ' jml SlowDraw','.space',' lda $62',' clc',' adc '+imm(min(xs)),
              ' cmp '+imm(256-max(xs)+min(xs)),' bcs .clip',
              ' lda $68',' clc',' adc '+imm(min(ys)+32),
              ' cmp '+imm(256-max(ys)+min(ys)),' bcc .ok',' brl .edge','.clip',' brl .edge','.ok']
        # Tiles below 512 share the actor attributes. Fold those
        # attributes into the base once when no addition can carry
        # into them. A flagged or bank-crossing tile keeps native XOR.
        top=max(t[2] for t in pieces)
        fold=top<256 and len(pieces)>=6
        if fold:
            out+=[' lda $6C',' cmp '+imm(512-top),' bcc +',' jml SlowDraw','+',' ora $6A',' sta $6C']
        # All pieces are onscreen here. Accumulate deltas between
        # adjacent OAM words instead of reloading the base each time.
        for col,base,values in [(252,'$64',[x+256*y for x,y,_,_ in pieces]),
                                (254,'$6C',[t for _,_,t,_ in pieces])]:
            xor = col==254 and not fold
            for i,v in enumerate(values):
                if not i or xor:
                    out+=[' lda '+base]
                    delta=v
                else:
                    delta=v-values[i-1]
                if delta in (1,2):
                    out+=[' inc']*delta
                elif delta:
                    out+=[' clc',' adc '+imm(delta)]
                if xor:out+=[' eor $6A']
                out+=[' sta.w $%04X,y'%(col+i*4)]
        if any(flags):
            out+=[' lda '+imm(idx*32),' sta $66',' lda '+imm(len(pieces)),' jml FinishDraw']
        else:
            out+=[' lda '+imm(len(pieces)),' jml AdvanceDraw']
        # Same clipping ranges as $82C18E. The encoder uses Y as
        # the current OAM byte offset, and X for the high byte index.
        # At a horizontal edge, skip only pieces fully outside the screen.
        right=max(x+(16 if big else 8) for x,_,_,big in pieces)
        out+=['.edge',' lda $62',' clc',' adc '+imm(right-1),
              ' cmp '+imm(255+right-min(xs)),' bcc +',' jml $82C187','+']
        if fallback:
            out+=[' jml SlowDraw']
            continue
        if strip or bounded:
            # Check Y just once. High bits for negative X must be set
            # individually. Size bits depend only on the emitted count.
            out+=[' lda $68',' clc',' adc '+imm(min(ys)+32),
                  ' cmp '+imm(256-max(ys)+min(ys)),' bcc +',' jml SlowDraw','+',
                  # Clipped X can borrow from the packed Y in $64.
                  ' lda $68',' xba',' and #$FF00',' sta $66',' tyx']
            if bounded:
                large_count=sum(bool(t[3]) for t in pieces)
                assert all(bool(t[3])==(i<large_count) for i,t in enumerate(pieces))
            for i,(dx,dy,tile,large) in enumerate(pieces):
                if bounded:
                    # The 33-piece pose has one large prefix. Save the
                    # visible prefix size before emitting the small tail.
                    if i==large_count:
                        out+=[' txa',' sec',' sbc $70',' asl #3',' sta $64']
                    out+=[' cpx #$0200',' bcc +',
                          ' jml StripDone' if large else ' jml MixedDone','+']
                skip='.skip'+str(i)
                out+=[' lda $62',' clc',' adc '+imm(dx),' cmp #$0100',' bcc +',
                      ' cmp '+imm(-15 if large else -7),' bcc '+skip,' pha',' lda.l HighIndex,x',' tay',
                      ' lda.l HighBits,x',' ora $02FC,y',' sta $02FC,y',' pla',' and #$00FF',
                      '+',' ora $66',' clc',' adc '+imm(256*dy),' sta.w $00FC,x',
                      ' lda '+imm(tile),' clc',' adc $6C',' eor $6A',' sta.w $00FE,x',
                      ' inx #4',skip]
            out+=[' jml MixedDone' if bounded else ' jml StripDone']
            continue
        out+=[' tyx']
        for dx,dy,tile,large in pieces:
            out+=[' lda $62',' clc',' adc '+imm(dx),' cmp #$0100',' bcc +',
                  ' cmp '+imm(-15 if large else -7),' bcc .skip%d'%len(out),'+',' sta $64',
                  ' lda $68',' clc',' adc '+imm(dy+32),' cmp #$0100',' bcs .skip%d'%len(out),
                  ' sbc #$001F',' xba',' and #$FF00',' sta $66',' lda $64',
                  ' and #$00FF',' ora $66',' sta.w $00FC,x',
                  ' lda '+imm(tile),' clc',' adc $6C',' eor $6A',' sta.w $00FE,x',
                  ' lda $64',' bpl +',' lda.l HighBits,x',' bra .hi%d'%len(out)]
            label=out[-1].split()[-1]
            out+=['+',' lda #$0000' if large else ' bra +',label]
            if large:out+=[' ora.l HighBits+2,x']
            out+=[' sta $66',' lda.l HighIndex,x',' tay',' lda $66',' ora $02FC,y',' sta $02FC,y',
                  '+',' inx #4']
            out+=[label.replace('.hi','.skip')]
        out+=[' stx $70',' txa',' lsr',' lsr',' sta $72',' jml $82C187']
    out+=['assert pc() <= $%02XFFFF'%bank]
    (dest/'generated.asm').write_text('\n'.join(out)+'\n',encoding='ascii')
