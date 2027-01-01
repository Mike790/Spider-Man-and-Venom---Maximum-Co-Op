; One AI intent per gameplay update. During Assign the CPU occupies
; the primary actor slot. Reuse the measured X + 2*depth distance,
; ignoring projectiles, dead actors and hidden/script-only helpers.
org $C0E100
MaybeTarget:
 pha
 lda !Cpu
 beq +
 pla
 sta $2D
 jsr ConsiderTarget
 lda $2D
 rts
+
 pla
 rts
ConsiderTarget:
 lda $A0
 and #$0003
 bne .return
 lda $04,x
 cmp #$8034
 bcc .return
 cmp #$816C
 bcs .return
 cmp #$807A
 bcc +
 cmp #$8084
 bcc .return
+
 ; Zero HP can still be an attacking actor. Match $818354's
 ; signed health check and use the defeat flag to drop a KO.
 lda $41,x
 bmi .return
 lda $27,x
 bit #$4000
 bne .return
 lda $02,x
 bit #$4000
 bne .return
 lda !Cpu
 lsr
 bcc .lead
 lda $2B
 cmp.l !Range
 bcs .lead
 sta.l !Range
 txa
 sta.l !Target
.lead
 lda !Cpu
 bit #$0002
 beq .return
 lda $2D
 bra ConsiderLeadTarget
.return
 rts
ConsiderLeadTarget:
 ; A is the already computed distance from the real P1.
 cmp.l !LeadMemory+4
 bcs .return
 sta.l !LeadMemory+4
 txa
 sta.l !LeadMemory+2
.return
 rts
assert pc() < $C0E800

; Expand once per port so wall traversal, combat timing and target
; validation stay identical. Each port owns its input and turn history.
macro brain(self,lead,keys,mem)
 jsr ?Decide
 ; Limit reversals during melee, including a change of target.
 ; Never synthesize a turn while stopped or on the wall route.
 ldx $0A0E
 cpx #$0004
 beq ?send
 sta $2D
 lda.l <mem>+12
 beq +
 dec
 sta.l <mem>+12
+
 lda $2D
 and #$0300
 beq ?emit
 cmp.l <mem>+14
 beq ?emit
 ldx <self>+$25
 cpx #$00E8
 bcs ?emit
 tay
 lda.l <mem>+12
 beq ?turn
 lda #$0300
 trb $2D
 bra ?emit
?turn:
 tya
 sta.l <mem>+14
 lda #$000A
 sta.l <mem>+12
?emit:
 lda $2D
?send:
 sta $A2
 sta $0B02
 lda.l <mem>+0
 sta $0B00
 lda $A2
 sta.l <mem>+0
 rtl

?WallRoute:
 ; Hold Up after an independent lightning strike. If grounded
 ; below a climbing leader, jump back onto the wall.
 lda <self>+$25
 cmp #$00C0
 beq ?up
 cmp #$0050
 bcs ?copy
 lda <lead>+$25
 sec
 sbc #$00E8
 cmp #$0038
 bcs ?copy
 lda.l <mem>+0
 bmi ?up
 lda #$8800
 rts
?up:
 lda #$0800
 rts
?copy:
 lda <keys>
 and #$CF40
 rts

?Decide:
 lda $0A10
 bne ?idle
 lda <self>+$41
 beq ?idle
 bmi ?idle
 lda $0A0E
 cmp #$0004
 beq ?WallRoute
 ; One attack press per eight ticks. Hold the previous pad
 ; between decisions while locked on. Traversal stays full rate.
 lda $A0
 lsr
 bcc +
 lda.l <mem>+2
 beq +
 lda.l <mem>+0
 rts
+
 lda <lead>+$25
 sec
 sbc #$00E8
 cmp #$0038
 bcc ?traverse
 lda <self>+$25
 cmp #$00E8
 bcc ?free
 cmp #$0120
 bcc ?traverse
 cmp #$0188
 bcs ?free
 ; Punch out of a hold, or finish a grab even when the target
 ; has been excluded from the ordinary AI scan.
 lda $A0
 and #$0004
 beq ?idle
 lda #$4000
 rts
?idle:
 lda #$0000
 rts
?traverse:
 ; Copy only traversal inputs from the other controller.
 lda <keys>
 and #$CF40
 rts

?free:
 lda <self>+6
 clc
 adc <self>+10
 sta $29
 lda <lead>+6
 clc
 adc <lead>+10
 sec
 sbc $29
 sta $2B
 clc
 adc #$0090
 cmp #$0121
 bcs ?follow
 lda.l <mem>+2
 cmp #$0C97
 bcc ?follow
 cmp #$161B
 bcs ?follow
 tax
 ; Candidates refresh every fourth tick. Recheck before following.
 lda $00,x
 lsr
 bcc ?follow
 lda $04,x
 cmp #$8034
 bcc ?follow
 cmp #$816C
 bcs ?follow
 cmp #$807A
 bcc +
 cmp #$8084
 bcc ?follow
