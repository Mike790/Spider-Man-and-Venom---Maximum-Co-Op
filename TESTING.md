# Validation · version 0.27.1

The pause_art.py helper decodes all 13 pieces from the native solo descriptor and compares the expected colors with a settled co-op video frame. The v0.27 control failed on 317 pixels in the two-target test. All 951 visible pixels matched in v0.27.1.

- Snes9x and Mesen-S passed pause21.py, climb24.py and survivor21.py with both lead characters. The latter checks the restored P1 name and healthbar bytes on cores that expose VRAM. Both cores passed menu261.py against v0.25.
- Snes9x passed arena26.py including the paused compact Alleyway HUD. Mesen-S passed five repeated pause and resume cycles on New York Street.
- Checks cover the settled sign in the tested scenes. No physical console run or full campaign replay for this hotfix.

---

# Validation · version 0.27

- Snes9x and Mesen-S passed pause21.py and menu261.py. Both also passed the populated two-target pause, CPU toggle, resume and last-life checks in survivor21.py and the active web lines in climb24.py. Tested both lead orders on Snes9x, Spider-Man first for survivor21.py and Venom first for climb24.py on Mesen-S.
- Snes9x passed arena26.py with the compact Alleyway HUD, lab22.py 0 1 0 --direct --near-ko --shot through the gun scene into Rooftop 2, and finale17.py with 1 1 0 and 0 1 1 through the final fights, full or skipped ending and relaunch. LakeSnes draw26.py passed 980 renderer cases.
- scenes27.py compared 11,360 Snes9x displays including the opening and both leads on New York Street, The Hall, Chase into Times Square, Fantastic 4 HQ, Prospect Park, The End and Ruined Boys Home. All matched the reference. This covers sampled sequences, not an uninterrupted campaign.

For the scene comparison, build the normal ROM first. From the repository root, create a separate local reference with the same tools and input, leaving the original sprite sheets and descriptors intact.

```text
python -c "import build; build.repack = lambda base: base; build.build()" BASE.sfc --asar ASAR --flips FLIPS --out build/reference
python tests/scenes27.py SNES9X_CORE NORMAL_ROM REFERENCE_ROM
```

Use the Snes9x libretro core. Only the reference process enables its reduced-flicker option. The test compares frame hashes with normal sprite limits on the candidate. Chase frames 1537, 1539 and 1541 with Spider-Man first exposed the missing pixels in the previous layouts.

---

# Validation · version 0.26.1

Run python tests/menu261.py CORE ROM V025_ROM with Snes9x or Mesen-S. This compares both character selections and all five menu rows with the cold-boot v0.25 screen, excluding the version label only. Both cores matched on all seven captures. The same check reproduces the v0.26 regression. The opening co-op gameplay frame after selecting Venom also matched v0.26 on both cores.

---

# Validation · version 0.26

Run the scripts below from tests with CORE and ROM pointing at the libretro DLL and built game. The LakeSnes tests instead run from the local probe directory.

- camera26.py CORE ROM passed on Snes9x and Mesen-S for solo and two manual pads with either lead. Double taps produced 32 pixels in eight settled updates on New York Street and 112 pixels left in 28 updates on The Deep and Fantastic 4 Lab. The Deep failed on v0.25 at two pixels per update.
- arena26.py CORE ROM passed on Snes9x with 2,918 completed compact HUD lists and 9,790 settled panel checks. It also pauses and toggles both ports on a temporary branch. The old build kept a 75-tick timer for a released record at $0D7F. Only OAM lists marked ready for upload are checked.
- alley25.py CORE ROM reached the exit on Snes9x and Mesen-S. Both recorded 684 displays with four bosses and 352 settled heart displays. The replay boosts hero HP and weakens earlier waves. Snes9x also passed --busy, which seeds any missing cache flags and the four owners.
- Snes9x passed both lead orders for level17.py with --hud (29 entries, including six assisted exits), survivor21.py, climb24.py and hq17.py with assist 2. It passed pause21.py, meters23.py and lab22.py 0 1 0 --direct --near-ko. Mesen-S also passed Venom-first Climb.
- draw26.py ROM ran 532 LakeSnes OAM comparisons covering both facings, clipping and nearly full lists. The old left-edge draw placed pose $21E one pixel high at X = -15. This test calls the assembled code in a temporary copy. The normal build verifies that repacking preserves the visible pixels.

These are targeted emulator results. No full campaign or physical hardware run was performed for this version.

---

# Validation · version 0.25

