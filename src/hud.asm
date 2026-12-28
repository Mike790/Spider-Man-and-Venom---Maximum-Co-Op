; Each player has their own target, type, timeout, HP and portrait.
; Publish the four transfer addresses only after validating a live slot.
org $81C07A
 jsl RecordHit
 nop #2
org $82BD05
 jsl PlayerStatus
org $82B687
 jml HudDMA
 nop #2
org $F08000
 incbin "names.bin"
org $F0E000
Faces:
 incbin "faces.bin"
Scales:
 incbin "bases.bin"
org $F18000
Widths:
 incbin "widths.bin"
org $F1A000
 incbin "bars.bin"
org $EFA100
RecordHit:
 lda !Active
 beq .return
 cpx #$0C97
 bcc .return
 cpx #$161B
 bcs .return
 lda $04,x
 cmp #$8034
 bcc .return
 cmp #$816C
 bcs .return
 jsl HitHeld
 phy
 phx
 and #$01FE
 tax
 lda.l Scales,x
 beq .end
 ldy #$0000
 lda !Context
 beq +
 ldy #$000A
+
 txa
 cmp $1F42,y
 bne .change
 lda $1F44,y
 bne .refresh
.change
 txa
 sta $1F42,y
 lda #$FFFF
 sta $1F46,y
 sta $1F48,y
.refresh
 lda #$0096
 sta $1F44,y
 pla
 tax
 sta $1F40,y
 ply
 bra .return
.end
 plx
 ply
.return
 lda #$0400
 cpx $0B0C
 rtl

PlayerStatus:
 lda !Active
 beq .old
 lda #$0800
 bit $A6
 beq +
 jsl $81C9D9
+
 lda #$FC00
 trb $A6
 lda $A6
 bit #$0200
 bne .old
 rtl
.old
 jml $85C432

macro digit(to)
 cmp #$000A
 bcc +
 lda #$0009
+
 asl
 tax
 lda $B6C8,x
 ora #$3200
 sta.w <to>
endmacro
macro hero(o,x,portrait,lives,score,hp,flash)
 lda.w #$1000+<x>
 sta.w <o>
 lda.w #<portrait>
 sta.w <o>+2
 lda.w #$13F6+<x>
 sta.w <o>+4
 lda.l <lives>
 %digit(<o>+6)
!d = 0
while !d < 6
 lda.w #$1010+<x>+(!d*8)
 sta.w <o>+8+(!d*4)
 lda.l <score>+10-(!d*2)
 %digit(<o>+10+(!d*4))
 lda.w #$1810+<x>+(!d*8)
 sta.w <o>+32+(!d*4)
!d #= !d+1
endwhile
 lda.w <hp>
 and.l <flash>
 ldx #$3202
!d = 0
while !d < 6
 cmp.w #(!d*8)+1
 bcs +
 ldx #$3212
+
 stx.w <o>+34+(!d*4)
!d #= !d+1
endwhile
endmacro

macro target(base,o,x,face,name,job,flag)
 lda.w <base>+4
 bne +
 brl ?hide
+
 dec.w <base>+4
 ldx.w <base>
 lda $00,x
 lsr
 bcs +
 brl ?hide
+
 lda $04,x
 and #$81FF
 eor #$8000
 cmp.w <base>+2
 beq +
 brl ?expire
+
 lda $00,x
 bit #$0040
 beq +
 lda $64,x
+
 and #$0E00
 ora.w #$3000+<face>
 sta.w <o>+2
 ; A lethal hit can leave signed HP below zero. Normalize before
 ; comparing with the $FFFF marker for a new portrait.
 lda $41,x
 bpl +
 lda #$0000
+
 cmp.w <base>+6
 beq ?show
 sta.w <base>+6
 cmp #$0041
 bcc +
 lda #$0040
+
 asl
 tay
 ldx.w <base>+2
 lda.l Scales,x
 sta $29
 tya
 clc
 adc $29
 tay
 lda.w #<flag>*5
 trb $1F54
 lda.l Faces,x
 sta.l <job>
 txa
 asl #6
 ora #$8000
 sta.l <job>+2
 tyx
 lda.l Widths,x
 sta.l <job>+4
 lda.w #<flag>
 ldx.w <base>+8
 bmi +
 asl #2
