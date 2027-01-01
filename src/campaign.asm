; Campaign state and HUD.
; Route into each secret room once on clearing its host in All Stages.
; Native secret entries remain available. Returning from an automatic
; room restores the completed host before the vanilla exit routine.
org $818151
 jml Cleared
 nop #2
org $C0AA00
Cleared:
 lda $0A0E
 sta $0A8A
 ; A menu bonus also supplies a completed host, even in Standard or Original.
 cmp #$0036
 bcc +
 ldx $1F32
 bne .bonus
+
 lda !Magic
 cmp #$C0DE
 bne .finish
 lda !Mode
 beq .finish
 lda $0A0E
 cmp #$0036
 bcc .scan
.bonus
 cmp #$0042
 bcs .finish
 sec
 sbc #$0036
 tax
 lda.l .bits,x
 tsb $1F30
 lda $1F32
 beq .finish
 sta $0A0E
 sta $0A8A
 stz $1F32
 lda $1F34
 sta $0A8C
 lda $1F36
 sta $0A12
 lda $1F38
 sta !Route
 lda !Mode
 beq .finish
.scan
 ldx #$000A
.loop
 lda.l .hosts,x
 cmp $0A0E
 bne .next
 lda.l .bits,x
 bit $1F30
 beq .enter
.next
 dex
 dex
 bpl .loop
.finish
 jml $818157
.enter
 lda $0A0E
 sta $1F32
 lda $0A8C
 sta $1F34
 lda $0A12
 sta $1F36
 lda !Route
 sta $1F38
 txa
 ora #$2000
 sta $0A10
 jml $81816A
.bits
 dw $0001,$0002,$0004,$0008,$0010,$0020
.hosts
 dw $001A,$0010,$0004,$0022,$0026,$0022

org $829BE6
 jml ClimbCamera
 nop #2
org $8182ED
 jml WallStep
org $C0A800
WallStep:
 lda !Active
 beq .normal
 lda $0A0E
 cmp #$0004
 bne .normal
 lda $0B60
 cmp #$00F0
 bcc .normal
 cmp #$0110
 bcs .normal
 lda $0B49
 bpl .normal
 lda !P2+8
 sec
 sbc $0B43
 cmp #$006C
 bmi .normal
 jml $8182F7
.normal
 lda $0B43
 clc
 jml $8182F1

ClimbCamera:
 lda !Active
 beq .stock
 cpx #!P1
 bne .stock
 lda $0A0E
 cmp #$0004
 bne .stock
 lda !P2+8
 clc
 adc !P2+10
 sec
 sbc #$0100
 sec
 sbc $54
 sta $29
 lda $0B43
 clc
 adc $0B45
 sec
 sbc #$0100
 sec
 sbc $54
 cmp $29
 bpl +
 ldy $29
 sta $29
 tya
+
 cmp #$00CB
 bpl .down
 cmp #$00BD
 bpl .hold
 clc
 adc $29
 cmp #$0118
 bpl .lower
 cmp #$00F8
 bpl .hold
 lda #$FFFD
 bra .apply
.lower
 lda $29
 cmp #$0046
 bmi .hold
.down
 lda #$0003
 bra .apply
.hold
 lda #$0000
.apply
 jml $829C3E
.stock
 lda $1A26
 clc
 adc $29
 jml $829BEC

org $82E879
 jml ExitStage
org $82EC64
 jml Campaign
org $82AEA1
 jsl NextStage
 nop
org $82BD36
 jml Reserve
org $82BD09
 jsl Status
org $C0A000
ExitStage:
 lda !Magic
 cmp #$C0DE
 bne .resume
 lda !Route
 sta $09A8
 lda !Active
 ora $1F3A
 beq .resume
 lda !P2+$41
 sta $1E3A
 lda.l $7FF03E
 sta $1E3C
 lda #$FFFF
 sta $1E3E
 stz !Active
 stz $1F3A
.resume
 ; use an existing JSR/RTL gateway in bank $82
 pea $E864
 jml $82E87D