+
 lda $41,x
 bmi ?follow
 lda $27,x
 bit #$4000
 bne ?follow
 lda $06,x
 clc
 adc $0A,x
 sec
 sbc $4E
 ; Both X sums include the $100 depth bias. Do not chase a spawn
 ; off the camera or try to walk through a blocked scrolling edge.
 cmp #$00F8
 bcc ?follow
 cmp #$0209
 bcs ?follow
 clc
 adc $4E
 sec
 sbc $29
 jmp ?Fight
?follow:
 ; Stay beside the leader. Mirror movement inside a small formation,
 ; close a gap outside it, and always follow manual jump/swing inputs.
 lda <keys>
 and #$8F40
 sta $2D
 lda $2B
 clc
 adc #$002C
 cmp #$0059
 bcc ?lane
 lda $2D
 and #$FCFF
 ora #$0100
 bit $2B
 bpl +
 eor #$0300
+
 sta $2D
?lane:
 lda <lead>+10
 sec
 sbc <self>+10
 tay
 clc
 adc #$000C
 cmp #$0019
 bcc +
 lda $2D
 and #$F3FF
 ora #$0400
 cpy #$8000
 bcc ?set
 eor #$0C00
?set:
 sta $2D
+
 jmp ?Steer

?Fight:
 ; Signed horizontal delta in A, live actor in X. Face first,
 ; then keep a small striking distance for the rest of the string.
 ldy #$0100
 cmp #$8000
 bcc +
 ldy #$0200
 eor #$FFFF
 inc
+
 sta $2B
 sty $2D
 cmp #$002B
 bcs ?flane
 tya
 asl #5
 eor <self>
 bit #$4000
 bne ?flane
 stz $2D
?flane:
 ldy #$0400
 lda $0A,x
 sec
 sbc <self>+10
 bpl +
 ldy #$0800
 eor #$FFFF
 inc
+
 cmp #$0007
 bcc ?strike
 pha
 tya
 tsb $2D
 pla
 cmp #$0010
 bcs ?Steer
?strike:
 lda $2B
 cmp #$0036
 bcs ?Steer
 lda <self>+8
 sec
 sbc $08,x
 cmp #$0030
 bmi ?punch
 lda $A0
 and #$003C
 bne ?punch
 lda #$8000
 tsb $2D
?punch:
 lda $A0
 and #$0004
 beq ?Steer
 lda #$4000
 tsb $2D

?Steer:
 ; Jump over a persistent obstacle. Count only motion attempts
 ; on foot, never interrupt a combo, cutscene or grapple.
 lda $29
 cmp.l <mem>+6
 sta.l <mem>+6
 bne ?reset
 lda $2D
 bit #$0300
 beq ?reset
 lda $2B
 clc
 adc #$0020
 cmp #$0041
 bcc ?reset
 lda <self>+$25
 cmp #$0050
 bcs ?reset
 lda.l <mem>+8
 inc
 cmp #$0018
 bcc ?keep
 lda #$8000
 tsb $2D
?reset:
 lda #$0000
?keep:
 sta.l <mem>+8
 lda $2D
 rts
endmacro
org $EFD600
PartnerInput:
 %brain(!P2,!P1,$1E28,!CpuPad)
assert pc() < $EFDA00
org $C0E300
LeadInput:
 %brain(!P1,!P2,!Joy2,!LeadMemory)
assert pc() < $C0E800

; NMI sees actual joypad reads before either CPU injects its intent.
; Use the previous physical P1 sample during computer control. Only
; toggle a live pair. Preserve the selection across scripted parking.
org $C0E200
TogglePads:
 lda.l !RawOne
 tax
 lda $A2
 sta.l !RawOne
 lda.l !Paused
 beq .play
 ; The physical sample is valid even in solo or while P1 is automated.
 lda $A2
 and #$4030
 cmp #$4030
 bne .play
 lda #$FFFF
 sta.l !Paused
 brl .done
.play
 lda !Active
 beq .inactive
 lda $0A82
 bit #$0020
 bne .inactive
 lda $0A10
 beq .valid
.inactive
 lda $A2
 rtl
.valid
 txa
 and #$DFFF
 sta $0B00
 txa
 eor $A2
 and $A2
 bit #$2000
 beq .second
 lda.l !Paused
 beq .lead
 lda #$2000
 trb $A2
 bra .partner