Run python tests/alley25.py CORE ROM --shots from a writable directory. This selects Alleyway with Venom and CPU Spider-Man, replenishes player HP in the last encounter and weakens the early boss waves to reach the drops and four-boss phase. It leaves the last wave's HP and scripted assists alone. Snes9x and Mesen-S both recorded 357 settled heart displays, 663 displays with four large enemies and exit flag $4000. On Snes9x, the old build failed the same tile check at $8044. The new build also passed the live VRAM comparison. Mesen-S did not expose VRAM.

On Snes9x add --busy to branch from the display before the drop and temporarily assign all four tile pairs to surviving records. The test checks the owners and cache, confirms the attempted spawn failed cleanly and checks continued updates before restoring normal play.

Snes9x also passed smoke.py for solo Venom and two-player Spider-Man, climb24.py with either lead, pause21.py and meters23.py. The latter covered 12,231 enemy meter entries. Verified the assembled ROM's 18 repacked pose IDs against the source. The BPS reapplied byte for byte. No full campaign or console test.

---

# Validation · version 0.24

Run `python tests/climb24.py CORE ROM VENOM_FIRST --shots`. Both hero orders passed on Snes9x and Mesen-S. The controller replay reaches all three swing records, pauses, switches P2 control twice and resumes. The Snes9x check also compares the live badge and bar tiles against ROM. A separate Venom-first replay switched both players to CPU after swinging and reproduced the old corruption on v0.23 only.

On Snes9x, level17.py CORE ROM CASE --hud passed cases 1 and 3. Each checks all 29 menu entries and samples 40 settled HUD updates in each of 28 co-op openings. Chase has a solo opening. The six bonus exits in each case use forced clear flags. survivor21.py and hq17.py passed with both leads, using assist index 2 for HQ. The survivor test seeds four assists and checks the digit after each port runs out of lives.

Also passed pause21.py, meters23.py and lab22.py 0 1 0 --direct --near-ko. The 2,600-display perf21.py sample matched v0.23 with 2,589 updates, 172 overflow displays and 13 full lists. This is a targeted emulator test, without a full campaign, a physical hardware test or exhaustive effect saturation coverage.

---

# Validation · version 0.23

Run `python tests/lab22.py CORE ROM VENOM_FIRST CPU ALL_STAGES`. All eight combinations passed on Snes9x. Both bars changed from green to red and the reserved HUD slots were hidden during the gun scene. The pair reached Rooftop 2 in every run. Cases 100 and 011 also passed on Mesen-S. For case 010, add `--direct` to approach Muzzoid without the secret room. This passed on both cores with controller inputs alone.

For a closer KO on Snes9x, use `0 1 0 --direct --near-ko --shot`. This seeds only Venom's HP and remaining lives on display 3500. Venom had zero HP at 3610, was back at 3705 and Muzzoid reached zero at 3712. The old build left visible objects in slots 32, 38 and 39. The new build kept them hidden through the dialogue. The test checks progress to Rooftop 2.

Snes9x meters23.py CORE ROM compared the live cap tiles with single player across CPU switches and verified 12,231 generated enemy bar entries. Both hero orders passed survivor21.py and hq17.py with assist index 2. pause21.py passed. Across 2,600 matched LakeSnes displays, perf21.py measured the same 2,589 updates, 172 tile-overflow displays and 13 full sprite lists as v0.22. These are targeted tests, without a full campaign or physical-console run.

---

# Validation · version 0.22

Run `python tests/lab22.py CORE ROM VENOM_FIRST CPU ALL_STAGES` with 0 or 1 for each option. The driver starts at Fantastic 4 Lab from level select with limited lives. It uses controller inputs throughout, including the Venom running jump, bonus fight and robot encounter. It checks the camera, natural room entry, both heroes' return coordinates and identities, the CPU setting and onward travel to Rooftop 2. Add `--shot` for the return frame.

All eight combinations on Snes9x and 110, 100, 011 and 001 on Mesen-S passed. The three digits follow the argument order above. In the manual Venom-first tests, Spider-Man takes point after returning. During development the earlier driving pattern exhausted Venom's lives in the robot fight and continued with Spider-Man alone. The return itself worked in both cases.

level17.py cases 1 and 3 passed all 29 level starts and the six assisted bonus exits on Snes9x. Those tests use memory writes to force the clear. The Lab test does not. This version has not had a full campaign replay.

---

# Validation · version 0.21

See tests/results/v21. Run Snes9x scripts with the core DLL and SFC first, then the arguments below.

