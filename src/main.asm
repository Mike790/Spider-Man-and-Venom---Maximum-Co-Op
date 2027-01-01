!Paused = $7FF0DA
!Opening = $7FF0D8
!Badge = $7FF0D6
; Maximum Co-Op. US v1.0, unheadered FastROM, 16-bit A/X/Y, DBR=$80.
lorom
!Magic = $1E12
!Count = $1E14
!Hero = $1E16
!Route = $1E18
!Mode = $1E1A
!Cpu = $1E1E       ; bit 0 P2, bit 1 P1. Menu cursor until launch.
!LeadMemory = $7FF0C0
!RawOne = $7FF0D0
!CpuPad = $7FF0A8
!Target = $7FF0AA
!Range = $7FF0AC
!PrevX = $7FF0AE
!Blocked = $7FF0B0
!RunIn = $7FF0B2
!TurnDelay = $7FF0B4
!Heading = $7FF0B6
!Joy2 = $1E20
!Old2 = $1E22
!Active = $1E24
!Context = $1E26
!P2 = $1E40
!P1 = $0B3B

org $80FFD7
 db $0C

; NMI has already validated the low bits of JOY2.
org $82A910
 jsl SampleSecond
 nop #6

org $81A604
 jsl Setup

org $8181A0
 jml Players

; Include the extra actor in the existing DMA arbitration pass.
org $82AA93
 jml First

; Include the extra actor in the depth-sorted object list.
org $82BB4F
 jml Append

org $81AA61
 jml FilterActor
org $829A8E
 jml GroupFollow
org $82F331
 jsl Health
 nop #2

org $818128
 jsl InputOwner
org $82FCE3
 jsl ContinueGame
org $81815E
 jsl GameOver
org $8180B3
 jsl ResetPlayers
org $8182E3
 jsl Edges
org $C08000
ResetPlayers:
 jsr ClearPlayers
 jml $82E2B6

ClearPlayers:
 lda #$0000
 sta.l !Paused
 ldx #$0144
.loop
 stz $1E12,x
 dex
 dex
 bpl .loop
 jmp ClearSecondScore

ClearSecondScore:
 lda #$0000
 ldx #$000A
.loop
 sta.l $7FF026,x
 dex
 dex
 bpl .loop
 rts

InputOwner:
 lda $0A82
 bit #$0020
 bne .native
 lda !Magic
 cmp #$C0DE
 bne .native
 lda !Active
 beq .survivor
 lda !Cpu
 bit #$0002
 beq .native
 ; Keep Start available for pause. Never feed generated buttons
 ; back into the hardware edge detector.
 lda $A2
 and #$1000
 pha
 lda $0B00
 and #$1000
 pha
 jsl LeadInput
 pla
 ora $0B00
 sta $0B00
 pla
 ora $A2
 sta $A2
 bra .native
.survivor
 ; P1 controls a surviving CPU partner with the first pad.
 lda !Cpu
 bit #$0001
 bne .native
 lda $1E1C
 cmp #$0002
 bne .native
 lda !Joy2
 sta $A2
 lda !Old2
 sta $0B00
.native
 jml $85F45A

GameOver:
 stz !Active
 stz $1E3E
 stz $1E1C
 jml $82FB41

ContinueGame:
 jsr ClearSecondScore
 stz $1E1C
 stz $1E3E
 jml $85CBB7

SampleSecond:
 pha
 lda !Joy2
 sta !Old2
 pla
 sta !Joy2
 and $0B06
 sta $0B04
 ; Preserve even a short Start tap during a blank logo transition.
 lda $A2
 bit #$1000
 beq +
 lda.l !Opening
 cmp #$1701
 bne +
 inc
 sta.l !Opening
+
 jml TogglePads

Append:
 lda !Active
 beq .done
 lda !P2+2
 bit #$4000
 bne .done
 cpy #$0030
 bcs .done
 lda #!P2
 sta $1ABC,y
 iny
 iny
.done
 sty $1AEC
 lda #$FFFF
 jml $82BB55

