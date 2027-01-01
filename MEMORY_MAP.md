## v0.27.1

The stock pause descriptor at $87:88AD references the sheet at $AA:9D32. PauseTiles at $EF:B490 routes its bottom row to VRAM words $0420 and $0520 during co-op pause. These are P1's hidden target name and healthbar. The final reverse step marks a valid P1 panel pending at $1F48 and sets bit 0 of $1F54 to restore its graphics before redisplay.

The large pieces occupy OAM slots 30–34, the lower row uses 35 and 40–46, and CPU indicators keep 36–39. World drawing starts at slot 47 during the pause overlay only. The normal gameplay allocation is unchanged.

---

## v0.27

During a co-op pause, DuoHUD skips both target records at $1F40 and $1F4A and their countdowns at $1F44 and $1F4E. PausePose draws the five large letters in slots 30–34 ($0174–$0187), hides slot 35 and restores $0302/$0304 to $A200/$002A on each slide step. CPU labels retain slots 36–39. The world starts at slot 40 instead of 45. The native solo pause path is unchanged.

The $18E and $3A4 pose descriptors and sheets are repacked in place. No new persistent RAM or VRAM allocation.

---

## v0.26

Bit 15 of HudPads at $7F:F0DC records the compact layout selected for the final Alleyway arena when the assist icon and count are hidden. Panels occupy OAM slots 28–33. CPU badges use two slots each starting at 34. Pause still reserves 40 slots and normal gameplay reverts to the standard layout whenever the assist icon is in use.

The clipped $158 attack saves the visible large-prefix mask in scratch word $64 after the Y check. MixedDone uses this mask with the combined large and small count. No persistent memory or new sprite graphics regions are required.

---

## v0.25

$82:A16A redirects the full pickup-cache miss to $C0:FA00. Four key and flag pairs occupy $1A8E through $1A9D. A live object with $3F equal to $46, $48, $4A or $4C protects the corresponding pair. The replacement resumes at $82:A170. When every slot is occupied the new record is released and the caller gets the existing busy response at $85:D325. No new WRAM or VRAM allocation.

The build rewrites selected pose descriptors and their own 4bpp tiles in place. $21E/$220 and $244/$246 use different tile indices for animated regions within shared sheets. $232 and $234 share a descriptor. DrawPlans and the native fallback read the same layouts.

---

## v0.24

The co-op HUD now reserves $1BDC and $1BDE alongside the P2 web reservations. In VRAM the top row is at word $1EA0 and the bottom at $1FA0. The pause overlay uses slots 40 through 44 and the ten columns to the left. The stock pause layout still applies in solo.

The first and second line graphics use $22/$32 and $24/$34. LineTiles at $C0:F900 picks the third line's pair for both OAM and DMA. $4E/$5E follows the four pickup pairs. When $09AE is occupied, favor idle lines or a free pair from the impact buffer. The third line no longer writes into $26/$36 in co-op. No new WRAM is reserved.

---

## v0.22

LabFollow at $C0:A500 uses the sorted screen coordinates from GroupFollow. It writes the requested speed at $1A24 and rejoins the stock history filter at $82:9B18. LabReturn at $C0:A580 replaces the six-byte Y restore at $82:F32B, after the engine restores P1 X from $0A9C. It takes Y from $0A9E and depth from P1. No new RAM is reserved.

---

## v0.21

$7FF0DA tracks the pause loop. Zero means normal, one means paused and $FFFF requests reset on the main thread. $7FF0DC snapshots the CPU mask per drawing pass. Co-op reserves 36 HUD sprites plus two per active CPU, with all 40 available in pause. One CPU label begins at $018C for either hero. Two labels use $018C and $0194. $1F58 belongs to the native sound driver.

---

## v0.17

- $7FF0D8 is the opening latch. ArmLogos writes $1701 after sound initialization, SampleSecond promotes it to $1702 for P1 Start and LogoInput consumes it at a frame boundary. Menu clears the latch.
- $1E1E holds the cursor until launch. On launch the CPU mask starts at $0001 in duo and $0000 otherwise. Select toggles bit 0 on pad two and bit 1 on pad one.
- $1F44 and $1F4E hold enemy panel lifetimes. $1F54 holds pending transfers. $1F56 holds assist palette bits. All four are cleared at the end of solo scripted control. $A6 bit $0200 then requests a fresh assist icon when one is selected.

---

# Changes in 0.16

- $1E1E is the menu cursor. In gameplay bit 0 enables P2 AI and bit 1 enables P1 AI. Both are clear on launch. $C0E200 samples rising Select edges on physical pads after validation. $7FF0D0 retains raw JOY1 independently of generated inputs. Start remains available to pause.
- $7FF0C0 through $7FF0CF mirror the AI state layout starting at $7FF0A8. Offset +10 is unused for P1 and remains the HQ run-in countdown in the P2 block. $C0E300 and $EFD600 run the same assembly macro for the two ports. Assign supplies both distances. During the scan P1 resides in the second slot.
- $7FF0D2 and $7FF0D4 are pending P1 and P2 grab interruptions. $C0E900 schedules by actor slot. ResolveBreak rechecks ownership in the correct player update.
- $7FF0D6 queues one HUD upload. As of v0.24, OBJ tiles $1EA and $1EB carry the CPU label from $EF:D240. Tiles $1FA and $1FB carry the full and empty right edges from $EF:D280. The 128-byte transfer runs at duo setup and script reentry, independent of the CPU mask. The last four objects of the 40-slot HUD reservation are at $018C through $019B. The level row maps now begin at $C3:D000.

