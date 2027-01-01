# Maximum Co-Op v0.27.1

The v0.27 pause fix removed enemy panel fragments but left the word PAUSE cut off. The native sign has five 16x16 pieces and eight 8x8 pieces. The latter account for 317 of its 951 visible pixels. Co-op now draws all 13 pieces, borrows the hidden P1 target name and meter tiles during pause and reloads a live target when the sign exits. The CPU badges, player bar ends and P2 attack web keep their own tiles.

Use the rendered pixel check in tests/pause_art.py when changing pause graphics. Checking only the five large sprites missed this bug in v0.27.

---

# Maximum Co-Op v0.27

- Reproduced partial enemy names and bars when pausing with both panels live. The slide rebuilt sprite size bits while retaining parts of the old panels. Both target timers now freeze, the five letters use the space until the slide ends, and the panels return on resume. The CPU controls and assist remain available.
- During the transition from Chase to Times Square, three frames lost pixels where both heroes fell across the same rows as the flying enemy and flames. Even the original layouts exceeded the scanline budget in co-op. Adjusted the tiles for fallen Venom and the flying enemy while preserving every visible source pixel. All three frames now match a reference with the sprite limit lifted.
- For future graphics work, run tests/scenes27.py and tests/menu261.py when changing layouts. Check hard-coded sprite tables and partial sheet uploads as well as the normal pose renderer. A full uninterrupted campaign and physical console validation remain open.

---

# Maximum Co-Op v0.26.1

The v0.26 combat repack changed Spider-Man's standing pose $60, including two 8x8 pieces. Menu DMA loaded the new sheet while its sprite table still described the original tiles. The build now generates positions, tile indices, mirror offsets and size bits from the same repacked pose descriptors used for gameplay. Venom's $14A pose remains unchanged.

---

# Maximum Co-Op v0.26

The Deep uses action $30 on a left sprint. The old $38 check limited the camera to two pixels per update for two runners moving left at four. GroupFollow checks signed horizontal strides instead. It retains the midpoint filter and protects the trailing player on both sides. The Lab and Climb retain their own follow logic.

Alleyway now reuses the two hidden assist slots in the last arena. Mixed 8x8 and 16x16 pieces reduce wasted scanline fetches on 14 poses. The especially expensive 33-piece Venom attack has a bounded draw path for both horizontal orientations. Clipped strips take vertical position directly from $68, fixing a one-pixel offset when X crosses zero. An enemy whose slot has gone inactive loses the HUD target timer immediately.

Next investigate remaining scanline overflow with all six fighters at the same depth. Compare the 12 matched snapshots with a fresh cold boot in both hero orders. Check a mixed-speed player pair and CPU navigation on leftward routes. TESTING.md and PERFORMANCE.md describe the test coverage and limitations.

---

# Maximum Co-Op v0.25

Reproduced the Alleyway heart reading enemy letters on v0.24. A fifth distinct pickup after four cached graphics fell through to the error handler and used tile $8044. The cache now checks live owners on a full miss. The same test reached the level exit with a valid $0048 heart on Snes9x and Mesen-S.

Repacked 18 combat pose IDs including aliases. The builder checks composited pixels against the source, keeps the existing actor bounds and regenerates the draw plans. The fast path writes coordinates and tile attributes in separate passes using adjacent deltas. Clipped large fighters also have generated edge routines. No changes to enemy spawns, health, hitboxes or AI.

Next investigate the residual scanline pressure when both heroes are down or six fighters stack vertically in the same band. See PERFORMANCE.md for the four-boss stress test. Compare fresh runs as well as short state replays because game timing changes the fight. Test two human pads and both lead orders on hardware.

---

# Maximum Co-Op v0.24

Reproduced the Climb report in v0.23 by swinging both heroes, releasing and switching P1 to CPU. The swing uploader at $82:AC30 overwrote the CPU and cap tiles every update and left stale web pieces after release. Both HUD rows now live between the ten pause columns and P2's web. The original third chain also overlapped the first half of P2's enemy panel. A quick B release followed by left + A while two lines retract reaches that slot.

The pause pose referenced eight small tiles beyond the letters. PausePose draws just the five letter sprites in duo. The survivor handoff left the assist digit at X $20 under the portrait. Restore the X coordinate and attributes before the engine updates just Y and the digit.

Next check the rare overlap of three chains and the $0802 attachment in a crowded fight, plus effects requesting twelve columns. Reserving the two new HUD columns leaves ten for transient art. No gameplay actors were removed. See TESTING.md for replay commands.

---

# Maximum Co-Op v0.23

Reproduced floating Spider-Man tiles and two digits in the Fantastic 4 Lab gun scene with CPU Venom. The native HUD refreshes 32 of the 40 reserved slots. A single CPU leaves slots 38 and 39 for world graphics. The native assist count also rewrites slot 32 at $82:D6C3, even after the handoff. ParkHUD now retires the eight trailing objects and pending panels on script entry. In the parked Lab scene it also hides the front 32 and Status keeps slot 32 hidden. Scripted actors and dialogue still use their own slots.

The original comparison at $85:C536 uses the enemy type's own threshold, inclusive. Green uses palette index 9. Extend the lookup through 80 for Carnage, retain separate rows for two-line names and cap the red span at 48. The CPU label upload now includes copies of both original cap tiles and runs regardless of the CPU mask. The six player segments keep the same flash masks and sprite budget.

