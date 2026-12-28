; Each eligible slot is visited once, even when $834B clobbers X.
; Inline the inactive and non-enemy rejects. Leave all stock hit tests,
; counters, cooldowns and damage code intact.
org $818336
 jml HitScan
org $C0F000
macro candidate(at)
 lda.w <at>
 lsr
 bcc ?next
 bit.w <at>+4
 bpl ?next
 ldx.w #<at>
 jsl CheckHit
?next:
endmacro
HitScan:
!at = $0C97
while !at < $161B
 %candidate(!at)
!at #= !at+$74
endwhile
 ldx #$161B
 jml $81834A
CheckHit:
 pea $81DC
 jml $818354
assert pc() < $C0F200

; Do not interpret a recycled enemy or inactive slot as a web.
; $85BEAE alternates between the two projectile references.
org $85BEC5
 jml CheckImpact
org $C08E00
CheckImpact:
 lda $00,x
 lsr
 bcc .skip
 lda $04,x
 and #$F800
 cmp #$0800
 bne .skip
 lda $25,x
 bne .skip
 jml $85BEC9
.skip
 jml $85BF25

; Clear references when a released helper has disappeared. Never
; free the new occupant. Both heroes use the native owner addresses.
WebAudit:
 lda $94
 bmi +
 jsl ResolveBreak
+
 lda $0B60
 cmp #$0180
 bne +
 jsl CheckGrab
+
 ldx $099C
 bmi .other
 jsr IsWeb
 bcs .other
 lda #$FFFF
 sta $099C
.other
 ldx $099E
 bmi .done
 jsr IsWeb
 bcs .done
 lda #$FFFF
 sta $099E
.done
 rts

IsWeb:
 cpx #$0C23
 bcc .invalid
 cpx #$161B
 bcs .invalid
 lda $00,x
 lsr
 bcc .invalid
 lda $04,x
 cmp #$0806
 bcc .invalid
 cmp #$0816
 bcs .invalid
 cmp #$080A
 bcs .valid
 ; A tapped web sticks in action 1 until its target releases it.
 ; When another shot replaces it, $81A9F6 clears the old +49.
 ; Only the new attachment receives the enemy's release callback.
 lda $25,x
 cmp #$0001
 bne .valid
 ldy $49,x
 bmi .orphan
 txa
 cmp $004B,y
 beq .valid
.orphan
 ; Never sever the replacement link. The caller clears just our ref.
 stz $00,x
 lda #$FFFF
 sta $49,x
 bra .invalid
.valid
 sec
 rts
.invalid
 clc
 rts

; $81AA32 has already visited P1's $099C when we enter P2.
; Do the corresponding early tick here so the projectile's own
; cleanup clears the right player's pointer via $81AADD.
SecondWeb:
 jsr WebAudit
 ldx $099C
 bmi .done
 txa
 cmp.l $7FF04A
 beq .duplicate
 jsl TickLinked
.done
 rts
.duplicate
 lda #$FFFF
 sta $099C
 rts

; Preserve the native active-object counter. Materialize addresses
; at build time so empty slots cost just a load, shift and branch.
org $C0D000
macro slot(at)
 lda.w <at>
 lsr
 bcc ?next
 lda.w <at>+4
 bit #$1000
 bne ?next
 ldx.w #<at>
 cpx $94
 beq ?next
 cpx $099C
 beq ?next
 inc $9A
 ; Avoid an entire cross-bank dispatch for the other player's
 ; objects and non-ticking records. $98 tracks the last accepted slot.
if <at> >= $0C97
 lda.l $7FD000+<at>
 cmp $1E34
 bne ?next
else
 lda $1E34
 cmp #$0001
 bne ?next
endif
 stx $98
 lda.w <at>+4
 bit #$8800
 beq ?next
 jsl AcceptedActor
?next:
endmacro
AcceptedActor:
 pea $81DC
 jml $81AA65
ObjectPass:
 stz $9A
!at = $0B3B
while !at < $161B
 %slot(!at)
!at #= !at+$74
endwhile
 ldx #$161B
 rts
assert pc() < $C0D800

; Predetermine every target before the first regular AI pass. Keep
; default P1 ownership for objects spawned midway through that pass.
org $C0D800
PickTargets:
 ; Reuse one in four regular passes. The actor AI always runs.
 lda !Cpu
 beq +
 lda $A0
 and #$0003
 bne +
 lda #$0000
 sta.l !Target
 sta.l !LeadMemory+2
 lda #$00C0
 sta.l !Range
 sta.l !LeadMemory+4
+
 lda #$0001
!slot = $0C97
while !slot < $161B
 sta.l $7FD000+!slot
!slot #= !slot+$74
endwhile

 ; Only the two web references can own a non-enemy helper.
 ldx $099C
 bmi +
 jsr MarkHelper