- campaign21.py 0 and 1 completed Standard from Street with Spider-Man leading and unlimited lives, returning to the menu on display 138541 and 159393 respectively. Controller input only, no state loads, level select or RAM edits. The AI run uses only port 1. The driver adjusts swing timing, moves down around the Alleyway pillar and backs away from the left edge in Manhattan Street 2.
- pause21.py exercises paused and live Select, held inputs, partial reset chords, pad 2 rejection, repeated restarts, both solo modes and a disconnected second port.
- survivor21.py 0 and 1 repeat the forced last-life test with packed CPU labels. Older tests expecting fixed label addresses describe earlier builds.
- level17.py 0 through 3 check 29 entries each with assisted bonus exits. finale17.py covers four combinations of hero, controls and ending. hq17.py checks both hero orders with seeded assists.
- Run perf21.py ROM and dumpster21.py ROM in the directory with emu.py, probe.dll and the local LakeSnes captures. The latter checks all 25 large sprites against the original pose in the same scene with and without CPU control. External tools and captures are not included.

---

# Validation · version 0.17

From a writable working directory, run each script under tests with Python, the Snes9x libretro core and the release SFC, followed by the arguments below. Results are in tests/results/v17. Earlier test instructions and recorded timings describe their respective builds.

- menu17.py tests a held Start from boot and single-frame presses on nine intro frames. It checks the CPU defaults, independent Select presses and both labels.
- level17.py CASE covers all 29 starts. Cases 0, 1, 2 and 3 cover custom solo, default duo, original solo and customized duo. This test loads menu snapshots and forces bonus clear flags to check exits.
- hq17.py HERO ASSIST starts Fantastic 4 HQ and seeds four charges during the script. HERO is 0 or 1 and ASSIST is even from 0 to 16. Only controller 1 supplies input through the clear. Check both hero palette buffers, the assist palette against the stock table, enemy palette attributes and both VRAM panels against the queued portrait, name and bar data. Sampling excludes transfers in progress.
- finale17.py HERO CPU SKIP plays the final two fights, checks the menu sound bank and measures two consecutive 180-frame windows of emulator audio before a new launch. The release runs cover each hero first, manual or CPU P2, full credits and ending skips. CPU 0 disables P2 automation with Select, CPU 1 keeps the default.
- campaign17.py 0 starts Standard with unlimited lives and switches P2 to manual with Select. Both scripted pads play through the final fights and use Start to skip the ending. The run returned to the menu on frame 132046 from the first Street test position. No RAM edits, level select or save states.
- campaign17.py 1 leaves P2 on CPU throughout. Controller 1 takes the top swing on Climb earlier and uses jump and retreat inputs at New York Street 2. It returned to the menu on frame 160257 with the same restrictions. The separate menu test disconnects port 2 entirely and checks for CPU scoring.

---

# Validation · version 0.16

Use the Snes9x libretro core and release SFC as the first two arguments to each test script. See tests/results/v16. A fresh emulator process is required for the continuous run.

**Standard route**. Run tests/campaign16.py CORE ROM. The driver boots, selects Unlimited on the menu and starts the default Spider-Man-first pair. It reads game state and supplies independent joypad inputs. It never writes game memory, loads a save state, uses the level selector or modifies boss health. Both ports are manual throughout. The recorded run reaches menu frame 140932 counted from the initial Street test position. The stage sequence in hexadecimal is 02, 04, 06, 08, 0A, 0C, 0E, 14, 16, 18, 1A, 1C, 1E, 20, 22, 3C, 22, 26, 2C, 30, 32, 34. Chase 0C temporarily uses the original automated sequence. The driver skips the ending with Start.

**Controls and graphics**. toggle16.py tests both hero orders, Select held across updates and staggered presses, each AI alone, both together, score contribution, CPU labels, pause and resume, solo mode and Prospect Park palette restoration. stage16.py HERO covers HQ run-in, Chase, the Hall, camera speed, assisted rooftop exit and CPU timing.

**Combat**. rescue16.py HERO uses controller-generated encounters. It replays individual holds to check interrupts. New York Street covered both holders in both hero orders. With Spider-Man first, a hit rescued P2 from Doppelganger on Rooftop 2. falls15.py HERO separately injected rooftop falls at zero and one HP.

**Scripts**. alley16.py uses the same four cases and failure injection as v0.15, toggling the computer partner in play. finale16.py HERO CPU SKIP completed both final encounters for HERO 0 and 1 with both pads, CPU on P1 and CPU on P2. The two full-credit cases used 0 0 0 and 1 1 0. The rest used Start. menu08.py and solo15.py passed. level12.py groups 0 through 2 checked all 29 starts and assisted bonus transitions for manual co-op and both solo modes.

This is one continuous Standard route. It does not establish full coverage of alternate branches, All Stages, limited lives or every simultaneous hit and assist.

---

# Validation · version 0.15

Run the Python scripts in tests with the Snes9x libretro core and the v0.15 SFC as the first two arguments. Logs are under tests/results/v15. HERO is 0 for Spider-Man or 1 for Venom. CPU is 0 for pad or 1 for computer partner.