See TESTING.md for the near-KO case. In the stress replay, CPU Venom respawned seven displays before Muzzoid reached zero. The issue also reproduced with controller input alone. The precise source of the final point of damage was not verified. If a similar artifact appears elsewhere, inspect slots 32 through 39 and the native assist count before changing the actor allocator.

---

# Maximum Co-Op v0.22

Fantastic 4 Lab ($1A) uses action $30 with a four-pixel stride. GroupFollow previously required both players to be in $38 for that speed. On v0.21 the successful Venom jump could finish 64 pixels left of the viewport. LabFollow now uses midpoint error and clearance at the trailing edge to allow up to four pixels per update while moving or airborne. The native trigger at $85:CB02 is unchanged.

The native room $36 exit restores P1 after Setup, leaving the partner at X $0970. On the returning Lab checkpoint path, LabReturn now places P2 at the same Y and depth, 40 pixels to the right. No actor or inventory is copied over the returning partner. Direct bonus starts and inserted rooms have a separate routing path.

See tests/lab22.py and tests/results/v22. The next useful checks are other native secret exits and a death inside the Lab bonus. Avoid applying the Lab offset blindly to other maps, especially vertical ones.

---

# Maximum Co-Op v0.21

P1 Select switches P2 while paused. P1 L + R + Y together during pause returns to setup. The pause animation now keeps both scores and CPU labels visible. Active gameplay controls are unchanged.

Restored all five dumpster columns. The renderer checks visible extents, batches sprite size bits at horizontal edges and combines tile attributes once per eligible pose. The engine skips redundant player data writes, avoids the slow path for unchanged poses and verifies the rooftop solid list prefix once per tick. Enemy spawn data and cadence are unchanged.

Both Standard campaigns returned to setup. Next investigate lossless ways to relieve scanline pressure around the dumpster. Splitting partially transparent last pieces saved only one overflow display in a trial and was left out. Keep the native art and enemy roster. Keep $1F58 free for the sound queue. A development build that reused it stalled during a Street music change. The release uses $7FF0DC.

---

# Maximum Co-Op v0.20

Moved the mod credit below the controls and version in a smaller, muted font. Checked all five menu selections in Snes9x. No gameplay changes from v0.19.

---

# Maximum Co-Op v0.19

Menu spacing only. Arrow positions and highlight width now accommodate the full 1P Original label. Verified all three play rows visually in Snes9x and launched 1P Original. No gameplay changes from v0.18.

---

# Maximum Co-Op v0.18

HUD fix only. On the last-life handoff the stock HUD copies 32 objects, leaving eight co-op slots reserved. SurvivorHUD hides the leftover target and CPU sprites once, clears their size flags, timers and pending transfers, and requests the stock assist palette. Solo play can then reuse slot 32 for the life display. The CPU mask remains available for controller routing.

Run tests/survivor18.py CORE ROM HERO with HERO 0 or 1. Each test seeds shared assist inventory at Fantastic 4 HQ, waits for both enemy panels and forces the CPU life count to zero on either side. Both hero orders passed 240 post-handoff frames per case in Snes9x. See tests/results/v18. This focused test does not cover a whole limited-lives campaign.

---

# Maximum Co-Op v0.17

The two-player default now needs just one controller. Use Select on pad 2 after both heroes enter to play with a friend. The setup screen groups the three play modes, shows only relevant settings and keeps Lives and Level below them. Start works during the opening logos after the native sound setup. Holding it from reset works as well. Both ways out of the ending reload the original title sound bank.

## HQ and HUD

The solo portion of the HQ intro drew the selected assist with sprite palette 2. Restoring the partner overwrote that palette, leaving the center icon tinted like the partner. ScriptGate now clears the old display jobs, invalidates both target panels and requests the current assist again after restoring partner colors. Signed HP below zero is clamped before the portrait cache check so a defeat cannot match the uninitialized HP marker. The intermittent enemy bar report was harder to isolate. The HQ regression compares both visible panels against ROM data during combat.

## Validation and next steps

Two uninterrupted Standard runs with Spider-Man leading and unlimited lives finished and returned to the menu. One used a scripted pad on each port, the other supplied input on port 1 alone. The first attempts with a CPU partner missed the Climb swing and stalled at New York Street 2. Changing only the test player's inputs cleared both. See TESTING.md for the 18 HQ runs, four finale runs, startup tests and level checks.

Next test limited-life continues, other branches and repeated helper summons when enemies compete for all available sprite palettes. Earlier release tests that assume two manual controllers must tap Select on pad 2 at the start or use the v0.17 drivers.

---

# Version 0.16 · Continuous campaign, CPU switching and cross-player grabs

Cold boot ../v0.16. Source archive ../MaximumCoOp-0.16.zip. Work copy run16.sfc. The controller-only Standard campaign driver is tests/campaign16.py. Start with the release SFC on the Snes9x core in work/snes9x. Use a fresh boot. An older state can bypass initialization and invalidate the test.