+
 ldx $099E
 bmi +
 jsr MarkHelper
+
macro pick(at)
 lda.w <at>
 lsr
 bcc ?next
 bit.w <at>+4
 bpl ?next
 ldx.w #<at>
 jsr Assign
?next:
endmacro
!slot = $0C97
while !slot < $161B
 %pick(!slot)
!slot #= !slot+$74
endwhile
 rts

MarkHelper:
 cpx #$0C97
 bcc .done
 cpx #$161B
 bcs .done
 lda $00,x
 lsr
 bcc .done
 lda $04,x
 bmi .done
 lda #$0002
 sta.l $7FD000,x
.done
 rts
Assign:
 ; A linked opponent is already updated by the early pass. Both
 ; standard passes must skip it while that link is held.
 cpx $94
 beq .second
 txa
 cmp.l $7FF058
 beq .next
 ; $96 is the enemy held by a hero. It must not switch sides
 ; in the middle of a throw, even when the other hero is closer.
 cmp.l $7FF05A
 beq .next
 cpx $96
 beq .second
 ; A two-strand pull keeps $94/$96 free. The pulled enemy's +4B
 ; points to one of the two web actors, even across a crossing.
 lda $4B,x
 bmi .near
 cmp $099C
 beq .second
 cmp $099E
 beq .second
 cmp.l $7FF04A
 beq .next
 cmp.l $7FF04C
 beq .next
.near
 lda $06,x
 sec
 sbc $0B41
 bpl +
 eor #$FFFF
 inc
+
 sta $29
 lda $0A,x
 sec
 sbc $0B45
 bpl +
 eor #$FFFF
 inc
+
 asl
 clc
 adc $29
 sta $2B
 lda $06,x
 sec
 sbc !P2+6
 bpl +
 eor #$FFFF
 inc
+
 sta $29
 lda $0A,x
 sec
 sbc !P2+$0A
 bpl +
 eor #$FFFF
 inc
+
 asl
 clc
 adc $29
 jsr MaybeTarget
 cmp $2B
 bcc .next
 bne .second
 txa
 bit #$0004
 beq .next
.second
 lda #$0002
 sta.l $7FD000,x
.next
 rts
assert pc() < $C0DB00

; The last pose in the US table is $0692. Leave the native no-box
; result for out-of-table references instead of following unrelated
; data through a computed collision callback.
org $81B67E
 jsl PlayerBoxes
 nop
org $81B6D4
 jsl ActorBoxes
 nop
org $81B73D
 jsl ActorBoxes
 nop
org $C0DB00
PlayerBoxes:
 sta $BC
 bra ReadBoxes
ActorBoxes:
 sta $CA
ReadBoxes:
 cpy #$0694
 bcs .empty
 tya
 lsr
 bcs .empty
 lda $98C4,y
 rtl
.empty
 lda #$0000
 rtl

; Reject invalid pose numbers before building the DMA descriptor.
org $82AB5E
 jml CheckPose
org $C0DB30
CheckPose:
 lda $18,x
 beq .same
 cmp #$0694
 bcs .reject
 bit #$0001
 bne .reject
 cmp $1A,x
 beq .same
 phx
 tax
 lda.l SheetID,x
 plx
 ldy $1A,x
 cpy #$0694
 bcs .different
 sta $34
 phx
 tyx
 lda.l SheetID,x
 plx
 cmp $34
 beq .same
.different
 jml $82ABBD
.reject
 lda $1A,x
 sta $18,x
 jml $82ABEB
.same
 jml $82ABA8


; Avoid the JML per empty slot in the pose request scan. Match
; stock priority, with the second port submitted first as in 0.2.
org $C0C200
macro poseSlot(at)
 lda.w <at>
 lsr
 bcc ?absent
 ; Match $82ABA8 for an unchanged, valid pose without crossing banks.
 lda.w <at>+$18
 cmp.w <at>+$1A
 bne ?request
 cmp #$0694
 bcs ?request
 bit #$0001
 bne ?request
 lda.w <at>+2
 and #$2000
 asl
 eor.w <at>
 xba
 and #$00FF
 sta.w <at>+$1C
 stz.w <at>+$1D
 bra ?absent
?request:
 ldx.w #<at>
 jsl Request
?absent:
endmacro
First:
 stz $30
 stz $2E
 lda !Active
 beq .regular
 ldx $09C6
 bmi +
 jsl AssistSheet
+
 %poseSlot(!P2)
.regular
!slot = $0B3B
while !slot < $161B
 %poseSlot(!slot)
!slot #= !slot+$74
endwhile
 jml $82AAAD
Request:
 pea $E864
 jml $82AB5E
assert pc() < $C0D000

