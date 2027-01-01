; The stock cache records every pickup sheet seen since stage start.
; After four misses X underflows to $FFFC. The old error stub then
; writes outside the table and queues garbage at the enemy name.
org $82A16A
 jml ReusePickup
 nop #2
org $C0FA00
ReusePickup:
 ; A still contains the requested sheet. Save it while checking the
 ; actual owners of each tile pair, including offscreen drops.
 pha
 ldx #$000C
.try
 txa
 lsr
 clc
 adc #$0046
 pha
 ldy #$0C23
.scan
 tya
 cmp $05,s
 beq .next
 lda $0000,y
 lsr
 bcc .next
 lda $003F,y
 cmp $01,s
 beq .busy
.next
 tya
 clc
 adc #$0074
 tay
 cpy #$161B
 bcc .scan
 pla
 pla
 jml $82A170
.busy
 pla
 dex #4
 bpl .try
 ; All four graphics still have owners. Match the busy-transfer
 ; return from $85:D2B1 without displacing an existing pickup.
 pla
 plx
 stz $00,x
 ; Discard the two-byte $82:A147 JSR and the three-byte
 ; $85:D2EC JSL so the failure returns to the spawn caller.
 tsc
 clc
 adc #$0005
 tcs
 jml $85D325
assert pc() < $C0FB00