- Completed a continuous Spider-Man-first Standard game with Unlimited lives and two input streams. The route includes automatic Chase, Police Station bonus $3C and both finale fights. It skips the ending and reaches setup. See TESTING.md and tests/results/v16. The driver uses movement and targeting from live WRAM. Climb is sensitive to timing. Face the new wall before the X swing, catch with Up and keep both players near the same X when climbing the left building. At Prospect Park begin by moving left. Back off from hesitant offscreen entrants on both sides in Police Station and jump if the barrels block movement. These were input problems in the driver, not proven engine locks.
- Both controllers start manual. The player-specific Select toggles persist across stages and scripts. Do not enable the AI while a recorded sequence owns the actors. Test solo Select navigation separately. The HUD uses four existing reserved objects. See MEMORY_MAP.md. Pre-0.16 test drivers that used menu Y need gameplay Select instead.
- In New York Street, a hit on the other player's grabbed opponent could inflict damage but leave the holder in $0138 after 700 frames. Check the opposite $96 in RecordHit. At $85DD70 check the opposite $94 for a rescued hero. Finish a matching release before the owner's next early tick using the stock throw recovery or rescue reaction. Player addresses remain relative to the current exchange. The Rooftop 2 test catches Doppelganger $804E holding P2.
- Prospect Park's opening script overwrote both P2 palette copies while parked. Restore $0490 and $0690 from the selected hero on script release and request an OBJ palette refresh. Watch for other actor sheets sharing these colors during assists.
- Next work should cover an unbroken All Stages route, Venom-first forks, limited lives, two-player web pulls into throws and repeated assists during late boss fights. The bot is a nearby combat partner. A human still leads traversal and selects routes.

---

# Version 0.15 · Finale, rooftop falls and scripted assist recovery

Cold boot ../v0.15. The clean archive is ../MaximumCoOp-0.15.zip. Work copy run15.sfc. See TESTING.md for controller-only runs and fault injection.

- src/finale.asm hooks $81A657 and $85DB49 to remove only tag stock ($0B28) before cycling assists. Zero both tag life reserves ($0992 and $7FF040) in co-op on $32 and $34. Test !Count because the script parks the second actor and a survivor can still reach the finale. Keep the opening scripted double. On release, derive actor types from $09A8, which belongs to the active port. A LakeSnes trace caught the later grant in P2 context around tick $06E0. Using !Hero here reversed both types after the exchange.
- Final comic $1D72 = FF52 on $34 scrolls the last text out near $0AB6 = 03A0. At 03E0 take the Start path. The terminal next ID FFFF now enters the mod menu through $82EA8B, resets player state and scores, and reuses the new-game and stage loaders. Earlier comic pages remain manual.
- Rooftop 2 injected $805C below the playfield with exactly zero HP. It remained active after 350 frames and blocked the remaining count. RoofEnemy now checks the $4000 defeat flag in actor +$27 so zero HP can still trigger the native death routine without restarting an existing defeat.
- Alleyway FE13 can wait forever on a stale negative $0B16. Reuse $7FF0B8 for the first request. Only recover after 540 gameplay ticks in co-op when no live $082A occupies $09C6, and return to FE18 to summon the second helper normally. FE34 keeps its own reset timestamp.
- Exploratory probes found no sustained respawn stall in the ten-stage KO sample. Avoid relaxing camera bounds without a reproduction. Next check continuous campaign transitions and traversal on San Francisco and Prospect Park. Basic input drivers stalled at terrain there. Backing off let offscreen waves advance in New York Street 2 and Police Station, but the driver did not finish them. Check Fantastic 4 Lab's alternate entry into secret room $36 with Venom first. No confirmed new lock in those four unfinished routes.

---

# Version 0.14 · Alleyway scripted assist recovery

Use ../v0.14 or the verified clean rebuild of ../MaximumCoOp-0.14.zip. Cold boot and choose Alleyway on the Level row. Work copies are run13.sfc and run14.sfc.

The co-op report involved the stage stopping after the scripted assists. On 0.13, replacing pose $04B2 with $04B0 as its hold timer approached ten reproduced a missed clear. The helper disappeared and $1C5E remained at FE34. The original trigger in the player's session is unknown.

src/assist.asm stamps the second summon request at $81FE2D with game time $A0 in $7FF0B8. At $81FE34 in co-op Alleyway, use live helper type 0828 state 4 and the existing countdown. Restore a null pose and its cache entry during that hold. Early tests showed that restoring only the current pose could still fail with Venom first. If the cue is missed, accept completed assist status after 300 ticks, or recover a stalled final assist after 540 gameplay updates. Both options reuse the native stage clear and refill at $81FE45. A pending exit has priority. The script remains on its normal path for solo play.

See TESTING.md for controller runs and explicit fault injection. If further reports occur, capture $1C5E, $0B16, $09C6, $A0, $7FF0B8 and $0A10. The timeout is local to FE34. Earlier combat, the first assist and manual helper requests do not arm it.

---

# Version 0.13 · HQ, Chase, shared running and partner timing

The 0.12 level selector is included. Cold boot v0.13 from ../v0.13. Work images are run12.sfc and run13.sfc.

- HQ stage 18 keeps bit 0020 of $0A82 set when its input list ends. At $1CFA = DC0A and countdown $1CF6 = 0, ScriptGate restores the pair and schedules 20 updates of P2 running in from behind the left wall. $7FF0B2 counts this down. Requeue both portraits when a script releases P2. The HQ release only runs if a partner was parked.
- The Chase entry for Venom at $84C375 previously pointed to an empty animation. Use $D3AE to enter the standard wall grip so the player's native swing tables are used. Keep Chase solo until Times Square. 1P Original retains its story identity.
- GroupFollow takes a four-pixel sample when both grounded heroes are in state 0038 at full speed in the same direction. The normal filter, edge conditions and stops remain.
- ScriptPose translates the shared prone and recovery frames A8 and 66, plus wall steps 2, 4 and 6. The separate Alleyway exit write is also hero-aware. ScriptPose lives at C08800. Keep C08D00 free for LinkedEnemy.
- Attack input pulses every eight updates instead of four. The heading and turn cooldown at $7FF0B6 and $7FF0B4 limit immediate horizontal reversals. Keep native wall traversal responsive. No new enemy scan.
- Recheck long Alleyway fights near props, late game transitions and actor-specific pose overrides in grabs and assists. A full unassisted clear is still unverified. See TESTING.md for the matrix.

