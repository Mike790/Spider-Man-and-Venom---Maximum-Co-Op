; Demogoblin can choose to dismount before his entrance
; crosses the outer walls of Rooftop 2. Keep flying until over land.
org $84DA50
 jml Approach
 nop
org $EFB700
Approach:
 lda !Active
 beq .stock
 lda $0A0E
 cmp #$001C
 bne .stock
 lda $06,x
 cmp #$0160
 bcc .fly
 cmp #$0260
 bcs .fly
.stock
 lda $1CAA
 bne .fly
 jml $84DA55
.fly
 jml $84DABF
assert pc() < $EFB750

; Run after both contexts have returned. Use actor coordinates, not
; screen edges. Never treat an offscreen entrance as a fall.
org $8181A9
 jsl RoofCheck
org $EFB750
RoofCheck:
 lda !Active
 beq .return
 lda $0A0E
 cmp #$001C
 beq .ledge
 cmp #$0006
 beq .standard
 cmp #$0026
 bne .return
.standard
 ldy #$0191
 bra .scan
.return
 jml $82D2C9
.ledge
 ldx #!P1
 jsr Unstick
 ldx #!P2
 jsr Unstick
 ldy #$0187
.scan
macro checkRoof(at)
 cpy.w <at>+8
 bcc ?test
 bne ?skip
?test:
 lda.w <at>
 lsr
 bcc ?skip
 ldx.w #<at>
 jsr RoofEnemy
?skip:
endmacro
!at = $0C97
while !at < $161B
 %checkRoof(!at)
!at #= !at+$74
endwhile
 jml $82D2C9

RoofEnemy:
 lda $04,x
 cmp #$8034
 bcc .end
 cmp #$807A
 bcc .enemy
 cmp #$8084
 bcc .end
 cmp #$816C
 bcs .end
.enemy
 ; Zero HP can still be live. Do not restart an existing defeat.
 lda $27,x
 bit #$4000
 bne .end
 lda $41,x
 bmi .end
 lda $43,x
 bpl .end
 lda $08,x
 bmi .end
 cmp #$01B0
 bcs .fall
 cpy #$0187
 bne .end
 bra Inward
.end
 rts
.fall
 ; The real stage floor is $0190. At 32 pixels below it, enter
 ; the normal zero-health state via the actor's own reaction table.
 phy
 stz $41,x
 jsl $85DDB4
 lda #$0022
 jsl $81C4EA
 ply
 rts

Unstick:
 lda $08,x
 cmp #$0187
 bcc .done
 cmp #$01B0
 bcs .done
 bra Inward
.done
 rts
Inward:
 ; $400B spans $0108..$0142 and $400C starts at $028A.
 ; Above the parapet top ($0186), jumping and walking are unchanged.
 lda $12,x
 inc
 lsr
 clc
 adc #$0142
 cmp $06,x
 bcc .right
 sta $06,x
 bra .land
.right
 lda $12,x
 inc
 lsr
 sta $29
 lda #$028A
 sec
 sbc $29
 cmp $06,x
 bcs .land
 sta $06,x
.land
 lda $08,x
 cmp #$0191
 bcc .done
 lda #$0190
 sta $08,x
.done
 rts
assert pc() < $EFBA00