; Block moves use physical WRAM, preserving the caller's data bank.
macro copy(src,dst,len)
 ldx.w #<src>&$ffff
 ldy.w #<dst>&$ffff
 lda.w #<len>-1
 mvn (<dst>)>>16,(<src>)>>16
endmacro

Setup:
 stz $1AA2
 lda #$0000
 sta.l $7FF0A0
 sta.l !RunIn
 sta.l !TurnDelay
 sta.l !Heading
 jsl ResetLead
 jsl ClearBreaks
 stz $1F3C
 stz $1F3E
 stz $1F44
 stz $1F4E
 stz $1F54
 stz $1F56
 stz $1F2E
 stz $1F3A
 stz !Active
 stz !Context
 stz $1E32
 stz $1E34
 lda !Magic
 cmp #$C0DE
 bne .story
 lda $0330
 bit #$8000
 bne .story
 lda $09A8
 sta !Route
 bra .game
.story
 jml $85CBCC
.game
 lda !Hero
 ldy $1E1C
 cpy #$0002
 bne +
 eor #$0002
+
 sta $09A8
 jsl $85CBCC
 ; The solo finale reserves a second stock of lives for tagging.
 ; Remove it before the P2 record is copied, including on continue.
 lda !Count
 beq .ready
 lda $0A0E
 cmp #$0032
 beq .final
 cmp #$0034
 bne .ready
.final
 stz $0992
 lda #$0000
 sta.l $7FF040
.ready
 lda #$0001
 sta $1F2E
 ldx #$001E
.colors
 lda.l $AAC772,x
 ldy $09A8
 beq +
 lda.l $AAC792,x
+
 sta $0450,x
 sta $0650,x
 dex
 dex
 bpl .colors
 lda $0A0E
 cmp #$000C
 beq .single
 lda $1E1C
 bne .single
 lda !Count
 bne .coop
.single
 rtl
.coop
 inc $1F2E
 jsl ClearMarks
 lda #$0000
 sta.l $7FF0A4
 sta.l !CpuPad
 sta.l !Target
 sta.l !PrevX
 sta.l !Blocked
 lda #$FFFF
 sta $19F3
 sta.l $7FF0A6
 jsl ReserveWeb
 phb
 %copy($7E0B3B,$7E1E40,$E8)
 ; Keep the second score across stage and secret-room setups.
 %copy($7E0952,$7FF000,$26)
 %copy($7E0984,$7FF032,$26)
 %copy($7E0094,$7FF058,$0A)
 plb
 lda #$0001
 sta !Active
 lda !P2+6
 clc
 adc #$0030
 sta !P2+6
 lda #$0A00
 sta !P2+$1F
 lda #$00A0
 sta !P2+$3F
 lda #$2401
 sta !P2
 lda !P2+4
 eor #$0002
 sta !P2+4
 lda $09A8
 eor #$0002
 sta.l $7FF056
 lda $5C
 sta.l $7FF064
 jsr PartnerColors
 lda #$0001
 sta.l !Badge
 rtl

; Script objects can overwrite OBJ palette 2 while the partner is
; parked. Restore both the live and fade-source copies on return.
PartnerColors:
 ldx #$001E
.pal
 lda.l $AAC792,x
 ldy !Hero
 beq +
 lda.l $AAC772,x
+
 sta $0490,x
 sta $0690,x
 dex
 dex
 bpl .pal
 rts

Players:
 ; The native early pass handles P1 links and script actors. When
 ; neither exists, preserve its final iterator without walking slots.
 lda !Active
 beq .singleEarly
 jsr WebAudit
 lda $94
 and $099C
 bpl .early
 lda $0B3F
!slot = $0BAF
while !slot < $161B
 ora.w !slot+4
!slot #= !slot+$74
endwhile
 bit #$1000
 bne .early
 lda #$0018
 sta $9A
 ldx #$161B
 bra .start
.early
 jsr FastEarly
 bra .start
.singleEarly
 jsl EarlyPass