+
 tsb $1F54
?show:
 lda.w <base>+8
 bpl ?ready
 lda.w #<flag>
 bit $1F54
 bne ?hide
 stz.w <base>+8
?ready:
 lda.w #$2200+<x>
 sta.w <o>
 lda.w #$2210+<x>
 sta.w <o>+4
 lda.w #$2220+<x>
 sta.w <o>+8
 lda.w #$3200+<name>
 sta.w <o>+6
 lda.w #$3202+<name>
 sta.w <o>+10
 bra ?end
?expire:
 stz.w <base>+4
?hide:
 lda #$E020
 sta.w <o>
 sta.w <o>+4
 sta.w <o>+8
?end:
endmacro

; Four previously reserved small objects. Reuse the same 16x8
; label on each side and keep all six score digits visible.
macro badge(o,x,bit)
 lda !Cpu
 bit.w #<bit>
 beq ?off
 lda.w #$1000+<x>
 sta.w <o>
 lda.w #$1008+<x>
 sta.w <o>+4
 lda #$3222
 sta.w <o>+2
 inc
 sta.w <o>+6
 bra ?done
?off:
 lda #$E020
 sta.w <o>
 sta.w <o>+4
?done:
endmacro
DuoHUD:
 lda #$0002
 sta $02FC
 lda #$2000
 sta $02FE
 stz $0300
 lda #$A200
 sta $0302
 lda #$00AA
 tsb $0304
 %hero($00FC,$20,$3000,$7E0990,$7E0978,$0B7C,$7E19F3)
 %hero($0134,$A0,$3404,$7FF03E,$7FF026,$1E81,$7FF0A6)
 lda.l $7FAC54
 sta $016C
 lda.l $7FAC56
 ldx $1F56
 beq +
 and #$F1FF
 ora $1F56
+
 sta $016E
 lda #$E020
 sta $0170
 ldx $0B0E
 cpx #$0012
 bcs .enemy
 lda $0B18,x
 bmi .enemy
 beq .enemy
 %digit($0172)
 lda #$1888
 sta $0170
.enemy
 %target($1F40,$0174,$20,$40,$42,$7FF080,$0001)
 %target($1F4A,$0180,$A0,$20,$26,$7FF086,$0002)
 lda.l !HudPads
 beq .done
 cmp #$0003
 beq DrawBadges
 ; Both labels use identical graphics, with different X positions.
 ldx #$10E2
 ldy #$10EA
 cmp #$0001
 beq +
 ldx #$1062
 ldy #$106A
+
 stx $018C
 sty $0190
 lda #$3222
 sta $018E
 inc
 sta $0192
.done
 rtl
DrawBadges:
 %badge($018C,$62,$0002)
 %badge($0194,$E2,$0001)
 rtl

; Consume at most one 384-byte transaction per free VBlank.
macro upload(at,n)
 ldx.w #<at>
 stx $2116
 ldx.w #<n>
 stx $4305
 lda #$01
 sta $420B
endmacro
macro panel(job,face,name)
 sep #$20
 lda #$80
 sta $2115
 lda #$01
 sta $4300
 lda #$18
 sta $4301
 lda #$AA
 sta $4304
 rep #$20
 lda.l <job>
 sta $4302
 sep #$20
 %upload(<face>,$40)
 %upload(<face>+$0100,$40)
 lda #$F0
 sta $4304
 rep #$20
 lda.l <job>+2
 sta $4302
 sep #$20
 %upload(<name>,$80)
 lda #$F1
 sta $4304
 rep #$20
 lda.l <job>+4
 sta $4302
 sep #$20
 %upload(<name>+$0100,$80)
 rep #$20
 jml $82B929
endmacro

HudDMA:
 lda !Active
 bne .duo
 lda #$0100
 trb $0ACA
 jml $82B68D
.duo
 ; The duo life digits already use the small score font. Suppress
 ; the native large life glyph upload to $0280/$0380 in duo only.
 lda #$0320
 trb $0ACA
 lda.l !Badge
 beq +
 brl .badge