---

# Version 0.12 · main menu level select

The fifth row picks a starting stage. New York Street remains the default. Left and Right cycle the list, and L and R work from all five rows. Confirming the Level row returns to the last configured play row, initially 2 Players. Confirm on the intended play row to launch.

The list follows All Stages order and appends six bonus rooms. Scripted sequences retain native behavior, including the Chase recording and credits. IDs 24, 28 and 2E are internal interstitials. The entry table and level strips come from LEVELS in src/menu.py. Menu scratch words $1E2A and $1E2C are cleared on launch. Extra menu maps start at $C3D000 and the level strips at $EFDC00. No per-frame gameplay hooks were added.

A fresh bonus launch lacks a saved host checkpoint. Restoring it as a native secret could reset the game. The menu now seeds the completed host record at $1F32–38 and Cleared uses it in all modes. Bonus 4 and 6 share Police Station. In All Stages, completing either directly enters the other before Manhattan Rooftop. Normal secret triggers are unchanged.

See TESTING.md for launch and transition coverage. Future testing should include full late-stage runs from direct starts and natural completion of the combat room in Bonus 4.

---

# Resume here · version 0.11

Use ../v0.11 for ROM and BPS and ../MaximumCoOp-0.11.zip for sources. Cold boot, CRC32 2CD75CE6. Work copies are run10.sfc and run11.sfc.

- Highlight 2 Players and press Y to toggle P2 PAD and P2 CPU. Both solo paths and the ordinary second controller remain available. If the CPU is the only survivor the first controller operates it. The second player's role and stage identity stay intact.
- partner.asm uses the distance calculated by Assign in P2 context every fourth tick. It submits pad inputs through Enter before the player swap. Offscreen targets, projectiles and defeated actors are ignored. A zero-HP Mike on Street still walked and attacked. Use the native negative HP and $4000 defeat tests. Wall crossings mirror the leader and a separate hit on Climb requests a re-grip.
- tests/results/v11 contains the input-only openings, crowd runs, timing logs and handoff regressions. See TESTING.md for flags. All four CPU and four PAD routes reached both church bosses. No full campaign verification. Matched Street counters were identical. The heavier CPU runs lost five updates versus PAD in 1,300 displays. Old timing snapshots have $1E1E set to the old title cursor, so explicitly clear it for PAD playback.
- Next test separation when only one hero falls during Climb, steering around Alleyway props, late bosses, and either port exhausting its lives during an assist. The CPU uses melee, follows traversal and leaves assist selection to P1. Some alternate replay timings lost a partner before the church.

---

# Resume here · version 0.10

Use ../v0.10 for the local ROM and BPS, ../MaximumCoOp-0.10.zip for source and patch. Cold boot, CRC32 D8F0F852. Use work/run09.sfc and work/run10.sfc for comparisons.

- With both heroes punching on Street, $81A18C used to clear every enemy's +02 bit $0800 as soon as either hero changed action. The other hero could land the same pose every six updates. combat.asm isolates the marks, swaps $0950, migrates a survivor's marks and limits move recovery to the attacker's 21 entries. Original damage lookup and scaling still run. Against $80C6, Venom's Y string matched 6/3/6/10 and Spider-Man's 4/2/4/8 on both ports. See compare10.py and combo10.py.
- $81829C already toggles $19F3 at charge 21 and 24. Exchange now keeps one mask per player and DuoHUD uses each mask. The partner upload includes two shadow tiles at $03/$13, with the right edge mirrored. Handoff restores stock tiles and the palette mirror, then requests a CGRAM refresh. speed.asm uses a lookup for signed movement decay between -128 and 127.
- See TESTING.md for successful opening delays and assisted Rooftop 2 entry. All four input-only openings reached both church bosses. A partner died there in each run. Several alternate timings lost lives or stayed near the Alleyway edge. The 48 Street trials did not trip the counter stop detector. See PERFORMANCE.md for the mixed results.
- Next compare matched Street waves, investigate stalled pursuit in Alleyway at $1C56 = $45/$5C and the last Street wave, test special hits and throws, and get both players through church and the later campaign. Check actor-slot reuse during long moves, a final KO during a shared grab and visuals after long pauses. Old 0.9 save states do not have the new masks or tile layout.

---

# Resume here · version 0.9

The latest local ROM and patch are in ../v0.9. Use ../MaximumCoOp-0.9.zip for source and BPS. Cold boot. CRC32 887C7A1D. work/run08.sfc and work/run09.sfc are the before and after binaries.