.start
 jsr ScriptGate
 lda !Active
 beq .solo
 jsr Enter
 lda.l !RunIn
 cmp #$0013
 bne +
 lda #$0028
 jsl $81A0DF
+
 jsr SecondWeb
 jsr LinkedEnemy
 jsl $8181DA
 jsr LockTarget
 lda #$0002
 sta $1E34
 jsr ObjectPass
 jsr Leave
 lda #$0001
 sta $1E34
.solo
 jsl $8181DA
 lda !Active
 beq .one
 jsr ObjectPass
 bra .post
.one
 jsl $81AA03
.post
 jsr Survivor
 stz $1E34
 jml $8181A9

EarlyPass:
 pea $81DC
 jml $81AA32

Enter:
 inc !Context
 lda $A2
 sta $1E28
 lda $0B00
 sta $1E2A
 lda $0B02
 sta $1E2C
 lda $5C
 sta $1E2E
 lda $A4
 sta $1E30
 lda $0AFE
 pha
 lda $1E32
 sta $0AFE
 pla
 sta $1E36
 lda.l !RunIn
 beq .normalPad
 dec
 sta.l !RunIn
 cmp #$0012
 beq .releaseTap
 lda #$0100
 bra .auto
.releaseTap
 lda #$0000
.auto
 sta $A2
 sta $0B02
 lda.l !CpuPad
 sta $0B00
 lda $A2
 sta.l !CpuPad
 bra .decode
.normalPad
 lda !Cpu
 lsr
 bcc .pads
 jsl PartnerInput
 bra .decode
.pads
 lda !Joy2
 and #$DFFF
 sta $A2
 sta $0B02
 lda !Old2
 sta $0B00
.decode
 jsl $85F45A
 lda.l $7FF064
 sta $5C
 jmp Exchange

Leave:
 jsr Exchange
 lda $5C
 sta.l $7FF064
 lda $1E2E
 sta $5C
 lda $0AFE
 sta $1E32
 lda $1E36
 sta $0AFE
 lda $1E30
 sta $A4
 lda $1E28
 sta $A2
 lda $1E2A
 sta $0B00
 lda $1E2C
 sta $0B02
 stz !Context
 rts

Health:
 lda $0AA0
 sta $0B7C
 ldx !Active
 beq .done
 ldx $1E3E
 beq +
 ; A scripted knockout can exit through $819925 before the normal
 ; refill at $81992D. Use the same zero-HP fallback as port 2.
 cmp #$0000
 bne .second
 ldx $0990
 beq .second
 lda $19CD
 sta $0B7C
.second
 lda $1E3C
 sta.l $7FF03E
 lda $1E3A
 bne +
 lda $19CD
+
 sta !P2+$41
.done
 rtl

; When one player has exhausted their lives, retain the survivor in
; the primary engine slot. Port assignment remains fixed across stages.
Survivor:
 lda !Active
 beq .done
 lda $0990
 bne .check2
 lda.l $7FF03E
 beq .both
 jsr Exchange
 jsl AdoptMarks
 lda.l $7FF0A0
 sta $1AA2
 lda #$0002
 sta $1E1C
 lda #$0600
 sta $0B5A
 lda #$0060
 sta $0B7A
 stz $0B55
 ; On handoff the surviving port uses the primary HUD and graphics.
 lda $0B3B
 and #$F1FF
 sta $0B3B
 ldx #$001E
.recolor
 lda $0490,x
 sta $0450,x
 sta $0650,x
 dex
 dex
 bpl .recolor
 lda #$0004
 tsb $9E
 lda $1E32
 sta $0AFE
 bra .remove
.check2
 lda.l $7FF03E
 bne .done
 lda #$0001
 sta $1E1C
.remove
 jsl SurvivorHUD
 lda #$0002
 sta $1F2E
 stz $1E3E
 lda #$8000
 trb $0A10
 lda #$F000
 tsb $A6
 lda #!P1
 sta $1A1E
.done
 rts
.both
 lda #$8000
 tsb $0A10
 rts

