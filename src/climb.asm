; On Climb, Up brakes horizontal knockback while either hero is
; stunned. On descent the native wall test must succeed before a
; re-grip. This also covers simultaneous hits, with full HP damage.
org $C08B00
CatchWall:
 lda $0B60
 cmp #$00C0
 bne .done
 lda $0A0E
 cmp #$0004
 bne .done
 lda $A2
 bit #$0800
 beq .done
 lda $0B7C
 beq .done
 bmi .done
 lda $0B45
 cmp #$0100
 bne .done
 stz $0B47
 lda $0B49
 bmi .done
 beq .done
 phx
 phy
 jsl WallTest
 bcs .exit
 lda #$00E8
 jsl $81A0DF
 stz $0B47
 stz $0B49
 stz $0B4B
.exit
 ply
 plx
.done
 rts
WallTest:
 pea $81DC
 jml $818DB5
assert pc() < $C09000

; The Alleyway landing waits for a specific standing pose.
; Keep the original delay, but use the active hero's own animation.
org $818833
 jsl AlleyLanding
 nop #2
org $818852
 jml AlleyReady
org $C08C00
AlleyLanding:
 lda #$00A8
 ldy $09A8
 beq .ready
 lda #$0150
.ready
 sta $0B53
 rtl
AlleyReady:
 lda $0B53
 ldy $09A8
 beq .spider
 cmp #$014A
 bra .check
.spider
 cmp #$0060
.check
 jml $818858

; On Climb the native respawn waits for both scroll flags in $1A44.
; A latched partner can keep the horizontal bit set indefinitely.
; Re-enter on the wall only at a verified live partner's grip.
org $81887D
 jml Respawn
 nop
org $C08C40
Respawn:
 lda !Active
 beq .stock
 lda $0A0E
 cmp #$0004
 bne .stock
 lda !P2+$25
 cmp #$00F0
 beq .wall
 cmp #$00F8
 beq .wall
 ; If both are down or already back on the street, allow the
 ; falling entrance as soon as the spawn point is in view.
 lda $09A2
 sec
 sbc $54
 cmp #$00E0
 bcs .stock
 stz $1A44
 bra .enter
.wall
 lda !P2+$41
 beq .stock
 bmi .stock
 lda !P2+10
 cmp #$0100
 bne .stock
 sta $0B45
 lda !P2+6
 sta $0B41
 lda !P2+8
 sta $0B43
 stz $0B47
 stz $0B49
 stz $0B4B
 stz $0B3D
 stz $1A44
 lda #$0078
 sta $0996
 lda #$00E8
 jml $81A0D5
.stock
 lda $1A44
 bne .wait
.enter
 jml $818882
.wait
 jml $8188B2
assert pc() < $C09000

; The native roof trigger only checks $0B3B. Apply the same state
; and height test to the second player. The exit script drives the
; primary actor upward, so stage it at the successful climber's grip.
org $81FD78
 jml RoofTrigger
org $C0F700
RoofTrigger:
 lda $0B60
 cmp #$00E8
 bcc .partner
 cmp #$0120
 bcs .partner
 lda $0B43
 cmp #$0170
 bcc .exit
.partner
 lda !Active
 beq .done
 lda $0A0E
 cmp #$0004
 bne .done
 lda $1C58
 bmi .done
 lda !P2+$25
 cmp #$00E8
 bcc .done
 cmp #$0120
 bcs .done
 lda !P2+8
 cmp #$0170
 bcs .done
 lda $0B7C
 beq .done
 bmi .done
 lda !P2+$41
 beq .done
 bmi .done
 lda !P2+6
 sta $0B41
 lda !P2+8
 sta $0B43
 lda !P2+10
 sta $0B45
 stz $0B47
 stz $0B49
 stz $0B4B
.exit
 jml $81CB80
.done
 jml $81FD90
assert pc() < $C0F800
; $819A7B tests the last movement result before deciding whether
; to suppress Up. The grounded partner's $000C used to restart the
; climber's stride every other update. Keep one result per actor.
org $82A1EF
 jsl SaveWallContact
 nop #2
org $819A78
 jsl TestWallContact
 nop #2
org $EFB400
SaveWallContact:
 lda !Context
 bne .second
 lda $19FC
 sta $1AA2
 rtl
.second
 lda $19FC
 sta.l $7FF0A0
 rtl
TestWallContact:
 lda !Context
 bne .second
 lda #$0008
 bit $1AA2
 rtl
.second
 lda.l $7FF0A0
 and #$0008
 rtl
assert pc() < $EFB450

; The common fallen entrance ($83:D390) and wall exit ($83:D63D)
; explicitly name Spider-Man frames. Preserve the script's timing,
; including motion deltas and waits, and use the current actor's art.
org $81A037
 jsl ScriptPose
 nop
org $818967
 jsl Prone
 nop #2
org $C08800
ScriptPose:
 cmp #$00F2
 bcs .store
 phx
 ldx $09A8
 beq .pop
 cmp #$00A8
 beq .down
 cmp #$0066
 beq .rise
 cmp #$0002
 bcc .pop
 cmp #$0008
 bcs .pop
 ; The four wall steps alternate 4,2,4,6.
 clc
 adc #$00F0
 bra .pop
.down
 lda #$018E
 bra .pop
.rise
 lda #$0150
.pop
 plx
.store
 sta $0B53
 iny
 iny
 rtl
Prone:
 lda #$00A8
 ldy $09A8
 beq +
 lda #$018E
+
 sta $0B53
 rtl
assert pc() < $C08900