- In 0.8 a Rooftop 2 fall while Doppelganger held a hero left that hero in $0180 even 449 displays later, after slot reuse. CheckGrab in links.asm runs before the port's early actor pass, checks $96, $94, active flags, HP and defeat flags, releases both links and restores control. On the three rooftops it brings a carried hero below the roof back to $0190. Using falling state $58 at ground height left attacks disabled, so use $28 there.
- speed.asm verifies four stage $06 boxes once per update ($7FF0A2) and tests their narrow axes first. Changes in geometry or slot order take the general path. combat.asm marks the two possible P2 helpers directly. See PERFORMANCE.md for mixed segment results.
- tests/grab09.py CORE ROM HERO uses assisted Rooftop 2 entry and waits for a real grab, then forces a fall or removes the attacker. Both ports cleared both references and resumed punches by index 6 without spending a life. tests/roof07.py CORE ROM 0 --delay 1 and the default hero 1 run cleared this stage with both heroes surviving. The older hero 0 replay saw Carrion latch onto a different port. Some alternate timings lost a partner or timed out.
- Controller-only opening05.py CORE ROM HERO MODE --v07 --v09 reached both church bosses for 00, 01 and 11. For 10 add --alley-delay 5. The original timing lost P2. The Spider-Man All Stages test jumps past a dumpster where the direct pursuit script previously got stuck. menu08.py and both web07.py runs passed. Logs in tests/results/v09.
- Continue beyond The Hall with both players. Check late stages and survivor handoff during grabs, compare the $06 segment at 700, and review the alternative Rooftop 2 run with --delay 3 that timed out after losing P2. Neither a full campaign clear nor slowdown-free play has been established.

---

# Resume here · version 0.8

Use ../v0.8 for the versioned ROM and BPS, ../MaximumCoOp-0.8.zip for distribution. Cold boot. This pass changed the title, menu and life rules only. The menu shows Mod by XeroShinobi, uses a static header and 32 lower maps. 1P Original clears !Magic and !Mode so native setup and story choices own $09A8. Shared engine patches remain. The life toggle uses !Count on the menu and reuses $1E38 after launch. Both normal and scripted life deductions are gated. Do not use $1F58, which is live engine memory.

tests/menu08.py CORE ROM checked all three play rows under both life settings with 1 HP injected before normal enemy attacks. Both co-op lives dropped from 3 to 2 on Limited and stayed at 3 on Unlimited. Assisted story transitions verified both choices at $0A, $12 and $20. The late Venom branch shows the native Spider-Man scenes before returning to Venom. See tests/results/v08/menu08.log. Full campaigns and the scripted retry debit remain untested in this version.

---

# Resume here · version 0.7

The current local test ROM and BPS are in ../v0.7. Source and patch archive in ../MaximumCoOp-0.7.zip. Start from power-on. The supplied US ZIP remains untouched. CRC32 23B814E0, SHA-256 5f16dce0b89d369c4d276f183c17435884c5cde5e8eaa00b93f5261ae4b89506.

## Changes from ba3f851

- In Street, walk right together for 85 displays after smoke.start, wait 76, tap A on both for three displays. $0806/$0808 action 1 can lose its +49 link when another shot replaces it. The discarded actor used to survive its target and keep its owner's $099C. WebAudit now retires just that displaced shot. Pause copied 16 columns over the four P2 web columns. The five pause sprites need ten columns. PauseTiles copies those ten in each row. Tests compare actual graphics memory before and after resume.
- In stage $1C, Demogoblin used to leave his glider as far out as $036B and land on the inaccessible $0280 floor. Approach delays his dismount decision until over the building. RoofCheck uses both heroes' and opponents' half-widths below the $0186 rim. The $0142 and $028A inner faces came from $400B and $400C. Deep falls on $06, $1C and $26 trigger the enemy's own lethal reaction ($85DDB4 and $81C4EA with $22), leaving release and wave accounting to the engine. Limited to two active players. No checks against the camera boundary.
- Found another cause of false falls during Venom-first Rooftop 2. With P1 held by Doppelganger and Carrion grabbing P2, $82CC70 read P1’s pose $019A and the $D427 anchor. Carrion went from Y $015E to $01F0. LockTarget and Latch in links.asm retain the attacked port during $FC09 and apply that hero's pose and facing after the swap. The invalid anchor uses a standing head offset. At display 1159 of roof07.py with hero 1, Y is now $0135. This prevented a false KO.
- Solids tests the live dimensions directly and writes the complete response box only on overlap. Keep the separate $0C23 test. BuildDepth folds in fixed slot addresses. The climbing call at $82BB07 enters at $82BB21 with X=$0BAF. Hooking $82BB1E broke Climb in an intermediate build. The final version preserves both entries.
- See TESTING.md and PERFORMANCE.md. Local work/run06.sfc is the previous binary. work/test.sfc is the 0.7 candidate. The work directory contains private debugging states and tools. Rebuild from source before starting another change. Keep previous output versions separate.

## Next checks

Try manual Mesen-S play at both rooftop edges, especially throws toward the rim, grabbing a jumping player, losing the partner during a fall, and the last enemy in a wave. Test the stage $06 scripted exit after a forced fall. Probe the $06 heavy samples at 500 and 700, plus the $08 opening dumpster sample. Verify the late campaign from an unassisted start. Retain the remaining camera, swing, palette exhaustion and survivor tests from 0.6.

---

# Resume here · version 0.6

Use ../v0.6 for the current local ROM, patch and screenshots. The source package is ../MaximumCoOp-0.6.zip. Start from power-on. The clean source ZIP remains untouched. SFC CRC32 0CF642B3 and SHA-256 500b74dcaa3d2b39486735063e6025738e9d6ced9fd7a1669e663a6811a284fc.

## Changes since edf893d