; The native enemy dispatcher consumes absolute player addresses.
; Assign each enemy once before either pass. Index by object pointer.
; During this pass P2 occupies $0B3B and P1 is parked at $1E40.
FilterActor:
 lda $1E34
 beq .pass
 cpx #$0C97
 bcc .aux
 cmp.l $7FD000,x
 bne .skip
.pass
 stx $98
 lda $04,x
 jml $81AA65
.aux
 cmp #$0001
 beq .pass
.skip
 jml $81AA8F

; Feed a bounded group velocity into the game's eight-sample filter.
GroupFollow:
 lda !Active
 beq .old
 cpx #!P1
 beq .duo
.old
 lda $0C,x
 clc
 adc $10,x
 jml $829A93
.duo
 lda !P2+6
 clc
 adc !P2+10
 sec
 sbc #$0100
 sec
 sbc $4E
 sta $29
 lda $0B41
 clc
 adc $0B45
 sec
 sbc #$0100
 sec
 sbc $4E
 cmp $29
 bpl +
 ldy $29
 sta $29
 tya
+
 ; Use signed screen coordinates, including negative X after a swing.
 ; On Climb track fast lateral movement before the pair reaches the edge.
 ldy $0A0E
 cpy #$001A
 bne +
 jmp LabFollow
+
 cpy #$0004
 bne .plain
 cmp #$00D0
 bmi .checkLeft
 ldy $29
 cpy #$0030
 bmi .plain
 lda #$0004
 bra .apply
.checkLeft
 ldy $29
 cpy #$0030
 bpl .plain
 lda #$FFFC
 bra .apply
.plain
 ; Signed coordinates. Keep the trailing hero inside either edge.
 tay
 cmp #$00E0
 bpl .right
 lda $29
 cmp #$0020
 bmi .left
 tya
 clc
 adc $29
 cmp #$0110
 bpl .right
 cmp #$00F0
 bmi .left
 bra .stop
.right
 lda $29
 cmp #$0020
 bmi .stop
 ; Match the signed stride, including running jumps. The action
 ; codes for left and right strides differ ($30 and $38).
 lda #$0004
 cmp !P1+12
 bne .walkRight
 cmp !P2+12
 beq .apply
.walkRight
 lda #$0002
 bra .apply
.left
 cpy #$00E0
 bpl .stop
 lda #$FFFC
 cmp !P1+12
 bne .walkLeft
 cmp !P2+12
 beq .apply
.walkLeft
 lda #$FFFE
 bra .apply
.stop
 lda #$0000
.apply
 sta $1A24
 stz $29
 jml $829B18


; The stock sequencer supplies synthetic input during scripted scenes.
; Temporarily park the extra actor until control returns to the pads.
ScriptGate:
 lda $0A82
 bit #$0020
 beq .release
 ; HQ's input stream ends with FFFF, leaving its countdown at
 ; zero instead of negative. Release after its final right run.
 lda $0A0E
 cmp #$0018
 bne .park
 lda $1F3A
 beq .park
 lda $1CFA
 cmp #$DC0A
 bne .park
 lda $1CF6
 bne .park
 lda #$0020
 trb $0A82
 lda $4E
 clc
 adc #$0020
 sta !P2+6
 lda $0B43
 sta !P2+8
 lda $0B45
 sta !P2+10
 lda #$FFFF
 sta !P2+$43
 lda #$0014
 sta.l !RunIn
 lda $09A8
 ora #$2000
 sta $0B3F
 eor #$0002
 sta !P2+4
 bra .release
.park
 lda !Active
 beq .done
 sta $1F3A
 jsl ParkHUD
 rts
.release
 lda $1F3A
 beq .done
 sta !Active
 stz $1F3A
 jsr PartnerColors
 lda #$0001
 sta.l !Badge
 lda #$0004
 tsb $9E
 lda $0A0E
 cmp #$0032
 bne +
 jsr FinalTypes
