; Build the two per-frame overlap lists in one walk. Preserve native
; order, the exclusion of the opponent held by P1, and the sentinels.
org $818195
 jsl MakeLists
 nop #4
org $EF8000
macro list(at)
 lda.w <at>
 lsr
 bcc ?next
 bit #$0002
 beq ?second
 lda.w #<at>
 sta $193F,x
 inx
 inx
?second:
if <at> >= $0C97
 lda.w <at>+2
 bit #$0020
 beq ?next
 lda.w #<at>
 cmp $96
 beq ?next
 sta $190F,y
 iny
 iny
endif
?next:
endmacro
MakeLists:
 lda $1F2E
 beq +
 jsr Portrait
+
 ldx #$0000
 ldy #$0000
!at = $0C23
while !at < $161B
 %list(!at)
!at #= !at+$74
endwhile
 lda #$FFFF
 sta $190F,y
 sta $193F,x
 lda $0A0E
 cmp #$0006
 bne +
 jsl CheckRoofGeometry
+
 lda #$FFFF
 txy
 ldx #$161B
 rtl

; Same stable insertion order and signed overlap tests as $82BBF9.
; Keep the item being inserted in Y, shifting earlier items once each.
org $82BBB1
 jml DepthSort
org $EF8500
DepthSort:
 ldx #$0002
.outer
 cpx #$0030
 bcs .done
 cpx $1AEC
 bcs .done
 stx $29
 ldy $1ABC,x
 jmp (.entries,x)
.done
 jml $82BBF8
.entries
 dw .done
!i = 1
while !i <= 23
 dw Sort!i
!i #= !i+1
endwhile
macro insert(i)
Sort<i>:
 ldx.w $1ABA+(<i>*2)
 lda $0A,x
 sec
 sbc $000A,y
 asl
 clc
 adc $16,x
 sec
 sbc $0016,y
 bpl +
 eor #$FFFF
 inc
+
 sec
 sbc $16,x
 cmp $0016,y
 bmi ?height
 lda $000A,y
 cmp $0A,x
 bcc ?leave
 bra ?shift
?height:
 lda $08,x
 sec
 sbc $0008,y
 asl
 sec
 sbc $14,x
 clc
 adc $0014,y
 bpl +
 eor #$FFFF
 inc
+
 sec
 sbc $14,x
 cmp $0014,y
 bmi ?lateral
 lda $0008,y
 sec
 sbc $0014,y
 sec
 sbc $08,x
 clc
 adc $14,x
 bpl ?leave
 bra ?shift
?lateral:
 lda $06,x
 sec
 sbc $0006,y
 bpl +
 eor #$FFFF
 inc
+
 asl
 sec
 sbc $12,x
 cmp $0012,y
 bmi ?leave
 lda $0006,y
 sec
 sbc $06,x
 asl
 sec
 sbc $0012,y
 clc
 adc $12,x
 bmi ?shift
?leave:
 sty.w $1ABC+(<i>*2)
 jmp InsertNext
?shift:
 stx.w $1ABC+(<i>*2)
endmacro
!i = 23
while !i > 0
 %insert(!i)
!i #= !i-1
endwhile
 sty $1ABC
InsertNext:
 ldx $29
 inx
 inx
 jmp DepthSort_outer
assert pc() < $EFA000

; Original setup chose the story portrait before the menu identity
; was installed. Queue the actual heroes, one per free HUD transfer.
org $EFA000
Portrait:
 lda #$2000
 bit $0ACA
 bne .done
 lda $1F2E
 cmp #$0002
 bne .primary
 ; Load the partner with the packed shadow tiles, or restore
 ; all six native tiles when leaving co-op for a survivor.
 lda !Active
 sta $1F3E
 beq .restore
 lda.l $7FF056
 beq .spider2
 lda #$D0C0
 bra .packed
.spider2
 lda #$D000
 bra .packed
.restore
 lda #$D180
.packed
 ldx #$0030
 ldy #$0060
 sta $0AE0
 clc
 adc #$0060
 sta $0AEA
 sep #$20
 lda #$EF
 bra .bank
.primary
 lda $09A8
 ldx #$0000
 ldy #$0040
.source
 cmp #$0000
 beq .spider
 lda #$A332
 bra .copy
.spider
 lda #$A2B2