- The supplied clip shows P1 Venom going up alone while P2 Spider-Man stays on the ground on the far right of Alleyway (stage $08, camera $0500), around 37–39 seconds. At $82A1EF the second hero's ground collision $000C overwrote $1AA2 before P1 tested it at $819A7B. This masked Up through $0AFE and alternated $F0 and $F8, repeating the first 14-pixel stride. src/climb.asm now retains one previous collision result per player and src/main.asm handles reset and handoff. Normal stride, jumping, wall checks and Climb physics are unchanged.
- Actor types $8014 and $801A used the same tiles as P2's health/name panel and web. Moved the full P2 target and bar refresh out of the four pickup pairs. The life counter uses small digits so the native big-lives upload is skipped during co-op. The second web gets the last four columns of the temporary effects page. Tried $0B first, then discarded that change because it conflicted with $081A during the partner summon. The final patch marks four of sixteen impact-effect columns occupied at setup and at allocator resets. Large simultaneous impacts may show fewer decorative effects.
- Cold controller-only comparisons are in tests/results/v06. In work, run tests/opening05.py with DLL, ROM, 1 0 --alley06 for the targeted checks and with DLL, ROM, hero, mode, --v06 for the opening. For the old run05.sfc use --alley06 --baseline. The --v06 flag uses a four-display P2 punch offset in Venom All Stages. The earlier two-display bot lost its lives. The stage physics were not tuned to the bot.
- Compare play00/pickup.png (0.5) against play10/pickup.png (0.6), plus climb0-100.png. Copies are in ../v0.6. Use fresh states from the current build. Older debugging saves and partial candidates are unreliable.

## Next checks

Recheck on Mesen-S with the user's exact inputs. Investigate vertical camera separation when P2 climbs alone, as the camera can still stay with P1. Test the third swing anchor against tile $26, the P1 arrow transition and prop effects when the impact pool fills. Continue the church and later-stage tests in the prior notes. No full campaign clear yet.

---

# Resume here · version 0.5

The latest test image and BPS are in ../v0.5. The distribution archive is ../MaximumCoOp-0.5.zip. Start from power-on with the supplied US image or build from the original ZIP as in BUILD.md. SFC CRC32 35026784, SHA-256 21af73b8d7d4efd01cb26d0edd8452c727606c9ccc713ea67f185b88a9998cce. Do not use old emulator states for normal play.

## Changes from 5bb1877

- Added poses from bank $88 and larger 16 × 16 sprite groups to the drawing generator. Expanded clipped plans for Shriek and large props. Idle $2004 overlays skip their exchange outside Street as well. The two HUDs fit in 40 objects again, leaving 88 for combat. In duo, pose $536 uses four centered columns and drops a trailing zero entry. Its hitbox and throw logic are unchanged.
- Fixed two observed Rooftop stalls. When Shriek loops through phases 0,1,2 without reaching 3, a pending $09B4 bit $2000 can now receive the stock signal during phase 2. During the scripted finale both players take the initiating actor's mark once. This prevents the script from waiting on a hero outside the projectile path. Test transitions during simultaneous throws and partner knockouts.
- src/assist.asm intercepts $82D6B5, where even selecting a helper used to replace OBJ palette 2. Select an unoccupied palette from 7 through 3 and protect the hero palettes. At pose arbitration, move the summon and $0844 clone into a free $400-word range below $1E00. Full occupancy temporarily suppresses helper art only. The helper remains active. Verify color reassignment if a spawn reuses a borrowed palette. Both hero orders passed 9 injected inventory tests including slot 2, Cloak.
- src/hud.asm tracks direct hits in the acting port's context at $81C07A. Each target stays for up to 150 HUD updates. Both panels read the same live HP if they refer to one opponent. The VBlank path queues full panels separately and can update two resident bars together. src/hud.py generates compact names, scale lookups, face pointers and bar art. The P2 score is kept through stage initialization. The solo ground shadow gives its tiles to the partner portrait.
- See TESTING.md and PERFORMANCE.md for measurements and limitations. Snes9x reached the two-boss church fight with both players in all four configurations. The four runs stopped at the end of concurrent play in The Hall. They do not demonstrate a church clear.

## Next pass

1. Use tests/opening05.py from power-on. Extend the church test to handle survivor port changes and finish The Hall. Focus on overlapping horizontal knockdowns. The line limit still trips in 38 of 100 displays in the load0ab300 sample. Compare clipping and the OAM high table against stock poses. Test a carried and airborne dumpster in addition to combat next to one.
2. Direct punch scores and simultaneous bars passed tests/hud05.py. Check the owner of thrown-object, assist and delayed projectile hits, pickups, a shared KO, score rollover, continue and stage rewards. Check $26/$36 tiles with the third swing anchor. Check the one special-name code $4F currently rendered as a question mark.
3. Repeat assists under full enemy occupancy and while webbing. Check icon colors if foes spawn after selection. Verify the other special effects still own their destinations. Use tests/assist05.py with the LakeSnes probe. It forces entry to Times Square and injects stock. Only the normal Snes9x opening tests prove unaided entry through The Hall.
4. Local work folder contains run04.sfc, test.sfc, boss5.py, load06b*.state, load08b*.state, load0ab*.state, the .keys tapes, helper-*.png and v5full*.log. Keep saves, ROMs and extracted game art out of Git. The performance script only uses specific 0.4 starting points. Avoid load06b0 and any mid-instruction return into changed code. Recreate fresh checkpoints before investigating a live failure.

