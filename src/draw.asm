; Avoid per-piece clipping, mirroring and high-table arithmetic on
; mixed-size poses. Fall back on the original emitter otherwise.
org $82C0B9
 jml DrawEntry
 nop
org $82C128
 jml FastDraw
org $C0C000
DrawEntry:
 lda $1A,x
 bne +
 jml $82C187
+
 pea $C127
 jml $82C0BE
FastDraw:
 lda $1A,x
 beq .empty
 cmp #$0694
 bcs .empty
 bit #$0001
 bne .empty
 stx $1F2C
 asl
 asl
 asl
 bit $6A
 bpl +
 ora #$0008
+
 bit $6A
 bvc +
 ora #$0004
+
 tax
 lda.l DrawPlans+1,x
 beq .old
 sta $1F29
 lda.l DrawPlans,x
 sta $1F28
 ldx $1F2C
 lda $3F,x
 sta $6C
 ; Adding packed (dx + dy * 256) only works when the output
 ; horizontal coordinate lies in [0,255]. Each plan checks this.
 lda $68
 xba
 and #$FF00
 clc
 adc $62
 sta $64
 jml [$1F28]
.old
 ldx $1F2C
 jml SlowDraw
.empty
 jml $82C187
SlowDraw:
 lda $1A,x
 jml $82C12C

; $64 holds the size mask offset for the visible large prefix.
; Small pieces only advance the total count.
MixedDone:
 lda $64
 sta $66
 txa
 sec
 sbc $70
 lsr #2
 bra FinishDraw
StripDone:
 txa
 sec
 sbc $70
 bne +
 jml $82C187
+
 ; Four bytes per emitted sprite and 32 bytes per size mask.
 asl #3
 sta $66
 lsr #5
FinishDraw:
 sta $64
 lda $72
 and #$0003
 asl
 asl
 asl
 ora $66
 tax
 lda $72
 lsr
 lsr
 tay
 lda.l Masks,x
 ora $02FC,y
 sta $02FC,y
 lda.l Masks+2,x
 ora $02FE,y
 sta $02FE,y
 lda.l Masks+4,x
 ora $0300,y
 sta $0300,y
 lda $64
 cmp #$0016
 bcc AdvanceDraw
 lda.l Masks+6,x
 ora $0302,y
 sta $0302,y
 lda $64
AdvanceDraw:
 clc
 adc $72
 sta $72
 asl
 asl
 sta $70
 jml $82C187

incsrc "generated.asm"