---

# Changes in 0.11

- Menu selection uses $1E34 until launch. The gameplay CPU flag then reuses cursor word $1E1E. It is 1 only after choosing CPU and launching 2 Players. A previous version's cursor cannot be used as a mode flag. Cold boot.
- $7FF0A8 through $7FF0B1 contain five words for the last virtual pad, target pointer, best range, previous horizontal position and blocked ticks. Controller sampling and JOY2 history stay intact. Enter provides the virtual pad directly to the stock decoder for P2.
- $C0E100 reuses the Assign pass. $EFD600 builds P2 commands. $C1 contains eight additional lower menu maps after MenuHeader, only used on the 2 Players row in CPU mode.

---

# Changes in 0.10

- $0950 and $19F3 swap with $7FF0A4 and $7FF0A6 with the player context. These hold the dirty word for the current move and its owner's life bar visibility. $0964 and $7FF012 contain the native charge values.
- $7FD002 + actor address holds P2's already-hit word adjacent to its AI owner. P1 uses the original +02 bit $0800. On a P2 takeover AdoptMarks converts the current strike to the native format. $7E2120..$7E2149 and $7E214A..$7E2173 are the native 21-entry Spider-Man and Venom damage scaling tables.
- $1F3E selects the packed tiles. In duo the $03/$13 bar ends hold the left and middle shadow pieces. The right piece mirrors the left. Portrait $04/$05/$14/$15 is unchanged. $1F2E schedules restoration on survivor handoff.
- $EFC600, $EFCE00, $EFD000 and $EFD300 hold strike handling, shadow emission, packed graphics and the motion filter.

---

# Changes in 0.6

- $1AA2 stores the primary actor's last collision result. $7FF0A0 stores the second actor's. The read and write hooks live at $EFB400.
- P2's recent enemy face uses $20/$30. The name starts at $26 and live bar at $36. Co-op clears $0ACA bit $20 along with the original enemy panel requests to keep the large native lives digit from overwriting this display.
- $46–4D and $56–5D remain available to the four cached pickup graphics. The second web starts at OBJ tile $1EC, VRAM word $1EC0, and occupies four columns in each of two rows. $1BE0–$1BE7 hold their reservation markers.

---

# Additions in 0.5

| Address | Purpose |
|---|---|
| $1F3C, $1F3E | One-shot rooftop synchronization and use of shadow tiles for P2 |
| $1F40, $1F4A | Two ten-byte records. Actor pointer, type offset, timer, cached HP, first-transfer wait |
| $1F54, $1F56 | Pending full transfers in bits 0–1, bars in bits 2–3, then helper palette bits |
| $7FF026–31 | P2 decimal score words when outside Exchange |
| $7FF080–8B, $7FF092–95 | Two sets of DMA pointers, helper color source |
| $EFA100, $EFB000, $EFB300, $EFB380 | HUD, helper routing, rooftop signal, shadow gate |
| $F0–F1 | Generated name rows, actor lookup tables, health widths and bar rows |

In duo the two player rows use OBJ 0–27, the assist 28–29 and two enemy panels 30–35. OBJ 40–127 are available to the world. Partner portrait tiles start at $04. Target faces use $40 and $26. Target names start at $42 and $4A, leaving $46–49 for P2 web effects.

---

# Address map

All numbers are hexadecimal unless noted. Addresses are SNES bus addresses. In gameplay DBR is normally $80, D is zero and A/X/Y are 16-bit. Low addresses use the $7E WRAM mirror. Each role below comes from the hook site, disassembly or observed trace. The private allocations still require whole-game watchpoints.

## Cartridge

The clean header at file $7FC0 contains MAXIMUM CARNAGE, map byte $30 (FastROM LoROM), type $00, size $0B, SRAM $00, region $01 and revision $00. Reset vectors and original internal title are retained. Convert upper-half addresses to file offsets with ((bank & $7F) << 15) + (address & $7FFF). No original padding is assumed unused. The build expands to 128 banks of 32 KiB, size byte $0C.

