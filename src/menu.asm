; Native setup after intro. Auto-joypad remains enabled during menu.
!Level = $1E2C       ; menu only, byte offset into StageIDs
!PlayRow = $1E2A     ; last configured play mode
!Unlimited = $1E38
; Wait for the normal SPC setup, then allow Start during any logo,
; including its fades. The native exit restores the saved intro stack.
org $82E2DA
 jsl ArmLogos
 nop #3
assert pc() == $82E2E1
org $82AD36
 jsl LogoInput
org $C09C00
ArmLogos:
 lda #$B700
 jsl $84C831
 lda #$1701
 sta.l !Opening
 rtl

LogoInput:
 php
 rep #$30
 lda.l !Opening
 cmp #$1702
 bne .normal
 lda #$0000
 sta.l !Opening
 plp
 rep #$30
 jml $82E766
.normal
 plp
 jml $85F45A
assert pc() < $C09E00

org $8180B7
 jsl Menu
org $C09000

macro transfer(src,bytes,port)
 rep #$30
 lda.w #(<port>)
 sta $4300
 lda.w #(<src>)&$FFFF
 sta $4302
 lda.w #<bytes>
 sta $4305
 sep #$20
 lda.b #(<src>)>>16
 sta $4304
 lda #$01
 sta $420B
endmacro

Menu:
 lda #$0000
 sta.l !Opening
 sep #$20
 lda #$01
 sta $4200
 stz $420C
 lda #$80
 sta $2100
 sta $2115
 stz $2101
 lda #$01
 sta $2105
 lda #$74
 sta $2107
 lda #$62
 sta $210B
 stz $210D
 stz $210D
 lda #$FF
 sta $210E
 sta $210E
 lda #$11
 sta $212C
 stz $212D
 stz $212E
 stz $212F
 stz $2130
 stz $2131
 stz $2121
 %transfer(MenuColors,$0020,$2200)
 lda #$80
 sta $2121
 %transfer($AAC772,$0040,$2200)
 rep #$20
 stz $2102
 %transfer(MenuObjects,$0220,$0400)
 rep #$20
 stz $2116
 %transfer($89C200,$0800,$1801)
 %transfer($8FD13A,$0800,$1801)
 rep #$20
 lda #$2000
 sta $2116
 %transfer(MenuTiles,EndTiles-MenuTiles,$1801)
 rep #$20
 lda #$7400
 sta $2116
 %transfer(MenuHeader,$0300,$1801)
 rep #$30
 stz !Count
 stz !Active
 stz !Hero
 stz !Mode
 stz !Route
 stz $1E1C
 stz $1E34
 stz !Level
 lda #$0001
 sta !PlayRow
 sta $1E1E
 lda #$FFFF
 sta $1E38
 jsr DrawMenu
.loop
 ; The menu polls controllers with NMI off. Drain pending APU
 ; commands just as the normal game wait loop does.
 jsl $829512
 sep #$20
.wait
 lda $4212
 bmi .wait
.vb
 lda $4212
 bpl .vb
 ; Wait past the automatic read start before checking the busy flag.
 nop #20
.busy
 lda $4212
 and #$01
 bne .busy
 lda #$0F
 sta $2100
 rep #$20
 lda $4218
 tax
 eor $1E38
 stx $1E38
 and $1E38
 beq .loop
 bit #$0020
 bne .previous
 bit #$0010
 bne .next
 bit #$0800
 beq .down
 dec $1E1E
 bpl +
 lda #$0004
 sta $1E1E
+
 jmp .redraw
.down
 bit #$2400
 beq .char
 inc $1E1E
 lda $1E1E
 cmp #$0005
 bcc +
 stz $1E1E
+
 jmp .redraw
.char
 bit #$0300
 beq .other
 ldx $1E1E
 cpx #$0004
 bne .option
 bit #$0200
 beq .next
.previous
 lda !Level
 bne +
 lda.w #EndIDs-StageIDs
+
 dec #2
 bra .choose
.next
 lda !Level
 inc #2
 cmp.w #EndIDs-StageIDs
 bcc .choose
 lda #$0000
.choose
 sta !Level
 jmp .redraw
.option
 cpx #$0003
 beq .lives
 cpx #$0002
 beq .redraw
 stx !PlayRow
 lda !Hero
 eor #$0002
 sta !Hero
 bra .redraw
.other
 bit #$0040
 bne .mode
 bit #$9080
 beq .ignore
 lda $1E1E
 cmp #$0004
 bne +
 lda !PlayRow
 sta $1E1E
 bra .redraw