.copy
 sta $0AE0
 clc
 adc #$0040
 sta $0AEA
 sep #$20
 lda #$AA
.bank
 sta $0AE2
 rep #$20
 stx $0ADE
 txa
 clc
 adc #$0100
 sta $0AE8
 sty $0AE4
 sty $0AE6
 dec $1F2E
 lda #$2000
 tsb $0ACA
.done
 rts
assert pc() < $EFA100

; Probe solid actors directly in native list order. Use the same
; 16-bit signed comparisons and rounding as $819EDB. Build the
; response box only for a hit. Preserve the separate $0C23 test.
org $819E58
 jml Solids
org $EFB600
Solids:
 lda $0A0E
 cmp #$0006
 bne .loop
 jml RoofSolids
.loop
 ldx $190F,y
 bmi .end
 cpx $0B0A
 beq .next
 lda $B0
 sec
 sbc $06,x
 bpl +
 eor #$FFFF
 inc
+
 asl
 sec
 sbc $B6
 cmp $12,x
 bpl .next
 lda $08,x
 asl
 sec
 sbc $14,x
 lsr
 sta $C0
 lda $B2
 sec
 sbc $C0
 bpl +
 eor #$FFFF
 inc
+
 asl
 sec
 sbc $B8
 cmp $14,x
 bpl .next
 lda $16,x
 lsr
 clc
 adc $0A,x
 sta $C2
 lda $B4
 sec
 sbc $C2
 bpl +
 eor #$FFFF
 inc
+
 asl
 sec
 sbc $BA
 cmp $16,x
 bmi .hit
.next
 iny
 iny
 bra .loop
.end
 jml $819E8A
.hit
 lda $06,x
 sta $BE
 lda $12,x
 sta $C4
 lda $14,x
 sta $C6
 lda $16,x
 sta $C8
 jml $819ED5
assert pc() < $EFB700

; $82BB1E rebuilds the depth and priority lists every display.
; Fold in the fixed stride and let Append add the second actor.
org $82BB21
 jml BuildDepth
 nop
org $EFBA00
macro depthSlot(at)
 lda.w <at>
 lsr
 bcc ?next
 bit.w <at>+2
 bvs ?next
 ldx.w #<at>
 bit #$0008
 bne ?special
 cpx $96
 beq ?next
 bit.w <at>+$49
 bpl ?next
 cpx $9C
 beq ?next
 txa
 sta $1ABC,y
 iny
 iny
 bra ?next
?special:
 jsr Priority
?next:
endmacro
BuildDepth:
 ; Wall-climbing enters at $BB21 with X=$0BAF. P1 is appended last.
 ldy #$0000
 cpx #$0BAF
 beq +
 %depthSlot($0B3B)
+
!at = $0BAF
while !at < $161B
 %depthSlot(!at)
!at #= !at+$74
endwhile
 ldx #$161B
 jml Append
Priority:
 sty $78
 bit #$0010
 bne .front
 ldy $1AF2
 and #$0080
 beq +
 lda #$0002
+
 sta $1AF4,y
 txa
 sta $1AF6,y
 dey #4
 sty $1AF2
 ldy $78
 rts
.front
 ldy $1AEE
 and #$0080
 beq +
 lda #$0002
+
 sta $1AF4,y
 txa
 sta $1AF6,y
 iny #4
 sty $1AEE
 ldy $78
 rts
assert pc() < $EFC000

; The first arena tests the same four stationary solids on each
; moving axis. Verify all dimensions once per update. A reordered
; list or altered geometry takes the ordinary path.
org $EFC200
macro fixedBox(at,id,x,y,z,w,h,d)
 lda.w <at>+4
 cmp.w #<id>
 bne ?bad
 lda.w <at>+6
 cmp.w #<x>
 bne ?bad
 lda.w <at>+8
 cmp.w #<y>
 bne ?bad
 lda.w <at>+10
 cmp.w #<z>
 bne ?bad
 lda.w <at>+18
 cmp.w #<w>
 bne ?bad
 lda.w <at>+20
 cmp.w #<h>
 bne ?bad
 lda.w <at>+22
 cmp.w #<d>
 beq ?ok
?bad:
 rtl
