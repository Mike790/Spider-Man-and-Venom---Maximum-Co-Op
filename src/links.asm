; Enemy holding the second hero. The engine gives the actor in $94
; an early tick at $81AA32, then skips it at $81AA18. On P2's turn
; the early pass has already run with P1's $94. Dispatch the linked
; enemy in P2's context before the player state machine.
org $C08D00
LinkedEnemy:
 ldx $94
 cpx #$0C97
 bcc .done
 cpx #$161B
 bcs .done
 txa
 cmp.l $7FF058
 beq .done
 ; Match the original object counter (one-based, stride $74).
 lda #$0001
 ldy #!P1
.loop
 cpy $94
 beq .found
 bcs .done
 inc
 pha
 tya
 clc
 adc #$0074
 tay
 pla
 bra .loop
.found
 sta $9A
 lda $00,x
 lsr
 bcc .done
 lda $04,x
 bpl .done
 bit #$1000
 bne .done
 jsl TickLinked
.done
 rts
TickLinked:
 pea $81DC
 jml $81AA61
assert pc() < $C09000

; $85D1FA copies four high-OAM words in rotating order. A display
; interrupt in the loop can change the DP scratch used for its stop
; condition. Bound the writes by Y independently of that scratch.
org $85D1FA
RotateHighWord:
org $85D205
 txa
 and #$0007
 tax
 cpy #$0008
 bcc RotateHighWord
 nop #2
assert pc() == $85D211

; During Carrion's latch, keep the same target for his AI and the
; post-pass placement code. $09BA is the engine's Carrion slot.
org $C0DF00
LockTarget:
 ldx $09BA
 cpx #$0C97
 bcc .usual
 cpx #$161B
 bcs .usual
 lda $29,x
 cmp #$FC09
 bne .usual
 phx
 lda.l $7FD000,x
 pha
 jsr PickTargets
 pla
 plx
 sta.l $7FD000,x
 rts
.usual
 jmp PickTargets
assert pc() < $C0E000

org $82CC70
 jml Latch
 nop
org $EFC000
Latch:
 lda !Active
 bne .pair
 sep #$20
 lda $0B57
 jml $82CC75
.pair
 ldy #!P1
 lda.l $7FD000,x
 cmp #$0002
 bne +
 ldy #!P2
+
 lda $001B,y
 eor $1B,x
 and #$4000
 eor $1B,x
 sta $1B,x
 jsl .position
 jml $82CC86
.position
 pea $E864
 lda $0006,y
 sta $06,x
 lda $0008,y
 sta $08,x
 lda $000A,y
 sta $0A,x
 lda $001A,y
 beq .stand
 clc
 adc #$A956
 tay
 lda [$7C],y
 ; Several grabbed poses have no valid head anchor. $D427
 ; would move a live enemy 84 pixels below the player's feet.
 cmp #$D427
 bne .anchor
.stand
 ldy #$A9B6
 lda [$7C],y
.anchor
 jml $82A713
assert pc() < $EFC100

; A defeated or removed attacker cannot finish its hold. Inspect
; the link before either early dispatch can follow a vacant slot.
org $EFC100
CheckGrab:
 lda $96
 cmp #!P1
 bne .done
 ldx $94
 cpx #$0C97
 bcc .done
 cpx #$161B
 bcs .done
 lda $00,x
 lsr
 bcc .free
 lda $04,x
 bpl .free
 lda $41,x
 bne .done
 lda $27,x
 and #$4400
 cmp #$4400
 bne .done
.free
 lda #$FFFF
 sta $94
 sta $96
 ; A falling grab can carry the held actor below the building
 ; before the attacker's defeat becomes visible. Land on the deck.
 lda $0A0E
 cmp #$001C
 beq .roof
 cmp #$0006
 beq .roof
 cmp #$0026
 bne .resume
.roof
 lda $0B43
 cmp #$0190
 bmi .resume
 lda #$0190
 sta $0B43
 stz $0B72
 lda #$0028
 jml $81A0DF
.resume
 lda #$0058
 jml $81A0DF
.done
 rtl
assert pc() < $EFC180
; The native hit callbacks can see only the current player's $94/$96.
; If the parked hero owns the link, finish the release in that hero's
; next update, before the early enemy tick. Leave damage on the hitter.
!BreakOne = $7FF0D2
!BreakTwo = $7FF0D4
org $85DD70
 jml HitHolder
org $C0E900
HitHeld:
 txa
 cmp.l $7FF05A
 bne +
 jsr QueueBreak
+
 lda $04,x
 rtl

HitHolder:
 cpx $94
 beq .own
 lda !Active
 beq .done
 txa
 cmp.l $7FF058
 bne .done
 jsr QueueBreak
.done
 jml $85DD84
.own
 jml $85DD74

QueueBreak:
 cpx #$0C97
 bcc .done
 cpx #$161B
 bcs .done
 pha
 lda !Context
 bne .first
 pla
 sta.l !BreakTwo
 rts
.first
 pla
 sta.l !BreakOne
.done
 rts

ClearBreaks:
 lda #$0000
 sta.l !BreakOne
 sta.l !BreakTwo
 rtl

ResolveBreak:
 lda !Context
 bne .second
 lda.l !BreakOne
 beq .done
 tax
 lda #$0000
 sta.l !BreakOne
 bra .check
.second
 lda.l !BreakTwo
 beq .done
 tax
 lda #$0000
 sta.l !BreakTwo
.check
 cpx $96
 bne .rescue
 lda $94
 cmp #!P1
 bne .done
 ; The engine also clears a web link and selects the release pose.
 jml $81D64B
.rescue
 cpx $94
 bne .done
 lda $96
 cmp #!P1
 bne .done
 lda $0B60
 cmp #$0180
 bne .done
 lda #$FFFF
 sta $94
 sta $96
 lda #$00B8
 jml $81A0DF
.done
 rtl
assert pc() < $C0EA00