+
 cmp #$0003
 bne .play
.lives
 lda !Count
 eor #$0001
 sta !Count
 bra .redraw
.ignore
 jmp .loop
.mode
 lda $1E1E
 cmp #$0002
 bcs .redraw
 sta !PlayRow
 lda !Mode
 eor #$0001
 sta !Mode
.redraw
 jsr DrawMenu
 jmp .loop
.play
 ; The active play row is 0 (solo), 1 (duo), or 2 (original).
 ; Only two-player starts with the second pad automated.
 stz !Cpu
 cmp #$0001
 bne +
 inc !Cpu
+
 stz $1E34
 ; Reuse the menu key history after launch. Count holds the toggle until now.
 ldy !Count
 sty !Unlimited
 cmp #$0002
 bne .custom
 ; Leave the campaign and character decisions to the original engine.
 stz !Count
 stz !Mode
 stz !Magic
 stz !Hero
 bra .begin
.custom
 sta !Count
 lda #$C0DE
 sta !Magic
.begin
 stz !Active
 stz $1E3E
 sep #$20
 lda #$80
 sta $2100
 lda #$17
 sta $212C
 lda $AE
 sta $2105
 lda $4210
 lda $AA
 sta $4200
 rep #$30
 ; Supply the selected ID once, before the native new-game setup.
 ; $82F977 uses the normal story character lookup for the current ID.
 ldx !Level
 lda.l StageIDs,x
 sta $0A0E
 cmp #$0036
 bcc +
 sec
 sbc #$0036
 tax
 lda.l Cleared_hosts,x
 ; A directly selected bonus has no live host checkpoint to restore.
 ; Seed the same completed-host record as an All Stages detour.
 sta $1F32
 tay
 lda.l BonusNext,x
 sta $1F34
 tyx
 lda.l $84C27D,x
 sta $1F36
 lda.l $84C1FD,x
 and #$0002
 sta $1F38
 sta $09A8
+
 stz !Level
 stz !PlayRow
 jml $82F977

StageIDs:
 incbin "stageids.bin"
EndIDs:
; Parallel to Cleared_hosts. Continue past the host on room completion.
BonusNext:
 dw $001C,$0012,$0006,$0026,$002C,$0026

DrawMenu:
 ldx $1E1E
 cpx #$0004
 bne .standard
 lda !Count
 asl #2
 xba
 clc
 adc.w #LevelMaps
 ldx #$00C3
 bra .draw
.standard
 lda !Count
 asl
 ora !Mode
 asl
 asl
 clc
 adc !Hero
 asl
 clc
 adc $1E1E
 xba
 asl
 asl
 ora #$8000
 ldx #$00C2
.draw
 sta $4302
 lda #$1801
 sta $4300
 lda #$7580
 sta $2116
 lda #$0400
 sta $4305
 sep #$20
 txa
 sta $4304
 lda #$01
 sta $420B
 rep #$20
 ; Update just the level name and its highlight following the map.
 lda #$76C0
 sta $2116
 lda !Level
 asl #6
 ldx $1E1E
 cpx #$0004
 bne +
 ora #$0040
+
 clc
 adc.w #LevelNames
 sta $4302
 lda #$0040
 sta $4305
 sep #$20
 lda.b #LevelNames>>16
 sta $4304
 lda #$01
 sta $420B
 rep #$20
 rts
assert pc() < $C09C00

org $C18000
MenuColors:
 incbin "pal.bin"
MenuObjects:
 incbin "oam.bin"
MenuTiles:
 incbin "tiles.bin"
EndTiles:
MenuHeader:
 incbin "header.bin"
assert pc() <= $C1FFFF
org $C3D000
LevelMaps:
 incbin "levelmaps.bin"
assert pc() <= $C3FFFF
org $EFDC00
LevelNames:
 incbin "levels.bin"
assert pc() <= $EFFFFF
org $C28000
 incbin "maps.bin"
; The normal KO and scripted retry use different debit paths.
; Leave damage, pickup awards and the normal respawn sequence intact.
org $8198EE
 jsl SpendLife
org $81983E
 jml RetryLife
 nop
org $C09E00
SpendLife:
 ldy !Unlimited
 beq .normal
 lda $0990
 rtl
.normal
 jml $81997F
RetryLife:
 lda !Unlimited
 bne .retry
 dec $0990
 beq .out
.retry
 jml $819843
.out
 jml $819867
assert pc() < $C0A000