---

# Resume here · 0.4 development checkpoint

The current local ROM and BPS are in ../v0.4. SFC SHA-256 5bbc6879c65e376fd1b2567d2df70d1b989c70666ce47eddb8d1906baa6ec9ae, CRC32 3F6A94D9, checksum 840C. BPS SHA-256 2d5fd3c0e577ff529d831ce710d9a808176955b481cdc3e20f1582482d158e7b. Rebuild as in BUILD.md from the original US ZIP. The 0.3 notes below and other versioned results are historical. Never load a 0.3 state to play 0.4.

## Changes since 449dac7

- Venom-first slowdown. The old trial 8 stall occurred after hit freeze expired. Profiling showed expensive edge clipping, vertical flips, sorting and repeated slot iteration. src/optimize.py and draw.asm now handle mixed 8/16 pixel pieces, four orientations and per-piece clipping. Vertical edge cases still use the native path. speed.asm merges overlap scans at $818195 and accelerates $82BBB1 insertion sort while retaining the native overlap order. combat.asm unrolls $818336 and skips irrelevant dispatches. No enemy or damage reductions.
- Climb. In effects.asm, $81CA42 increases the minimum spawn wait from 40 to 480 logic ticks only for $007A entries in stage 04 with both heroes active. Holding Up brakes knockback and permits a native wall test even when both heroes took damage. In climb.asm, $81FD78 now lets either climber trigger the roof at Y below $0170, states $E8 through $11F. Previously P2 could sit at $148 forever while P1 was stuck across the gap. The exit script uses P1's slot.
- Incorrect webs. $81BA03 routes P2's attack and shield graphics to $0460/$0560 with palette 2 instead of overwriting P1's $02A0/$03A0. In development snapshots, Right+A fired different colored attacks in both orders. Swing lines use separate chain records. HUD portraits now use the actual identities and $1F2E schedules native graphics from $AAA2B2 and $AAA332 at VRAM words $0000/$04E0. Check for shared HUD transfers later in the game. P2 taking over the primary slot also copies its colors.
- Timing comparison in tests/venom.py. Run with the same Snes9x DLL as TESTING.md, then the 0.3 SFC and capture argument. Repeat with 0.4 SFC and replay. It restores 17 controlled 100-display segments of Venom-first Standard trial 8. The counter advanced 1,345 versus 1,621 times in 1,700 displays. Missed updates fell from 355 to 79. The old worst block at 200 dropped from 45 misses to 1. The new worst is 22 at 600. Inputs match, subsequent enemy behavior can diverge. This includes hit pauses.
- On the current binary, 240 adaptive Street trials ran 408,000 displays with zero detected locks and 409 unchanged counters. Do not compare that aggregate directly to 0.3. The Venom-first starting scroll changed to 1152. Forced stage loads reached 34. Hardware and full campaigns remain untested.

## Immediate next steps

1. Use tests/opening04.py for the most recent power-on test. From work/play00 run python ../../outputs/MaximumCoOp/tests/opening04.py ../snes9x/snes9x_libretro.dll ../run04.sfc 0 0 and repeat with the other three digit pairs. Logs in tests/results/v04/reopen4*. All passed Street and Climb using identical pad masks on both controllers. Venom-first reached The Hall both ways. Spider-Man Standard reached Alleyway and got game over at step 4251. Spider-Man All Stages was still on Rooftop after 5000 displays, P2 in $10 and P1 in $68. Inspect $8048 state, $1C58, $1E26, $94/$96 and $7FF058/F05A after the last boss hit. Determine whether the script can advance without changing inputs. The late-stage route checks in routes04.log used forced exits.
2. The earlier tests/open4tmp.py run (open4x logs) lost P1's last life in both Spider-Man-first boss fights. Port 2 was the survivor ($1E1C = 2). In work/r04.py the bot then kept using the defeated record to steer. Read P2 from the primary slot after handoff. Work/opt4.py found two successful Rooftop exits in snapshot trials, but the All Stages case did not repeat from cold boot. Generate fresh snapshots from this exact build before investigating. Keep generated snapshots local.
3. Make the current Climb route and updated lightning test permanent in tests/opening.py once verified. Retest 5–10 display variations, both ports arriving first, concurrent lightning and knockout. Old --respawn timing is obsolete. Count bolt spawns on the same controller sequence in both builds. Test forward A, A shield, X swings, different directions, grabs and assists for visual ownership and VRAM conflicts. Inspect work/ screenshots newshots0.png and newshots1.png.
4. Keep work/before04.sfc (0.3), run04.sfc (0.4), street-fixtures/venom, work/perf6.py and hit03-600.sav local. Recheck the four matched.py cases plus tests/crowd.py DLL ROM hero mode 60. Target the 600 block next. Inspect OAM equality against the native draw path in clipped poses. Update release docs once tests are complete.

---

# Historical checkpoint · development build 0.3

Read README.md, KNOWN_ISSUES.md and TESTING.md before making changes. The project is a Git repository in the working copy. The ZIP is a source snapshot. Source under src is authoritative. Rebuild from a clean image following BUILD.md and run the controller-only test before and after changes. Preserve the user's original ZIP.

## Milestone status