- finale15.py HERO CPU SKIP ran 0 0 0, 0 1 1, 1 0 1 and 1 1 0. Each run used only inputs from cold boot with Unlimited selected. Both fights cleared with R repeatedly pressed, the pair in the expected order and tag reserves empty during combat. Two runs advanced the comic then watched the roll to offset 992 without pressing Start. Two skipped with Start. All four returned to setup and launched Rooftop with CPU and Limited.
- solo15.py checked both solo leads can still swap on The End. It then injected the final clear to test returning and starting 1 Player, 2 Players and 1P Original. survivor15.py HERO CPU used both values of each parameter, set one port to its last life and one HP, and waited for actual KOs in each fight. All 16 handoffs kept the correct survivor without invoking the solo swap.
- falls15.py HERO ran with both heroes. Both Rooftop 2 bosses were moved below the floor separately with zero or one HP. All eight cases released the enemy and reduced the active count to one.
- alley15.py HERO CPU DELAY ran 0 0 2, 0 1 0, 1 0 4 and 1 1 2. After the first helper vanished, injecting a stale busy status still allowed the second summon and clear. The normal route and the four second-helper failures from v0.14 also passed for all four configurations.
- survey15.py HERO 1 DELAY 5700 HEX_IDS used reduced enemy HP and unlimited lives. With HERO 1 and DELAY 3 the stage groups were 06 0a 0e 12, 16 18 1c, 20 26 2a 2c and 30 32 34. With HERO 0 and DELAY 3 the group was 16 18 1a 1c. Together 15 distinct stages reached the clear flag. A separate Venom-first Lab route entered a secret room instead. Only the direct clears count here.
- menu08.py, both hero runs of stage13.py and partner11.py and all four level12.py groups passed. Level tests cover 29 starts per group and assisted bonus exits.

These targeted tests do not cover an uninterrupted campaign or every movement, assist and boss combination.

---

# Validation · version 0.14

Use tests/alley14.py CORE ROM HERO CPU DELAY on Snes9x. The tested triples were 0 0 2, 0 1 0, 1 0 4 and 1 1 2. HERO 1 means Venom first and CPU 1 means computer partner. See tests/results/v14.

Each case boots the release, selects Alleyway and plays with controller inputs through the first helper and second request. The normal branch uses no memory writes. Four more branches inject faults from that point. They blank the current and cached pose, substitute a different pose, suppress the exit check until the helper disappears, or hold the timer at 11. Loop indices at the clear were 295 for the normal and two pose tests, 461 for the missed check and 539 for the stalled timer. All 20 transitions reached The Hall, restored two active heroes and accepted movement. The injected failures exercise recovery and do not establish the exact cause of the playtest report.

Both hero orders also passed stage13.py and partner11.py. menu08.py passed. No full campaign replay was attempted in this revision.

---

# Validation · version 0.13

See tests/results/v13. Run with Snes9x libretro and a fresh boot. HERO is 0 for Spider-Man or 1 for Venom. MODE is 0 for Standard or 1 for All Stages.

- stage13.py CORE ROM HERO passed both hero orders. HQ released at display 649 after the initial check. P2 ran 76 pixels in the PAD case and took opposing input. CPU ignored pad two. Both Chase sequences reached Times Square with co-op active. The Hall used the correct prone and recovery poses. Both camera traces advanced four pixels per update in the sampled sprint. Only the final Climb trigger used memory writes.
- On Street, Rooftop, The Hall and Rooftop 2, the shortest observed gap between CPU punch presses was six displays. Opposing horizontal inputs were at least ten displays apart. These are controller measurements. Combat reactions and forced turns can still occur faster.
- The 116 level12 launches and 24 assisted bonus exits passed. menu08, partner11 and combo10 passed. matched11 compared 4,800 displays on Street per combination. Spider-Man first gave identical counts and Venom first gave one fewer update with CPU. The longest hold in either case was one display.
- opening05.py CORE ROM HERO MODE --v07 --v09 --audit-poses tracks both heroes outside mid-exchange snapshots. All four PAD inputs reached both church bosses with --street-delay 0 and --alley-delay 2, 0, 2, 5 in order 00, 01, 10, 11. The PAD 10 log used the equivalent pose diagnostic before its integration. The faster camera changes combat timing. Earlier replays sometimes lost lives or missed a swing.
- With --cpu, use --alley-delay 2 for 00, omit it for 01, and use 3 for 11. These reached both church bosses. In 10, delay 3 exhausted lives in Alleyway. With --alley-delay 5 --jump-prop the pair reached The Hall but lost a hero before both bosses were observed. The final boss-presence assertion failed on that run. The jump flag changes only the P1 test input at the dumpster. These are encounter tests and leave full campaign completion unverified.

