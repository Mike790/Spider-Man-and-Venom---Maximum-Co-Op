; Player 2 uses the regular object renderer. At the end of the
; non-rotated path, submit their own live chain to the same emitter
; as P1, then continue with stock object links.
org $82BDA5
 jml SecondChain
 nop
org $C08A00
SecondChain:
 cpx #!P2
 beq .second
 cpx $0A02
 bne .end
 jml $82BDAA
.second
 lda !P2+$6E
 cmp #$168F
 beq .draw
 cmp #$16B9
 beq .draw
 cmp #$16E3
 bne .end
.draw
 phx
 tax
 ldy #!P2
 jsl DrawChain
 plx
.end
 jml $82BDB0
DrawChain:
 ; C658 ends in RTS. Return through bank 82's RTL.
 pea $E864
 jml $82C658
assert pc() < $C09000