| Milestone | Status |
|---|---|
| 1 Analysis | Partial. US image verified, main hooks and level graph mapped, timing captured. Full collision, decompression, HDMA, save and script audit open. |
| 2 Character independence | Menu identity separated from route. Opposite assignments tested at route boundaries. Full persistence audit open. |
| 3 Simultaneous prototype | Demonstrated on stock Snes9x and bsnes. Two separate ports, opposing movement, jumping and attacking. |
| 4 Combat | Partial. AI assignment, native combat, damage, last-life handoff and shared continue exercised. Street web and grab locks fixed in the observed cases. Remaining effects need coverage. |
| 5 Camera and stages | Partial. Both players entered The Hall. Climb camera, web lines, recovery, respawn and Alleyway landing tested. |
| 6 Performance | Partial. Fast emitter and unrolled exchanges implemented. Paired Street timing improved from 13,028 to 14,104 updates per 14,400 displays. Venom-first spikes remain. |
| 7 Menu and HUD | Implemented for the opening tests. Portrait art, old intro, effects and continue edge cases still need work. |
| 8 All Stages | Merged path and six rooms loaded in sequence under forced exits. Unique boss and ending coverage outstanding. |
| 9 End-to-end testing | Open. Eight opening configurations passed. No full campaign or hardware tests. |
| 10 Release | Development BPS built and reapplied. No final release certification. |

## 0.3 checkpoint

The first-level crowd report was reproducible on bd60cc4 (0.2). The three detected stalls in 120 trials included an enemy reusing a released web slot and an opponent changing owners mid-grab. Saving the hit iterator alone did not resolve the ownership problem. Pinning grabs still left two-strand pulls vulnerable. See DISASSEMBLY_NOTES.md and src/combat.asm for the $818339, $85BEC5, $81B67E and $82AB5E guards, the $94/$96 and +$4B checks, and the separate Rooftop fix at $8189C7.

All 240 Street trials passed on 0.3 with 472 displays of multiple enemy HP decreases. The four opening runs passed through entry to The Hall. Forced loads reached 34. The binary is still a test build. No physical hardware or end-to-end campaign run. Follow TESTING.md to reproduce the paired and adaptive runs from the verified builds. Keep the 0.2 archive for comparison.

## Checkpoints and lessons

- 65ba227 introduced the two player contexts and tile scheduling. 639728e added the menu, HUD, targeting and branch changes. b5f20eb added the fast renderer, script parking, room insertions, survivor and build checks. f9c36f0 is the 0.1 baseline. 0b16ca1 adds the Climb and web hooks. The 0.2 checkpoint also fixes wall respawn, Venom's landing, zero HP at transition, a linked enemy stall and an unbounded HUD loop.
- The base game reads both pads, then filters and combines them. $82A910 separates those words. Held input alone missed native edge-sensitive attacks. Enter and Leave preserve both histories and the suppression mask.
- Reusing OBJ palette 7 broke in a room full of enemies. Using palette 2 fixed the observed recoloring. Check special indicators before treating it as free.
- $0A82 bit $20 marks a recorded sequence. Forcing Venom into the automatic Chase led to a stalled ground pose. Running the Spider-Man script and restoring the chosen assignment on the next stage passed. $1D48 remained $4000 after the second Manhattan demo, so the final guard uses $0330 bit 15.
- Build from clean and avoid snapshots across code changes. The assembly uses absolute branch destinations in the base ROM and generated code from the verified data tables.

## Next implementation steps

1. Reproduce the remaining slow stretch with tests/crowd.py on 0.3, hero 1 mode 0 through trial 8 (nine trials). Emit the index of the worst 100-display block and both input masks. Record $A0 changes, +$43 hit freezes, $1E26, $1E34 and the last PC around missed updates. Separate scripted hit pauses from time spent scanning boxes, drawing and transferring poses. Recheck all four matched.py totals and the longer crowd trials after changes.
2. Run tests/opening.py for all four co-op choices and its separate knockout case as in TESTING.md. Extend from the last Hall frame, where both players have reached state $38. Inspect the $804A encounter, track $0A10 and continue through the first choice with real controllers. Test both choices, Chase playback and the return of both selected heroes. Use a fresh boot on every binary change. Even small timing changes can alter enemy behavior and the test's input decisions.
3. Watch $0C23, $0C97, $0998, $7F:F046, $0B84 and $1E89 during concurrent special and grab attempts. Trace the native assist transfer near $82D3EB. Establish which effect data and graphics are live before reserving an alternate destination. Split helper ownership, then test both heroes against the same and separate targets.
4. Revisit $81AA61 and the native attack overlap callers for cases where the nearest-target pass misses a collision. Stress $94/$96 during throws and +$4B when both heroes pull the same enemy. Verify simultaneous releases and helper slot reuse. Add tests for rewards and simultaneous damage, pause and full wipes.
5. Use tests/walk.py to isolate each late map. Check 18, 1E, 2A, 32 and 34 first. Trace $0A10 and $0A8C from real objectives. Compare the two Standard branch scripts against the unified route. Keep fixture tests distinct from natural victories.
6. Profile the longest crowded stretches after each timing change. Instrument NMI overlap, update completion and OAM per scanline. Compare both actors' input edges and graphics residency under saturation. Then run the full eight-configuration matrix through the ending and test console and FPGA hardware.

See MEMORY_MAP.md for every allocation and DISASSEMBLY_NOTES.md for hook details. The 0.3 test logs are under tests/results/v03. The tested local ROM is one directory above this repository in v0.3. The earlier unversioned copy in outputs is 0.1. The correct clean image SHA-256 starts 964d2199 and this development image starts 0fcc5212.