---

# Validation · version 0.12

Run tests/level12.py CORE ROM CASE in Snes9x libretro. Cases 0–3 cover custom solo Venom, two pads with Spider-Man first, Original, and CPU with Venom first, Unlimited and All Stages. Each boots to the menu and forks from in-run snapshots. All 116 controller-driven starts reached their selected IDs with active actors. We checked cursor wrap, shoulder shortcuts, settings, partner presence and scripted exceptions. After each room loaded the test wrote the clear flag. All 24 assisted exits reached the expected destination.

See tests/results/v12 for these runs, menu08, both orders of partner11 and combo10, and four opening05 PAD runs through arrival at The Hall using the v0.10 timing arguments. The launch matrix does not establish full playthroughs or completion of individual fights.

---

# Validation · version 0.11

See tests/results/v11. HERO is 0 for Spider-Man or 1 for Venom. MODE is 0 for Standard or 1 for All Stages.

- partner11.py CORE ROM HERO exercises the selection, both solo rows, Unlimited, opposing physical P2 input, pause, autonomous combat and both surviving controllers. The last-life and Climb entry cases use memory writes. Both heroes gripped the wall and attached distinct swing lines.
- opening05.py CORE ROM HERO MODE --cpu uses only pad one. Add --alley-delay 2 for Venom to change P1 punch timing. Both orders in both modes reached the two church bosses with the CPU scoring. Other timings sometimes lost a partner sooner. At least one hero ran out of lives during the church fight in each passing replay. These are encounter tests, not campaign clears.
- All four PAD openings passed with the arguments from 0.10. menu08.py and both orders of combo10.py, grab09.py, hud05.py and web07.py passed.
- matched11.py CORE ROM HERO MODE records the CPU buttons and replays them on port two from the same in-run state with the flag cleared. crowd.py CORE ROM HERO MODE 12 --cpu checks for stopped counters. perf11.py ROM uses local LakeSnes timing fixtures. See PERFORMANCE.md.

---

# Validation · version 0.10

Logs in tests/results/v10. Use the existing Snes9x libretro and LakeSnes probe harnesses. Start from power-on.

- compare10.py ORIGINAL_SFC PATCHED_SFC uses LakeSnes and a Street setup created by the mod to let either hero face the same target. It starts the reference fight under the original US code. Positions and HP are controlled and extra enemies removed. It compares damage, pose, update and charge to solo and both co-op ports. Hero timing varies with alignment and input phase.
- combo10.py CORE ROM HERO uses Snes9x. It isolates one $80C6 target with 100 HP. Test one attacker at a time, both together and a four-display stagger. Check injected charge thresholds, shadow tiles and OAM after pause, then force each survivor. hud05.py now expects 10 points per attacker. In v0.9 P2's opening punch registered at steps 92 and 98 with no intervening attack.
- opening05.py CORE ROM HERO MODE --v07 --v09 --street-delay S --alley-delay A reached both church bosses with two active players from power-on. Use (HERO,MODE,S,A) of (0,0,0,3), (0,1,0,0), (1,0,2,3) or (1,1,2,2). No gameplay RAM edits. These runs lost a partner in the church. Other timings lost lives earlier or stalled the pursuit script at an edge in Alleyway.
- roof07.py CORE ROM HERO --delay D passed with (HERO,D) of (0,0) and (1,4). The tests use assisted entry, forced boundary checks, then an input-only fight from entry. Both ports retained lives. Some other timings ended in game over or missed the expected Carrion latch.
- menu08.py, both grab09.py, web07.py and hud05.py cases passed. assist05.py tested all nine summons in both orders with assisted entry and inventory. No sampled palette or sheet conflicts.

---

# Validation · version 0.7

Target CRC32 23B814E0. Logs are in tests/results/v07. Use the same Snes9x libretro harness as 0.6. In the following commands CORE and ROM are paths. HERO is 0 for Spider-Man or 1 for Venom. MODE is 0 for Standard or 1 for All Stages.

