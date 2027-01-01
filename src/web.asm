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

; Both players can start another swing while two old lines retract.
; The stock third pair ($26/$36) aliases P2's name and meter. Pick
; the DMA and OAM addresses together after updating world objects,
; before $82:BD45 submits any sprites. No scan on ordinary frames.
org $82AC01
 jml LineTiles
 nop
org $C0F900
LineTiles:
 cpx #$16E3
 bne .source
 lda !Active
 beq .solo
 ; $84:DBEA can attach a small $0802 object at $4E to $09AE.
 ; During that move prefer an idle line or a free impact pair.
 lda $09AE
 bmi .spare
 lda #$0022
 bit $168F
 bpl .use
 lda #$0024
 bit $16B9
 bpl .use
 ldy #$0010
.find
 lda $1BC8,y
 ora $1BCA,y
 beq .impact
 dey
 dey
 bpl .find
 ; All three lines and all effect pairs busy. Check ownership
 ; explicitly before deferring just this line's pixels for one frame.
 ldy #$0C23
.check
 lda $0000,y
 lsr
 bcc .next
 lda $0004,y
 cmp #$0802
 beq .defer
.next
 tya
 clc
 adc #$0074
 tay
 cpy #$161B
 bcc .check
.spare
 lda #$004E
 bra .use
.solo
 lda #$0026
 bra .use
.impact
 tya
 lsr
 ora #$01E0
.use
 sta $1A,x
 asl #4
 sta $1C,x
 clc
 adc #$0100
 sta $1E,x
.source
 ldy $08,x
 lda $9276,y
 jml $82AC06
.defer
 stz $1C,x
 jml $82AC16
assert pc() <= $C0F990
; A zero destination must never become a write over P1's portrait.
org $82AC48
 jml LineUpload
 nop
org $82C65E
 jml LineDraw
 nop
org $C0F990
LineUpload:
 ldy $1C,x
 beq .skip
 sty $2116
 jml $82AC4D
.skip
 jml $82AC70
LineDraw:
 lda $1C,x
 beq .skip
 lda $12,x
 cmp #$0000
 jml $82C663
.skip
 jml $82C665
assert pc() < $C0FA00