?ok:
endmacro
CheckRoofGeometry:
 lda #$0000
 sta.l $7FF0A2
 ; The list is rebuilt once per update. Specialize only this
 ; exact prefix, then handle any movable props in the usual loop.
 lda $190F
 cmp #$0D0B
 bne .other
 lda $1911
 cmp #$0D7F
 bne .other
 lda $1913
 cmp #$0DF3
 bne .other
 lda $1915
 cmp #$0E67
 beq +
.other
 rtl
+
 %fixedBox($0D0B,$400D,$01F0,$0190,$00F8,$01C0,$000E,$0014)
 %fixedBox($0D7F,$4008,$01E8,$01A0,$0100,$01A0,$0010,$00B0)
 %fixedBox($0DF3,$400B,$0115,$0190,$0108,$001A,$000E,$00A0)
 %fixedBox($0E67,$400C,$02B0,$0190,$0108,$000C,$000E,$00A0)
 lda #$0001
 sta.l $7FF0A2
 rtl

macro axis(center,size,pos,span)
 lda.b <pos>
 sec
 sbc.w #<center>
 bpl +
 eor #$FFFF
 inc
+
 asl
 sec
 sbc.b <span>
 cmp.w #<size>
endmacro

; Test the narrowest axis first. Preserve the original list order,
; response coordinates and the live tests for all remaining objects.
macro fixedTest(i,at,x,y,z,w,h,d)
if <i> == 0
 %axis(<z>,<d>,$B4,$BA)
 bpl ?next
elseif <i> == 2
 %axis(<y>,<h>,$B2,$B8)
 bpl ?next
endif
 %axis(<x>,<w>,$B0,$B6)
 bpl ?next
if <i> != 2
 %axis(<y>,<h>,$B2,$B8)
 bpl ?next
endif
if <i> != 0
 %axis(<z>,<d>,$B4,$BA)
 bpl ?next
endif
 lda $0B0A
 cmp.w #<at>
 beq ?next
 ldy.w #<i>
 ldx.w #<at>
 lda.w #<y>
 sta $C0
 lda.w #<z>
 sta $C2
 jml Solids_hit
?next:
endmacro
RoofSolids:
 lda.l $7FF0A2
 bne +
 jml Solids_loop
+
 %fixedTest(0,$0D0B,$01F0,$0189,$0102,$01C0,$000E,$0014)
 %fixedTest(2,$0D7F,$01E8,$0198,$0158,$01A0,$0010,$00B0)
 ; Reject both side rails together for narrow interior boxes.
 ; Width <= 80 means the left rail ends at 277+53 and the right
 ; starts at 688-46. Strict overlap excludes touching endpoints.
 lda $B6
 cmp #$0051
 bcs .sides
 lda $B0
 sec
 sbc #$014A
 cmp #$0139
 bcs .sides
 brl .tail
.sides
 %fixedTest(4,$0DF3,$0115,$0189,$0158,$001A,$000E,$00A0)
 %fixedTest(6,$0E67,$02B0,$0189,$0158,$000C,$000E,$00A0)
.tail
 ldy #$0008
 jml Solids_loop
assert pc() < $EFC600

; The movement filter at $85CB91 doubles and subtracts, then
; performs two signed halves rounded toward +infinity. Tabulate
; the small, common range. Larger impulses run the original routine.
org $818283
 jsl FilterMotion
org $EFD300
FilterMotion:
macro motion(at,velocity)
 lda.w <velocity>
 asl
 asl
 clc
 adc.l MotionTable,x
 sta.w <at>+2
 asl #4
 sta.w <at>
endmacro
 ; Check all three before writing so the fallback starts clean.
 lda $1AB6
 clc
 adc #$0080
 cmp #$0100
 bcs .original
 asl
 pha
 lda $1AB2
 clc
 adc #$0080
 cmp #$0100
 bcs .pop
 asl
 pha
 lda $1AAE
 clc
 adc #$0080
 cmp #$0100
 bcs .pop2
 asl
 tax
 %motion($1AAC,$0B47)
 plx
 %motion($1AB0,$0B49)
 plx
 %motion($1AB4,$0B4B)
 rtl
.pop2
 plx
.pop
 plx
.original
 jml $85CB75

MotionTable:
!v = 0
while !v < 256
 dw (((!v*3)+3)>>2)-96
!v #= !v+1
endwhile
assert pc() < $EFD600