+
 lda #$0001
 trb $1F54
 beq +
 brl .one
+
 lda #$0002
 trb $1F54
 beq +
 brl .two
+
 lda #$000C
 bit $1F54
 bne .bars
 jml $82B69D
.bars
 ; Names and portraits stay resident after a first hit. Upload
 ; both bars in the same blank when the heroes share a target.
 sep #$20
 lda #$80
 sta $2115
 lda #$01
 sta $4300
 lda #$18
 sta $4301
 lda #$F1
 sta $4304
 rep #$20
 lda #$0004
 trb $1F54
 beq +
 lda.l $7FF084
 sta $4302
 sep #$20
 %upload($0520,$0080)
 rep #$20
+
 lda #$0008
 trb $1F54
 beq +
 lda.l $7FF08A
 sta $4302
 sep #$20
 %upload($0360,$0080)
 rep #$20
+
 jml $82B929
.one
 %panel($7FF080,$0400,$0420)
.two
 ; Keep every part of the second enemy display outside the
 ; four stock item cache slots at $0460..$04DF and $0560..$05DF.
 %panel($7FF086,$0200,$0260)
.badge
 ; $22/23 sit between P2 enemy portrait $20/21 and name $26-29.
 lda #$0000
 sta.l !Badge
 sep #$20
 lda #$80
 sta $2115
 lda #$01
 sta $4300
 lda #$18
 sta $4301
 lda #$EF
 sta $4304
 rep #$20
 lda #$D240
 sta $4302
 sep #$20
 %upload($0220,$40)
 rep #$20
 jml $82B929
; Both layouts reserve 40 sprites. The stock HUD refreshes only
; slots 0-31, leaving the tail of P1's target, P2's entire target
; and both CPU labels behind. Retire these once on the last life.
SurvivorHUD:
 stz !Active
 stz $0304
 ldx #$001C
 lda #$E020
.hide
 sta $017C,x
 dex #4
 bpl .hide
 stz $1F44
 stz $1F4E
 stz $1F54
 stz $1F56
 lda #$0000
 sta.l !Badge
 ; Restore the stock icon's palette now that OBJ 2 is available.
 lda $0B0E
 bmi .done
 lda #$0200
 tsb $A6
.done
 rtl
assert pc() < $EFB000
; Keep the native variable-width player shadow in single player.
org $82C46E
 jml ShadowSlot
 nop
org $EFB380
ShadowSlot:
 ldx #!P1
 lda $1F3E
 bne .skip
 bit $02,x
 jml $82C473
.skip
 jml $82C49D

org $EFD000
 incbin "partner.bin"
assert pc() == $EFD240
 incbin "badge.bin"
assert pc() == $EFD280

; $82BD15 already zeroed the high table. Three small on-screen
; sprites need only their low words. Retain $C419 for clipping.
org $82C5FE
 jml EnemyShadow
 nop
org $EFCE00
EnemyShadow:
 lda $1F3E
 bne .duo
 lda $00,x
 and #$3000
 jml $82C603
.duo
 lda $00,x
 and #$3000
 ora #$0003
 sta $2E
 ldx $70
 cpx #$01F5
 bcs .clip
 lda $62
 cmp #$00F0
 bcs .clip
 lda $68
 cmp #$00E0
 bcs .clip
 xba
 ora $62
 sta $FC,x
 adc #$0008
 sta $0100,x
 adc #$0008
 sta $0104,x
 lda $2E
 sta $FE,x
 ora #$0010
 sta $0102,x
 eor #$4010
 sta $0106,x
 txa
 clc
 adc #$000C
 sta $70
 lda $72
 clc
 adc #$0003
 sta $72
 jml $82C639
.clip
 lda $2E
 jsr .piece
 lda $2E
 ora #$0010
 jsr .piece
 lda $2E
 ora #$4000
 sta $6A
 jml $82C636
.piece
 sta $6A
 jsl ShadowPiece
 lda $62
 clc
 adc #$0008
 sta $62
 rts
ShadowPiece:
 pea $E864
 jml $82C419
assert pc() < $EFD000
