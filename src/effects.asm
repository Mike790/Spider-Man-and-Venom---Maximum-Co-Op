; Restrict the longer cooldown to actual $007A bolt entries in the
; Climb spawn script. Allow interstitial cues and other waves on time.
org $81CA42
 jml BoltDelay
 nop
org $C0F200
BoltDelay:
 cmp $1C76
 bcc .wait
 lda !Active
 beq .ready
 lda $0A0E
 cmp #$0004
 bne .ready
 ldy $1C5A
 lda [$DA],y
 cmp #$007A
 bne .ready
 lda $1C74
 cmp #$01E0
 bcc .wait
.ready
 jml $81CA47
.wait
 jml $81CA2A

; The $080A/$080C attacks and $0812/$0814 shields share a native
; 4x2-tile DMA target. Reserve columns C..F in the two impact-effect rows
; for P2, outside all four slots in the stock item graphics cache.
; Its normal pose uploader uses +1F and +3F.
org $81BA03
 jsl EffectTiles
 nop
org $C0F240
EffectTiles:
 lda $0016,y
 cmp #$02A0
 bne .save
 lda !Context
 beq .primary
 lda $00,x
 and #$F1FF
 ora #$0400
 sta $00,x
 lda #$01EC
 sta $3F,x
 lda #$1EC0
 bra .save
.primary
 lda #$02A0
.save
 sta $1F,x
 rtl
assert pc() < $C0F300

; Native early pass with a constant stride. The counter includes an
; additional increment for each dispatch, even if a link changes.
org $C0F300
macro early(at)
 lda.w <at>
 lsr
 bcc ?next
 ldx.w #<at>
 lda.w <at>+4
 bit #$1000
 bne ?dispatch
 cpx $94
 beq ?dispatch
 cpx $099C
 bne ?next
?dispatch:
 inc $9A
 jsl TickLinked
?next:
 inc $9A
endmacro
FastEarly:
 stz $9A
!at = $0B3B
while !at < $161B
 %early(!at)
!at #= !at+$74
endwhile
 ldx #$161B
 rts
assert pc() < $C0F700
; The native impact allocator reads $1BC8..$1BE7 in 32-byte columns.
; Mark the last six occupied at setup and again on a mid-stage reset.
; No extra work in the allocation or rendering loops.
org $81AC56
 jml ResetImpacts
 nop
 nop
org $EFB450
ResetImpacts:
 ldx #$001E
 lda !Active
 beq .clear
 jsl ReserveWeb
 ldx #$0012
.clear
 stz $1BC8,x
 dex
 dex
 bpl .clear
 jml $81AC60
ReserveWeb:
 lda #$8000
 sta $1BDC
 sta $1BDE
 sta $1BE0
 sta $1BE2
 sta $1BE4
 sta $1BE6
 rtl
assert pc() < $EFB490

; The stock 32-tile DMA also supplies eight small pieces below
; the five big ones. Route those to the hidden P1 target name
; and meter, leaving both HUD edges, CPU badges and P2 web intact.
org $82B98D
 jml PauseTiles
org $EFB490
PauseTiles:
 rep #$20
 lda !Active
 bne .split
 ldx #$0400
 bra .send
.split
 ldx #$0140
 stx $4305
 sep #$20
 lda #$01
 sta $420B
 ; $AA:9E72, four tiles ($1EA..$1ED) then two ($1EE..$1EF).
 ldx #$0420
 stx $2116
 ldx #$0080
 stx $4305
 sta $420B
 ldx #$0520
 stx $2116
 ldx #$0040
 stx $4305
 sta $420B
 ; Source now points at $AA:9F32, the second row of big tiles.
 ldx #$1F00
 stx $2116
 ldx #$0140
 stx $4305
 sta $420B
 ; $AA:A072, final two tiles ($1FA..$1FB).
 ldx #$0540
 stx $2116
 ldx #$0040
.send
 sep #$20
 stx $4305
 jml $82B993
assert pc() < $EFB550