+
 lda #$0002
 sta $1F2E
 ; Dropping into the solo HUD invalidates both portrait caches.
 ; Reload the assist icon too. Its solo palette now belongs to P2.
 stz $1F44
 stz $1F4E
 stz $1F54
 stz $1F56
 lda #$F000
 ldx $0B0E
 bmi +
 ora #$0200
+
 tsb $A6
.done
 rts

; Limit the leader's walking step only if it would take the actor
; past the viewport while their partner is at the opposite edge.
Edges:
 lda !Active
 beq .return
 jsr CatchWall
 lda $0A0E
 cmp #$0036
 bcs .return
 lda $0B60
 cmp #$0050
 bcs .return
 lda $0B41
 clc
 adc $0B45
 sec
 sbc #$0100
 sec
 sbc $4E
 cmp #$00E6
 bmi .left
 lda $0B47
 bmi .return
 lda !P2+6
 clc
 adc !P2+10
 sec
 sbc #$0100
 sec
 sbc $4E
 cmp #$0028
 bpl .return
 stz $0B47
 bra .return
.left
 cmp #$0018
 bpl .return
 lda $0B47
 bpl .return
 stz $0B47
.return
 lda $0B41
 clc
 rtl

; Unrolled at assembly time. Two exchanges per update replace twelve
; MVN transfers and the intermediate full actor copies.
assert pc() < $C08700
org $C0B000
Exchange:
!i = 0
while !i < $74
 ; Most of the link, timer and motion fields are identical during
 ; combat. Compare before writing these, never assume a field is idle.
if !i >= $0044 || ((!i-$002E)&$FFFF) < 10 || ((!i-8)&$FFFF) < 16
 lda.w !P1+!i
 cmp.w !P2+!i
 beq +
 ldx.w !P2+!i
 sta.w !P2+!i
 stx.w !P1+!i
+
else
 ldx.w !P1+!i
 lda.w !P2+!i
 stx.w !P2+!i
 sta.w !P1+!i
endif
!i #= !i+2
endwhile
; Skip the idle $2004 overlay exchange. Any requested or resident
; pose on either side still forces the full auxiliary exchange.
 lda $0BB3
 cmp #$2004
 bne .aux
 lda $0BC7
 ora $0BC9
 ora !P2+$74+$18
 ora !P2+$74+$1A
 bne .aux
 jmp .skip
.aux
!i = $74
while !i < $E8
 ldx.w !P1+!i
 lda.w !P2+!i
 stx.w !P2+!i
 sta.w !P1+!i
!i #= !i+2
endwhile
.skip
macro swapAux(addr,far,n)
!i = 0
while !i < <n>
!check #= 0
if <addr> == $0952
 if !i < $10 || ((!i-$30)&$FFFF) < 30 || ((!i-$24)&$FFFF) < 6
  !check #= 1
 endif
endif
if !check == 1
 lda.l <far>+!i
 cmp.w <addr>+!i
 beq +
 ldx.w <addr>+!i
 sta.w <addr>+!i
 txa
 sta.l <far>+!i
+
else
 ldx.w <addr>+!i
 lda.l <far>+!i
 sta.w <addr>+!i
 txa
 sta.l <far>+!i
endif
!i #= !i+2
endwhile
endmacro
 %swapAux($0952,$7FF000,$58)
 %swapAux($0094,$7FF058,$0A)
 %swapAux($0950,$7FF0A4,$02)
 %swapAux($19F3,$7FF0A6,$02)
 rts

assert pc() < $C0C000
incsrc "partner.asm"
incsrc "menu.asm"
incsrc "campaign.asm"
incsrc "draw.asm"
incsrc "web.asm"
incsrc "climb.asm"
incsrc "links.asm"
incsrc "combat.asm"
incsrc "effects.asm"
incsrc "speed.asm"
incsrc "hud.asm"
incsrc "assist.asm"
incsrc "roof.asm"
incsrc "finale.asm"
incsrc "pickups.asm"
; Venom has an unused Chase entry. Initialize the same wall grip as
; Spider-Man and let the actor's own animation tables drive the swing.
org $84C375
 dw $D3AE
