# Disassembly and implementation notes

These notes cover the modified paths. They are a partial reverse engineering record. The source of record is the US image identified in BUILD.md. The [original cartridge listing](https://snescentral.com/article.php?id=0630) provides background. Addresses below were checked against code or traces of the supplied ROM.

## Frame and input

$8180B3 resets session data. $8180B7 calls the new setup before continuing to $82F95E. The title runs during forced blank for setup and reads JOY1 after vertical blank and automatic reads. It uploads original standing poses directly, then uses tile maps built by src/menu.py. The original intro and some branding still appear.

$8180C2 waits through $82AD3B. $82A814–$82A920 is NMI. $82A8FB reads $4218 and $82A90D reads $421A after validation. The stock mask and merge at $82A910 prevented independent play. SampleSecond retains the secondary word and history without merging it into $A2. $818128 calls $85F45A for edges. The same routine runs on the other pad in Enter. Both actors execute in one $818193 update. During long frames NMI can still land inside an exchange. Test this under stress before changing any input latching.

## Actors and combat

$81A604 wraps $85CBCC. The loader saves the route identity, chooses a playable hero, calls native setup, duplicates the initial actor and work block and changes the second type, palette, position and tile destinations. $8181A3 replaces the pair of original calls with Players. Many original routines reference absolute $0Bxx operands. Exchange uses unrolled 16-bit swaps to put each character at those addresses in turn. Each context runs $8181DA and part of $81AA03. A second swap returns the primary context to its usual address before scrolling and drawing. In solo play there is no second actor pass.

Enemy allocation stays with the original pool. PickTargets scans active hostile records and compares absolute X separation plus twice the separation in depth. Ties use a slot bit. $81AA61 dispatches a given enemy on just one pass, keeping the native target address valid and avoiding a second AI tick. Helpers default to the primary pass. $81C440 is an enemy dispatch path, $81C965 a traced health write and $81A0F7 a state write on impact. $81E44D runs on the active player before blink processing. For example, a traced hit from object $0D7F wrote $002B over $0030 HP and set $00C0 knockback. Native attack tables, overlap routines, hit timers and damage values remain in use. Individual attack rectangles, multi-target projectiles, grappling ownership and per-boss exceptions have yet to be exhaustively decoded.

$82F331 installs carried health. Survivor retires the second actor on life exhaustion or promotes it into the first slot with pad 2 ownership. $81815E and $82FCE3 wrap native game over and continue. The game uses its original shared continue path. $82E879 saves co-op carry and restores story identity before progression. No battery-backed save data was found in the header. Password and checkpoint behavior has not been fully mapped.

## Graphics and timing

$808180 holds three-byte pose pointers indexed by half the even pose ID. The fast path recognizes a subset of records in banks $86–87. Following an 11-byte header, pieces contain flags, signed X/Y deltas and a tile word. src/optimize.py compiles the 16×16-only case for each facing. $82C128 falls back to the stock implementation for clipping, unsupported poses or full OAM. $82BB4F adds the extra actor to the depth list when space permits. $82BD36 reserves eight more OAM entries in co-op. $82BD09 adds a second status line and moves the enemy indicators lower.

$82AA93 now calls First to insert the second actor in the existing transfer scan before P1. New graphics are requested independently. The original scheduler can defer a pose when bandwidth is busy. The players use VRAM word destinations $0600 and $0A00 with tile bases $60 and $A0. The latter can also be used by an assist path near $82D3EB. Palette 7 conflicted with enemies in a crowded room. Palette 2 avoided that observed conflict at the cost of potential effects-color conflicts. $82A9B2 triggers the $220-byte OAM transfer. The base engine still manages level decompression, CGRAM, scroll effects and HDMA. Their full channel lifetimes have not been mapped.

$829A8E feeds a horizontal velocity into the native camera filter. $829BE6 adds a vertical group filter on Climb. $8182E3 and $8182ED limit extreme separation in walking and selected wall states. Scripted motion and knockback can exceed the group window. See STAGE_ROUTING.md for the two independent script flags and transition tables.

## Swing lines, wall recovery and entrances in 0.2

- $85C7E1 updates the stock chain records. Two simultaneous swings already produced different pointers at actor offset $6E. Only the main actor passed through $82C63D. The new branch at $82BDA5 checks P2 at the end of the ordinary non-rotated actor path. It passes an existing chain in X and the actor address in Y to $82C658 and uses $82E865 to return across banks. This needs no new tiles or chain slots.
- GroupFollow compares signed horizontal coordinates. The old left-edge case stalled the camera during a crossing. On stage $04 the code can request ±4 near either edge before the native smoothing step. Climb still uses the paired vertical filter.
- CatchWall runs in the active actor context. It requires state $C0, downward motion, positive HP, depth $100, Up held and a partner climbing at least $4C pixels above in $F0 or $F8. $818DB5 must accept the wall geometry. Then $81A0DF starts grip $E8 and the patch clears motion. Damage remains. This cannot recover every fall.
- The native $08 respawn waits at $81887D for $1A44 to clear. During a P2 death on Climb the horizontal flag stayed at $4000 while P1 held the wall. A live partner in $F0 or $F8 at depth $100 now supplies the re-entry position. The returning hero gets $78 in $0996 and enters $E8. If no partner is gripping and the ground spawn is visible, the normal entry can proceed. Other stages and solo retain the original wait.
- On Alleyway, $818833 forced Spider-Man's landing $A8 and $818852 waited for his idle $60. Venom could remain in the entrance state. The hooks now select $150 and $14A for Venom by reading the current $09A8. The original timer still runs.

These changes reuse existing WRAM. Assist transfers, shared attack effects and some grapple cases remain open.

## Cooperative combat and HUD fixes

**Opponent links.** In a Rooftop grab the second hero remained at state $180 with $7F:F058 = $0F4F. The opponent stayed visible while the main counter advanced. $81AA32 normally advances a linked enemy before the player, and $81AA18 excludes it from the regular pass. The original early pass only saw port 1's link. LinkedEnemy runs just after Enter. It verifies a live enemy record on the $74 stride, reconstructs its one-based object counter and calls $81AA61 in the owning context. PickTargets keeps linked enemies on their own side while the link is live. This covers $94. The 0.3 changes below cover additional links.

**HUD corruption.** At the start of a display interrupt during Alleyway the saved PC was $85D1FE. On the following display it was $85D1FA with Y = $0C72. The high OAM loop should copy only eight bytes to $02FC. Its stop test compared X with scratch $29. Interruption during the loop is the suspected cause. The replacement at $85D205 wraps X modulo eight and uses Y as an independent bound. An interrupted copy can now finish within four word writes. Broader interrupt safety remains open.

**Health at an exit.** The scripted knockout path at $819925 can leave $0AA0 at zero when the next stage starts. The co-op Health hook at $82F331 now uses $19CD for a zero P1 carry when a pair is resuming and P1 still has lives. P2 already had this fallback. The routine leaves the lives counters to the original death logic.

## Street combat and Rooftop in 0.3

**Recycled projectile.** At the 0.2 trial 29 lock, the parked $099C at $7F:F04A referred to $0D7F. A web of type $080A had been freed and the slot now held an enemy of type $80D6. $19EF and $19F1 referred to the same object. The hit loop at $818339 could lose X across $81834B and walk past the end of the table. The loop now saves its iterator and stops at or above $161B. WebAudit checks both projectile references before the early pass. SecondWeb runs the native tick with the owner installed so cleanup at $81AADD can release the correct reference. The impact check at $85BEC5 rejects an inactive slot or a different type family. A stale reference is cleared without freeing the new occupant.

**Held or pulled enemy.** In the other 0.2 freeze $94 was $0B3B and $96 was $0D7F. The opponent changed target during a hold. Pose values $326A and $3679 were outside the table and the renderer at $82C1A3 encountered $FF data. Pinning only the $94 link was insufficient. Assign now checks both heroes' $94 and $96 before considering distance. An intermediate build also hung near $81B6FF with a requested pose of $6A00 during a two-strand pull. That move can leave $94 and $96 free. Match the opponent's +$4B against both heroes' $099C and $099E to preserve the pull owner.

**Defensive indexing.** $0692 is the last supported even pose in the US tables. Invalid indices get an empty box at $81B67E, $81B6D4 and $81B73D, or skip drawing at $82C128. $82AB5E cancels a bad request and keeps the resident pose. SheetID maps identical three-byte graphics sources to equal words for the transfer check. These guards prevent an invalid index from directing a lookup into unrelated ROM. They do not repair every possible corrupted actor state.

**Rooftop.** A $8048 boss could begin the interstitial with the other hero still in $0180 after the partner delivered the final blow. At $8189C7, RooftopWait only releases the partner in two-player stage 06 with that linked boss and both $4400 flag bits set. It clears the links and groups the heroes at P1's mark so scripted actors can finish moving. The stock $85C264 wait still runs.
