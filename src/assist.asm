; In solo the summoned actor owns the second hero's graphics slot.
; Keep that slot private in duo. Move a helper and its $0844 clone
; together to a free part of the native actor sheet before requests.
org $82D6B5
 jsl AssistColors

org $EFB000
AssistColors:
 ldy !Active
 beq .stock
 sta.l $7FF094
 txa
 sta.l $7FF092
 jsr ChooseColor
 rtl
.stock
 jml $81BAB9

; Protect both heroes and the interface. Look for a palette that no
; active actor is using. A full screen can borrow the HUD colors.
ChooseColor:
 ldy #$0E00
.try
 ldx #$0C23
 sty $29
.next
 lda $00,x
 lsr
 bcc .skip
 lda $04,x
 cmp #$0844
 beq .skip
 cmp #$0826
 bcc .check
 cmp #$0838
 bcc .skip
.check
 lda $00,x
 bit #$0040
 beq +
 lda $64,x
+
 and #$0E00
 cmp $29
 beq .used
.skip
 txa
 clc
 adc #$0074
 tax
 cpx #$161B
 bcc .next
 sty $1F56
 tya
 xba
 lsr
 sta $09FA
 lda.l $7FF092
 tax
 lda.l $7FF094
 jsl $81BAB9
 lda #$0002
 sta $09FA
 rts
.used
 tya
 sec
 sbc #$0200
 tay
 cmp #$0600
 bcs .try
 lda #$0200
 sta $1F56
 rts

AssistSheet:
 ldx $09C6
 cpx #$0C97
 bcc .end
 cpx #$161B
 bcs .end
 lda $04,x
 cmp #$0826
 bcc .end
 cmp #$0838
 bcs .end
 lda $1F,x
 cmp #$0A00
 bne .check
 lda $1F56
 beq +
 jsr ChooseColor
+
 lda #$1A00
 bra .try
.end
 rtl
.check
 ; A wave may have spawned since the previous update.
 cmp #$0E00
 bcs .try
 lda #$1A00
.try
 sta $29
 clc
 adc #$0400
 sta $2B
 ldx #$0C23
.loop
 lda $00,x
 lsr
 bcc .next
 lda $04,x
 cmp #$0844
 beq .next
 cmp #$0826
 bcc +
 cmp #$0838
 bcc .next
+
 lda $1F,x
 cmp $2B
 bcs .next
 lda $21,x
 beq .next
 lsr
 clc
 adc $1F,x
 cmp $29
 beq .next
 bcs .conflict
.next
 txa
 clc
 adc #$0074
 tax
 cpx #$161B
 bcc .loop
 bra .apply
.conflict
 lda $29
 sec
 sbc #$0200
 cmp #$0E00
 bcs .try
 ; All four actor pages busy. Suppress only the helper art for this
 ; update, preserving the move script and both controllable actors.
 stz $29
.apply
 ldx #$0C97
.visit
 lda $00,x
 lsr
 bcc .skip
 lda $04,x
 cmp #$0844
 beq .helper
 cmp #$0826
 bcc .skip
 cmp #$0838
 bcs .skip
.helper
 lda $29
 bne +
 stz $18,x
 stz $1A,x
+
 cmp $1F,x
 beq .color
 sta $1F,x
 lsr #4
 sta $3F,x
 stz $1A,x
.color
 lda $1F56
 beq .skip
 lda $00,x
 and #$F1FF
 ora $1F56
 sta $00,x
 lda $1C,x
 and #$FFF1
 sta $2D
 lda $1F56
 xba
 ora $2D
 sta $1C,x
.skip
 txa
 clc
 adc #$0074
 tax
 cpx #$161B
 bcc .visit
 rtl
; The Alleyway callback normally waits for helper tile $04B2 with
; fewer than ten ticks left. The object's visible pose can be zero
; when the shared graphics pages are occupied (see .helper above).
; Restart the timer on each of the two scripted requests.
!LastAssistStart = $7FF0B8
AlleyFinalStart:
 lda $A0
 sta.l !LastAssistStart
 lda #$FE34
 sta $1C5E
 rtl

AlleyFinal:
 ldx $09C6
 lda $0A0E
 cmp #$0008
 bne .stock
 lda !Count
 beq .stock
 lda $0A10
 bne .wait
 ; Allow the initial summon delay, when the slot is still FFFF.
 ; The stock scene reaches its cue around tick 296 and releases
 ; the helper around tick 461. Count gameplay updates, not VBlanks.
 lda $A0
 sec
 sbc.l !LastAssistStart
 cmp #$021C
 bcs .clear
 cmp #$012C
 bcc .actor
 bit $0B16
 bpl .clear
.actor
 cpx #$0C97
 bcc .wait
 cpx #$161B
 bcs .wait
 lda $00,x
 lsr
 bcc .wait
 lda $04,x
 cmp #$0828
 bne .wait
 lda $25,x
 cmp #$0004
 bne .stock
 ; Keep a blank tile request from entering the next animation
 ; update as a null pose. This phase starts on the final hold.
 lda $18,x
 bne +
 lda #$04B2
 sta $18,x
 ; The final hold already uploaded this sheet. Keep the cache in
 ; sync as well so the engine need not requeue a full helper DMA.
 sta $1A,x
+
 ; The helper also runs its animation backwards after the hold.
 ; Use the state and timer, even if the last image wasn't uploaded.
 jml $81FE3E
.stock
 lda $18,x
 jml $81FE39
.wait
 jml $81FE51
.clear
 ; Reuse the native clear and health refill, including survivor logic.
 jml $81FE45
assert pc() < $EFB300

org $81FE2D
 jsl AlleyFinalStart
 nop #2
assert pc() == $81FE33
org $81FE34
 jml AlleyFinal
 nop

; If the first scripted helper has disappeared but its busy bit is
; still set, the native callback waits forever. Never evict a live
; helper. Keep the second request and its full animation in sequence.
org $81FE03
 jsl AlleyFirstStart
 nop #2
org $81FE13
 jml AlleyFirst
 nop
org $EFB550
AlleyFirstStart:
 lda $A0
 sta.l !LastAssistStart
 lda #$FE13
 sta $1C5E
 rtl
AlleyFirst:
 bit $0B16
 bpl .ready
 lda !Count
 beq .wait
 lda $0A0E
 cmp #$0008
 bne .wait
 lda $0A10
 bne .wait
 lda $A0
 sec
 sbc.l !LastAssistStart
 cmp #$021C
 bcc .wait
 phx
 ldx $09C6
 cpx #$0C97
 bcc .release
 cpx #$161B
 bcs .release
 lda $00,x
 lsr
 bcc .release
 lda $04,x
 cmp #$082A
 bne .release
 plx
.wait
 jml $81FE33
.release
 plx
 stz $0B16
.ready
 jml $81FE18
assert pc() < $EFB600