- web07.py CORE ROM HERO uses cold-boot pad input and in-run snapshots. Both ports individually, simultaneous taps and both 12-display staggers passed in each order. A single linked actor remained, its two graphics rows survived pause and it expired. A second test attacked until the target died, then paused and resumed without a leftover shot.
- roof07.py CORE ROM HERO writes a destination and transition to reach Rooftop 2. Separate restored branches inject both players at each wall, push Doppelganger beyond both boundaries and force each grounded boss below the building. Both slots released and the wave count dropped. Restoring entry again, controller input alone met all five bosses and triggered $4000 with lives on both ports. Carrion attached to port 1 in one run and port 2 in the other. Add 06 or 26 after HERO to test individual forced falls on the other rooftops. Those tests verify enemy release and wave counters only.
- opening05.py CORE ROM HERO MODE --v07 reached the church encounter from power-on in all four combinations. The previous Venom All Stages timing lost the last life in Alleyway. The new test staggers P2 by five displays on the first rooftop for that combination. There is no health edit. No church clear is claimed.
- opening05.py CORE ROM 1 0 --v07 --alley06 passed 7,000 pickup samples and the post-web test. The old climb timing began during combat. The new route moves right from display 9,800 for 140 displays before climbing. Solo and paired climbs matched at 50 and 52 peak pixels per 30 displays.
- Both solo opening smoke checks, both hud05.py runs, all nine assist cases from web06.py and 12 crowd.py trials for each hero and mode passed. Assist inventory and stage entry are assisted. See PERFORMANCE.md for matched traces.

---

# Validation · version 0.6

Target CRC32 0CF642B3. Windows Snes9x libretro, two standard joypads. Run the scripts from a working directory separate from the source tree. Use fresh power-on sessions. The files in tests/results/v06 include the raw comparison runs.

- Run opening05.py CORE ROM 1 0 --alley06. The test plays into Alleyway from power-on, then branches from in-memory saves made in that run. Against 0.5 append --baseline. Both use the same pad script. There were 7,000 sampled displays with two corrupt pickup slots in 0.5 and zero corrupt slots in 0.6. After simultaneous web use, three slots were wrong in 0.5 and none in 0.6. The test compares the two 64-byte tile rows for every allocated slot to the image's item source table.
- The same test tries P1 alone, P2 alone, then both. Peak pixels climbed in 30 displays after the initial grab fell from 210 to 50 for Venom alone and 180 to 52 for Spider-Man alone. Both climbing together measured 50 and 52 in both builds. In 0.6 both solo climbs reached the same top at the same times as their paired runs.
- opening05.py CORE ROM HERO MODE --v06 reached the church bosses in both modes and both hero orders. The Venom All Stages log uses a four-display input stagger. The run with 0.5's original two-display timing lost lives before leaving Alleyway. The results cover entry to The Hall and fighting, not a clear.
- hud05.py passed for both orders. Standard smoke.py passed one and two ports in both orders. crowd.py with 12 trials per combination detected no lock in 48 trials. web06.py forces a transition and inventory, then tests all nine helper slots alongside P2 web input with Venom first. No P2 color mismatch or overlapping non-web actor at the new destination was observed.

---

# Validation · version 0.5

Target CRC32 35026784. Raw results are in tests/results/v05. Older sections below describe older builds.

- Stock Snes9x. smoke.py passed Standard for both player counts and both hero orders. opening05.py reached The Hall with both ports active for each hero order in Standard and All Stages. All four runs reached both church bosses and displayed shared targets. The bots stopped when concurrent play ended in The Hall. No church clear or campaign completion is claimed. Earlier Alleyway input patterns stalled at stage triggers or lost lives in Venom-first runs. The final replay uses different button timing per combination. No stage skips or RAM edits in these tests.
- hud05.py verified that P2's first hit on Mike gave 10 points to P2 alone. After P1 joined, scores were 10 and 20, both panels had Mike's address, both health values matched the actor and all twelve score tiles were correct. Passed both hero orders. Separate opponents were also seen during Alleyway combat.
- crowd.py completed 12 trials per combination, 48 total, 81,600 displays and zero stopped-counter detections. This test cannot detect a moving scene with a blocked objective.
- Instrumented LakeSnes. assist05.py boots each hero order, forces a Times Square transition and supplies a selected helper and inventory. Each of the nine selections per order produced a live actor and finished in 625 displays. No P2 palette mismatches in WRAM or CGRAM and no observed helper at P2's $0A00 destination. The columns are hero, inventory offset, active displays, WRAM mismatches, CGRAM mismatches, shared tile displays, palette bits and final helper pointer. Check additional effects in crowded rooms manually.
- See PERFORMANCE.md for matched replay timing. No physical console test.

---

# Validation record

The results below apply to the image with SHA-256 starting 0fcc5212. The tests run on Windows x64. Inputs use libretro bit assignments. Test programs and plain-text logs are in tests. None is part of the SNES runtime.

## Cold starts on unmodified emulator cores

Snes9x loaded the game from power-on for each row. Each test checked the menu variables, New York Street ID, active player count, hero type, right movement, opposite movement or inactive port, P1 jump, P2 attack when applicable and a live non-player object during the subsequent encounter.