; $82EC64 normally reads the word at $84:C1FD + current stage.
Campaign:
 lda $0A0E
 clc
 adc #$C1FD
 tay
 lda [$82],y
 pha
 lda !Magic
 cmp #$C0DE
 bne .vanilla
 lda !Mode
 beq .vanilla
 lda $0A0E
 cmp #$000C
 beq .spider
 cmp #$0014
 beq .spider
 cmp #$0022
 bne .vanilla
.spider
 pla
 stz $09A8
 jml $82EC7E
.vanilla
 pla
 bit #$4000
 jml $82EC6A

NextStage:
 lda [$28],y
 sta $0A8C
 lda !Magic
 cmp #$C0DE
 bne .end
 lda !Mode
 beq .end
 lda $0A0E
 cmp #$000E
 bne +
 lda #$0010
 sta $0A8C
+
 cmp #$002C
 bne .end
 lda #$002A
 sta $0A8C
.end
 rtl

!HudPads = $7FF0DC
; Give unused CPU label slots to the world. Snapshot the mask so
; a Select edge in a long frame cannot change the layout mid-draw.
; Native scenes and the live pause overlay retain their 40 slots.
Reserve:
 lda #$00A0
 ldy #$0028
 ldx !Active
 beq .commit
 stz $0304
 lda.l !Paused
 bne .full
 ; In the last Alleyway arena the two assist slots often sit
 ; empty. Freeze the choice before the first world sprite.
 lda $0A0E
 cmp #$0008
 bne .normal
 lda $1C56
 cmp #$0073
 bne .normal
 lda $0B0E
 bpl .normal
 lda.l $7FAC54
 cmp #$E000
 bcc .normal
 lda !Cpu
 ora #$8000
 sta.l !HudPads
 ldy #$0022
 cmp #$8000
 beq .pack
 iny #2
 cmp #$8003
 bne .pack
 iny #2
 bra .pack
.normal
 lda !Cpu
 sta.l !HudPads
 cmp #$0003
 beq .full
 ldy #$0026
 cmp #$0000
 bne .pack
 ldy #$0024
.pack
 tya
 asl
 asl
 bra .commit
.full
 lda #$0003
 sta.l !HudPads
 lda #$00A0
.commit
 sta $70
 sty $72
 jml $82BD40

Status:
 lda !Active
 beq .solo
 jml DuoHUD
.solo
 lda $1F3A
 beq .native
 lda $0A0E
 cmp #$001A
 bne .native
 ; $82:D6C3 can unhide the assist count after the Lab handoff.
 ; Leave the dialogue and scripted actors to the normal world pass.
 lda #$E020
 sta $017C
 rtl
.native
 jml $85D1CA

; The Lab's corridor uses $30 for a four-pixel stride. A running
; jump also keeps that speed through several different actions.
; Use the pair's midpoint and retain the original eight-sample filter.
; A = rightmost screen X, $29 = leftmost, both signed.
assert pc() < $C0A500
org $C0A500
LabFollow:
 tay
 clc
 adc $29
 cmp #$00F0
 bmi .left
 cmp #$0110
 bmi .hold
 ldy $29
 cpy #$0020
 bmi .hold
 cmp #$0120
 bmi .rightSlow
 cpy #$0048
 bmi .rightSlow
 lda #$0004
 bra .apply
.rightSlow
 lda #$0002
 bra .apply
.left
 cpy #$00E0
 bpl .hold
 cmp #$00E0
 bpl .leftSlow
 cpy #$00B8
 bpl .leftSlow
 lda #$FFFC
 bra .apply
.leftSlow
 lda #$FFFE
 bra .apply
.hold
 lda #$0000
.apply
 sta $1A24
 stz $29
 jml $829B18
assert pc() < $C0A580

; The native secret exit restores the host coordinates AFTER Setup
; duplicated the normal level spawn. Follow the checkpoint write, not
; the level number alone. Automatic and menu bonus exits bypass it.
org $82F32B
 jsl LabReturn
 nop #2
org $C0A580
LabReturn:
 lda !Active
 beq .native
 lda $0A0E
 cmp #$001A
 bne .native
 lda !P1+6
 clc
 adc #$0028
 sta !P2+6
 lda !P1+10
 sta !P2+10
 lda $0A9E
 sta !P2+8
.native
 lda $0A9E
 sta !P1+8
 rtl
assert pc() < $C0A800