.lead
 lda !Cpu
 eor #$0002
 sta !Cpu
 ; CPU letters stay resident alongside the rounded bar ends.
 jsl ResetLead
.second
 lda #$2000
 trb $A2
 lda !Joy2
 eor !Old2
 and !Joy2
 bit #$2000
 beq .done
.partner
 lda !Cpu
 eor #$0001
 sta !Cpu
 lda #$0000
 sta.l !Target
 sta.l !CpuPad
 sta.l !Blocked
 sta.l !PrevX
 sta.l !TurnDelay
 sta.l !Heading
 lda.l !Paused
 beq .done
 jsl DrawBadges
 lda #$FFFF
 sta $0ACC
.done
 lda $A2
 rtl
ResetLead:
 lda #$0000
 sta.l !LeadMemory
 sta.l !LeadMemory+2
 sta.l !LeadMemory+6
 sta.l !LeadMemory+8
 sta.l !LeadMemory+12
 sta.l !LeadMemory+14
 rtl
assert pc() < $C0E300

; Stay on the native pause transition. The NMI latches reset, but
; only the main thread discards the pause stack and starts setup.
org $81A7FD
 jsl BeginPause
 nop #2
org $81A844
 jsl Status
org $81A8C9
 jsl PauseHeight
org $81A8D2
 jml PauseSlide
 nop
org $81A88A
 jml PauseWait
org $81A995
 jml PausePose
 nop
PauseNative:
org $81A9B2
PauseReturn:
org $C0F800
PausePose:
 lda !Active
 bne .duo
 lda #$0058
 sta $62
 jml PauseNative
.duo
 ; The last reverse tick must clear the entire 24-pixel sign.
 ; Requeue a live P1 panel only after its tiles are no longer
 ; visible. The target macro waits for the queued upload.
 lda $68
 bne .draw
 lda $1F44
 beq .off
 lda $1F46
 bmi .off
 lda #$FFFF
 sta $1F48
 lda #$0001
 tsb $1F54
.off
 lda #$FFF8
 sta $68
.draw
 ; Use the hidden target panels (slots 30-35) for the letters.
 ; Slots 36-39 still belong to the two live CPU indicators.
 lda $68
 sec
 sbc #$0010
 and #$00FF
 xba
 ora #$005C
 ldx #$33E0
!n = 0
while !n < 5
 sta.w $0174+(!n*4)
 stx.w $0176+(!n*4)
 clc
 adc #$0010
 inx
 inx
!n #= !n+1
endwhile
 ; Eight small pieces, including the native two-pixel gap
 ; between the first and second. Use slot 35 and slots 40-46.
 lda $68
 and #$00FF
 xba
 ora #$0063
 sta $0188
 ldx #$3242
 stx $018A
 clc
 adc #$000A
!n = 0
while !n < 7
 sta.w $019C+(!n*4)
 if !n == 3
  ldx #$3252
 else
  inx
 endif
 stx.w $019E+(!n*4)
 clc
 adc #$0008
!n #= !n+1
endwhile
 ; Reassert size bits on every step, including reverse ticks
 ; after PauseWait clears the flag. Start world OAM at slot 47.
 lda #$A200
 sta $0302
 lda #$002A
 sta $0304
 stz $0306
 lda #$00BC
 sta $70
 lda #$002F
 sta $72
 jml PauseReturn
assert pc() < $C0F900
org $C0EB00
BeginPause:
 lda #$0001
 sta.l !Paused
 lda #$00E0
 sta $1A6A
 rtl
PauseHeight:
 ; The animated PAUSE starts at -32 and lands at +24. Offset the
 ; drawing only so the game clock and the original endpoints agree.
 lda $04,s
 sta $68
 lda !Active
 beq +
 lda $68
 clc
 adc #$0020
 sta $68
+
 rtl
PauseSlide:
 ; The native helper slide would move a score digit and a target.
 lda !Active
 bne .skip
 bit $0B0E
 bmi .skip
 jml $81A8D7
.skip
 jml $81A90B
PauseWait:
 lda.l !Paused
 bmi .reset
 lda #$1000
 bit $A2
 bne PauseWait
.wait
 lda.l !Paused
 bmi .reset
 lda #$1000
 bit $A2
 beq .wait
 bit $0B00
 bne .wait
 lda #$0000
 sta.l !Paused
 jml $81A89A
.reset
 rep #$30
 lda #$1E11
 tcs
 jsr ClearPlayers
 stz $09A8
 stz $0A10
 stz $0A82
 stz $0ACA
 stz $0AEC
 stz $0ACC
 stz $1F54
 lda #$0000
 sta.l !Badge
 ldy #$0934
 jsl $85F6B3
 jml $8180B7
assert pc() < $C0EC00