| Players | First hero | Second hero | Standard | All Stages |
|---|---|---|---|---|
| 1 | Spider-Man | — | Opening passed | Opening passed |
| 1 | Venom | — | Opening passed | Opening passed |
| 2 | Spider-Man | Venom | Opening passed | Opening passed |
| 2 | Venom | Spider-Man | Opening passed | Opening passed |

**Controller-only progression.** The four runs below used opening.py on Snes9x from power-on. The bot reads WRAM for decisions and only supplies joypad inputs. No memory writes, cheats, save states or forced exits are used. The indices are local to each combat loop. All four reached The Hall with the original assignments and both players running in state $38.

| P1 | Mode | Street exit index | Climb destination | Alleyway exit index | Log |
|---|---|---:|---|---:|---|
| Spider-Man | Standard | 7245 | Rooftop | 10553 | open0300.log |
| Spider-Man | All Stages | 7245 | 3A then Rooftop | 10745 | open0301.log |
| Venom | Standard | 8962 | Rooftop | 10960 | open0310.log |
| Venom | All Stages | 8523 | 3A then Rooftop | 11251 | open0311.log |

Each run checked two distinct live swing records at crossing step 11, the natural Rooftop $4000 exit, positive health and lives after landing in Alleyway, movement apart on opposing inputs, and a second $4000 exit into The Hall. This verifies the encounters advanced. A scripted boss exit may occur before HP reaches zero. The test ends at the start of The Hall.

**Lightning.** In a separate Spider-Man-first All Stages run, holding Up after a jump led to three wall catches at 36, 24 and 12 HP. The fourth strike caused a knockout. The lives counter dropped from three to two. At step 813 the returning player had 48 HP, $78 invulnerability and the partner's wall height $06A8. Both reached $F0 by step 900.

The Street loop inserts a neutral screenshot display every 500 steps. Its columns are index, camera X, raw X for both players, lives for each, HP for each, co-op flag, survivor port, exit flags and update counter. Climb columns use hexadecimal for stage, camera X/Y, each hero's X/Y, state and HP, then exit flags. The general status lines show index, setup signature, player-count setting, first hero, co-op flag, stage, update counter, both X positions and both states.

**bsnes.** The Standard two-player Spider-Man-first case was cold-booted. Captures showed two different characters, a jump and punch together and an enemy encounter. The tested interface did not expose WRAM for the assertions. This is a visual check only. Sound callbacks discarded audio in both runs.

## New York Street regression

crowd.py starts from power-on on stock Snes9x. For each setup it takes a local snapshot once camera X exceeds 1050 and at least three live enemy records are present. Each trial restores that setup and varies inputs for up to 1,700 displays. The bot uses movement, punches, jumps, web and special inputs and seeded mixtures. It reads memory without writing it. The detector flags over 12 consecutive displays without counter progress, loss of the session signature or unexpected stage changes. Normal exit or game over ends the trial. This detects CPU stalls but can miss a script waiting indefinitely while the counter advances.

| P1 | Mode | Locks on 0.2 / 30 | Locks on 0.3 / 60 | 0.3 displays with multiple enemy HP drops | Longest 0.3 stall |
|---|---|---:|---:|---:|---:|
| Spider-Man | Standard | 0 | 0 | 39 | 1 |
| Spider-Man | All Stages | 0 | 0 | 37 | 1 |
| Venom | Standard | 1 | 0 | 138 | 6 |
| Venom | All Stages | 2 | 0 | 258 | 6 |

In 0.2, Venom first stalled at trial 29 step 690 in both modes and trial 23 step 829 in All Stages. Each 0.3 setup ran 102,000 displays. The 472 multi-damage observations count decreases in at least two active enemies' HP within one display. They do not identify the attacker. The starting scroll differs between versions for Venom. See [Performance](PERFORMANCE.md) for a separate comparison controlling for this difference.

In tests/results/v03, reference and final logs give setup, then trial number, displays, unchanged displays and worst nonoverlapping block of 100. SUMMARY gives hero, mode, trials, displays, unchanged, displays with three or more enemies, unchanged among those, longest stall, enemy HP decreases, multi-damage displays and locks. File suffix digits give hero and mode, with 0 for Spider-Man or Standard.

## Debugger-assisted checks