| Bus range | Purpose |
|---|---|
| $80–BF upper halves | Original cartridge, patched at explicit org sites |
| $C0:8000 | Setup, pad sampler, targeting, group scrolling, survivor |
| $C0:8A00 / 8B00 | P2 swing chain / wall recovery |
| $C0:8C00 / 8C40 | Landing pose selection / Climb respawn |
| $C0:8D00 | Early update for enemy linked to P2 |
| $C0:8E00 | Web contact validation and early update for the second port |
| $C0:9000 | Menu loop, forced blank and transfers |
| $C0:A000 / A800 / AA00 | Campaign and HUD / wall and camera / bonus routing |
| $C0:B000 / C000 | Context exchange / sprite fast path |
| $C0:D000 / D800 | Unrolled object scans and target assignment |
| $C0:DB00 / DB30 / DC00 | Box lookup, pose validation and transfer scan |
| $C0:E000 / E800 | Aligned HUD rotation and Rooftop release |
| $C1–C2 | Menu palette, OAM, tiles and map variants |
| $C3–CA | Graphics sheet IDs and drawing plans, bit masks and generated assembly |
| $CB–FF upper halves | Remaining expansion space in this build |

## Engine WRAM

| Address | Meaning |
|---|---|
| $29–30 | Scratch reused by camera, object and DMA code |
| $4E / $54 | Horizontal and vertical scroll positions |
| $5C | Player-related scratch saved per context |
| $62–72 | Projected coordinates, tile attributes, OAM byte and object cursors |
| $94–9D | Player and object work pointers exchanged for the second pass |
| $94 / $7F:F058 | Linked actor in each context. Observed $0F4F for Doppelganger and $FFFF after release |
| $A0 / $A2 / $A4 | Gameplay counter / held / rising button edges |
| $FC–031B | 512-byte OAM staging buffer and 32-byte high table |
| $0330 | Bit 15 distinguishes the late route's interstitial path during setup |
| $0450 / $0490 | OBJ palettes 0 and 2 in CGRAM staging |
| $0094 / $0096 | Active pair of linked actor addresses. Other context at $7F:F058 / F05A |
| $099C / $099E | Web actor references. Other context at $7F:F04A / F04C. Released references use $FFFF |
| $0952–09A9 | Player work block including $0990 lives, $0994 continue-related state, $0996 blinking and invulnerability, $09A8 identity |
| $0A0E / $0A10 / $0A12 | Current stage / exit bits / stage flags |
| $0A82 | Bit $0020 enables the recorded input path |
| $0A8A / $0A8C / $0A96 | Previous, next and bonus return stage |
| $0AA0 / $0AFC | Health carried at transitions / synchronization counter |
| $0AFE / $0B00 / $0B02 / $0B04 / $0B06 | Suppression mask, prior input, raw backup, filtered second input and stock mask |
| $0B3B / $0BAF | Primary actor and adjacent auxiliary slot |
| $0BA9 / $1EAE | Swing chain address at actor offset $6E outside the exchange |
| $0C23 / $0C97 | Special and helper slots. The latter can also be a scripted character |
| $0D0B, $0D7F, … below $161B | Regular object records, stride $74 |
| $168F / $16B9 / $16E3 | Native chain records, stride $2A |
| $19CD | Initial health value used by the carry hook |
| $1A1E / $1A24 / $1A26 | Follow target and camera movement |
| $1A30–1A42 | Vertical smoothing history, index and accumulator |
| | $1A30–1A42 | Vertical smoothing history, index and accumulator |A44 | Camera wait flags used by respawn. Bit $4000 stayed set during a stalled Climb respawn |
| $1ABC / $1AEC | Object pointer array and list length in bytes |
| $1CF2 / $1CF6 / $1CFA | Script buttons, countdown and stream cursor |
| $1D48 | Demo flag. Bit $4000 can survive beyond the demo |
| $1E11 | Top of observed native stack, growing down |

Offsets from an actor are +00 flags, direction and palette, +02 visibility flags, +04 type, +06/+08/+0A X, Y and depth, +0C/+0E/+10 movement, +18 requested pose, +1A resident pose, +1C attributes, +1F graphics destination in VRAM words, +21 transfer size, +23/+25 current and base states, +29/+2B/+2D animation pointer, position and ticks, +3F tile base, +41 health, +43 freeze countdown, +49 link. Hero types $2000 and $2002 distinguish Spider-Man and Venom. Enemy and helper fields vary by type.

## Private WRAM

| Address | Meaning |
|---|---|
| $1E12–1E1A | $C0DE session tag, count minus one, P1 hero (0 or 2), saved story identity, mode (0 or 1) |
| $1E1C / $1E1E | Surviving port or 0 / menu cursor |
| $1E20–1E26 | Joypad 2 current and prior, live co-op, swapped context |
| $1E28–1E38 | Saved inputs, suppression, scratch, dispatcher pass and menu debouncer |
| $1E3A–1E3E | Second player's transition HP, lives and validity |
| $1E40–1F27 | Second actor and auxiliary slot. Contains P1 during the exchanged pass |
| $1F28–1F2D | Long draw plan address and caller X |
| $1F30–1F3A | Bonus mask, suspended host, next stage, flags, route and script parking flag |
| $7F:D000 + slot | Per-update target port, indexed by native object address |
| $7F:F000–F057 | Secondary player work block. Lives at F03E, identity at F056 |
| $7F:F058–F061 / F064 | Exchanged direct-page bytes / private copy of $5C |

Low WRAM space follows the observed stack. Late stage graphics scratch or other unusual workloads could still alias these allocations. Entry points and generated labels are in the WLA symbol file produced by build.py.
