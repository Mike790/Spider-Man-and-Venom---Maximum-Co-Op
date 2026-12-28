; The last clear normally hardcodes New York Street after the comic.
; Reuse the cold-boot menu and reset both players before it reads input.
; Continue via the native stage loader in the current exit stack frame.
org $82EA8B
 jsl ReturnToMenu
 jmp $EA9B

; Both Carnage fights add a swap to the assist list, including a
; second grant after the credits sequence. Keep all ordinary assists.
org $81A657
 jsl FinalAssist
org $85DB49
 jsl FinalAssist

org $84E87F
 jsl ComicExit
 nop

org $C08700
; The last page scrolls the credits on BG3. The last line leaves
; near $03A0. Let the player see the still for about four seconds,
; then take the ordinary Start exit. Earlier pages keep their pacing.
ComicExit:
 lda $0A0E
 cmp #$0034
 bne .input
 lda $1D72
 cmp #$FF52
 bne .input
 lda $0AB6
 cmp #$03E0
 bcc .input
 lda #$1000
 rtl
.input
 lda $A4
 bit #$1000
 rtl

ReturnToMenu:
 jsr ClearPlayers
 stz $09A8
 ; Reload the original title music after the ending sound bank.
 ldy #$0934
 jsl $85F6B3
 jsl Menu
 jml $81A5CF

FinalAssist:
 lda !Count
 beq .cycle
 lda $0A0E
 cmp #$0032
 beq .disable
 cmp #$0034
 bne .cycle
.disable
 stz $0B28
 stz $0992
 lda #$0000
 sta.l $7FF040
 lda !Active
 beq .cycle
 jsr FinalTypes
.cycle
 jml $82D2D9

; The script double intentionally uses the opposite type in the
; credits. Put the real player types back once both actors are live.
FinalTypes:
 ; $85DB49 can run inside P2's update. Follow the current port.
 lda $09A8
 ora #$2000
 sta !P1+4
 eor #$0002
 sta !P2+4
 rts
assert pc() < $C08800