; The Rooftop interstitial uses $18 to wait for a scripted actor.
; When the partner landed the last hit during a grab the other
; hero could stay in $180 forever and the scene could not converge.
org $8189C7
 jsl RooftopWait
org $C0E800
RooftopWait:
 lda !Active
 beq .stock
 lda $0A0E
 cmp #$0006
 bne .stock
 lda !P2+$25
 cmp #$0180
 bne .partner
 lda.l $7FF058
 cmp #$0C97
 bcc .stock
 cmp #$161B
 bcs .stock
 tax
 lda $04,x
 cmp #$8048
 bne .stock
 lda $27,x
 and #$4400
 cmp #$4400
 bne .stock
 lda #$FFFF
 sta.l $7FF058
 sta.l $7FF05A
 bra .sync
.partner
 bit $E0
 bpl .stock
 ldy $1F3C
 bne .stock
 cmp #$0010
 beq .stock
 lda $0B60
 cmp #$0010
 bne .stock
.sync
 inc $1F3C
 lda #$0018
 sta !P2+$23
 lda #$0010
 sta !P2+$25
 lda #$0400
 sta !P2+$27
 lda $09A2
 sta !P2+8
 ; During the scripted wait, use the initiating hero's mark for both actors so
 ; the NPCs do not switch between two destinations.
 lda $0B41
 sta !P2+6
 lda $0B45
 sta !P2+$0A
.stock
 jml $85C264
assert pc() < $C0F000
; Shriek can repeat 0,1,2,0 on the roof when her targets change.
; A grounded Doppelganger then waits forever for her phase 3 signal.
; At phase 2 honor a pending request via the stock acknowledgement
; path, including its own script gate. Leave regular cycles alone.
org $84D5BB
 jsl RoofSignal
 nop
org $EFB300
RoofSignal:
 lda !Active
 beq .native
 lda $09B4
 bit #$2000
 beq .native
 lda $71,x
 and #$00FF
 cmp #$0002
 bne .return
 inc
.return
 rtl
.native
 lda $71,x
 and #$00FF
 rtl

; The stock $0950 dirty word and +02 bit $0800 belong to one swing.
; Each port releases its own targets when $81A115 changes action.
; P1 retains the native bits. P2 uses words next to the AI owner.
!Marks = $7FD002
org $81835F
 jsl AlreadyHit
 nop
org $818573
 jsl MarkHit
 nop #3
org $81A194
 jml ReleaseHits
 nop #2
org $8184CF
 jsl RecoverMoves

org $EFC600
AlreadyHit:
 lda !Context
 bne .partner
 lda #$0840
 bit $02,x
 rtl
.partner
 lda $02,x
 and #$0040
 ora.l !Marks,x
 rtl

MarkHit:
 lda !Context
 beq .native
 sta.l !Marks,x
 rtl
.native
 lda $02,x
 ora #$0800
 sta $02,x
 rtl

ReleaseHits:
 sta $1C54
 lda !Context
 beq +
 jmp .second
+
 lda !Active
 bne +
 jmp .single
+
!at = $0C97
while !at < $161B
 lda.w !at
 lsr
 bcc +
 bit.w !at+4
 bpl +
 lda #$0800
 trb.w !at+2
+
!at #= !at+$74
endwhile
 ldx #$161B
 jml $81A1B4
.single
 ldx #$0C97
 jml $81A19A
.second
 jsl ClearMarks
 ldx #$161B
 jml $81A1B4

ClearMarks:
 lda #$0000
!at = $0C97
while !at < $161B
 sta.l !Marks+!at
!at #= !at+$74
endwhile
 rtl

; A P2 survivor must carry any live strike into the native slot.
AdoptMarks:
!at = $0C97
while !at < $161B
 lda #$0800
 trb.w !at+2
 lda.l !Marks+!at
 beq +
 lda #$0800
 tsb.w !at+2
+
!at #= !at+$74
endwhile
 rtl

; $85CFC2 indexes the heroes' two adjacent sets of 21 attacks.
; Recover only this hero's stale moves on a hit. Keep the original
; +$33 step and $0100 cap, and leave $85CD69's damage math intact.
macro recover(start)
!i #= <start>
while !i < <start>+$2A
 lda.l $7E2120+!i
 cmp #$0100
 bcs +
 adc #$0033
 cmp #$0100
 bcc ?save!i
 lda #$0100
?save!i:
 sta.l $7E2120+!i
+
!i #= !i+2
endwhile
 ldx #$FFFE
 rtl
endmacro
RecoverMoves:
 lda !Active
 bne +
 jml $85CD9F
+
 lda $09A8
 bne +
 jmp .spider
+
 %recover($002A)
.spider
 %recover($0000)
assert pc() < $EFCE00