- stress.py issued simultaneous B, Y, A and X in separate trials. The paired states after eight displays were $50, $68, $A0 and $80. This confirms entry into actions. It does not test completion of every move. In the crossing trial X positions reversed to 336 and 288 with both health values at 48.
- Low-life fixtures set one life and four HP before ordinary enemy damage. Exhausting P1 left port 2 in control. Exhausting P2 left port 1 in control. Subsequent right input moved the survivor 10 and 30 units respectively. With both low, staggered losses led to game over. Start pulses returned both to stage 02 with three lives and 48 HP each. Exact same-frame death is outstanding.
- walk.py wrote stage-clear flag $4000 on arrival. From a stage 02 state with All Stages enabled, all 28 successive loads through 34 were observed in order. That checks the transition graph. It bypasses combat, objectives and native stage exits.
- branch.py set the host level, next descriptor, mode and hero in a fixture and exercised both choices by pad at the three prompts. follow.py then checked return to two active, correctly assigned players after Chase and after the automatic Manhattan scenes. The original Chase stalled with Venom in its prerecorded swing. The current build passed the retest.
- In the 0.2 investigation, two focused diagnosis runs used snapshots captured on the preceding experimental binary. In one, a stuck $0F4F link cleared to $FFFF and both players regained $28. In the other, interrupting the rotating HUD copy no longer corrupted the stage or the $C0DE setup signature. These checks supplement the clean boots. Earlier builds also showed an empty health bar after a scripted knockout. The four 0.3 Alleyway arrivals all had positive HP. The precise knockout timing is not guaranteed to recur.
- Current logs are under tests/results/v03. Prior 0.2 logs are under v02. The original logs in tests/results belong to 0.1. See PERFORMANCE.md for timing and DISASSEMBLY_NOTES.md for diagnosis.

## Rerun

Open PowerShell in tests. Use separate paths for the clean and modified SFCs. Install Pillow for image capture. For probes also install NumPy and Capstone. Tested package versions were Pillow 13.0.0, NumPy 2.5.5 and Capstone 5.0.7. The two Windows cores came from the [libretro build directory](https://buildbot.libretro.com/nightly/windows/x86_64/latest/). Nightly builds change. The tested DLL SHA-256 values are below.

- snes9x_libretro.dll — b599c26e9b65239317417a2783db15f71fa133e49a04f608599fca96347bab75
- bsnes_libretro.dll — 097b3551ff951c706325f3894143599090c0063083640717462e460989114b22

```powershell
$rom = '..\build\Spider-Man and Venom - Maximum Co-Op.sfc'
$clean = 'C:\roms\clean.sfc'
python -m pip install Pillow numpy capstone
foreach ($p in 1,2) {
  foreach ($h in 0,1) {
    foreach ($m in 0,1) {
      python smoke.py snes9x_libretro.dll $rom $p $h $m
      if ($LASTEXITCODE) { throw 'Smoke test failed' }
    }
  }
}
python smoke.py bsnes_libretro.dll $rom 2 0 0
foreach ($h in 0,1) {
  foreach ($m in 0,1) {
    python opening.py snes9x_libretro.dll $rom $h $m
    if ($LASTEXITCODE) { throw 'Opening test failed' }
  }
}
python opening.py snes9x_libretro.dll $rom 0 1 --respawn
```

Run the adaptive tests below. For the optional paired timing comparison, set $old to the 0.2 ROM. Only matched.py deliberately transfers the four checked synchronization snapshots between these two builds. Keep generated fixtures local. Never use an old state for ordinary play. To reproduce the old stalls separately, run crowd.py with $old and 30 trials. The Venom runs are expected to fail their final assertion on 0.2.

```powershell
foreach ($h in 0,1) {
  foreach ($m in 0,1) {
    python crowd.py snes9x_libretro.dll $rom $h $m 60
    if ($LASTEXITCODE) { throw 'Street regression' }
    if ($old) {
      python matched.py snes9x_libretro.dll $old $h $m capture
      if ($LASTEXITCODE) { throw 'Capture failed' }
      python matched.py snes9x_libretro.dll $rom $h $m replay
      if ($LASTEXITCODE) { throw 'Replay failed' }
    }
  }
}
```

For the instrumented tests, clone [LakeSnes](https://github.com/elzo-d/LakeSnes) into tests/lake. compile.ps1 expects Visual Studio 18 Community with C development tools. Adapt its VsDevCmd path if needed. It writes a diagnostic copy of cpu.c and builds probe.dll with an instruction callback. This is for analysis only. It does not alter the input ROM.

```powershell
git clone https://github.com/elzo-d/LakeSnes.git lake
git -C lake checkout 9db90b86e46a377609305e298dd92d71cd1d4c8a
.\compile.ps1
python measure.py $clean $rom
python stress.py $rom entry.state
python branch.py $rom entry.state
python follow.py $rom
$exits = @('next') * 28
python walk.py $rom entry.state mode1 @exits
```

measure.py creates entry.state. branch.py creates the states required by follow.py. Only use snapshots from the same ROM and core revision. Screenshots and states are local test products. Keep them outside distributions.

## Outstanding

Original hardware, MiSTer, FXPAK Pro and other flash cartridges are untested. No full unassisted playthrough, final boss victory or ending has been verified. See KNOWN_ISSUES.md for other gaps.
