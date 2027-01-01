# Version 0.26 · Alleyway

Matched 1,200 NTSC displays using the v0.25 test's 12 local snapshots and recorded controller inputs. The stress test holds the assist timer and restores low HP to keep four bosses fighting both heroes.

| Metric | v0.25 | v0.26 |
|---|---:|---:|
| Displays without a gameplay update | 14 | 8 |
| Displays with all 128 sprite entries used | 140 | 84 |
| Displays with any tile overflow | 595 | 558 |
| Rows over the 34-slice limit | 7,599 | 6,519 |
| Excess 8-pixel slices estimated from OAM | 24,400 | 20,604 |

The game can still exceed hardware limits, particularly with several overlapping attacks. A full list measures pressure on the sprite table. It does not mean every sprite on that display flickered. The existing 2,600-display rooftop, church and dumpster sample recorded 2,593 updates, 163 overflow displays and 11 full lists.

Use the same local recordings for both ROMs. Run python tests/alley25bench.py ROM al25/l24f from the probe directory. Omit --record to preserve the original inputs.

---

# Version 0.25 · four Alleyway bosses

LakeSnes replayed 12 local v0.24 snapshots for 100 NTSC displays each with identical recorded P1 inputs and P2 CPU. These samples prolong the encounter by holding the assist timer and replenishing low HP. All four bosses remained active. The comparison measures rendering load under sustained combat. Use fresh boots for visual checks because saved VRAM can still contain the old layout.

| Metric | v0.24 | v0.25 |
|---|---:|---:|
| Displays without a gameplay clock advance | 28 | 14 |
| Displays with all 128 sprite entries used | 350 | 140 |
| Displays with a scanline tile overflow | 606 | 595 |
| Visible rows requesting more than 34 tile slices | 9,073 | 7,599 |
| Estimated tile slices beyond the limit | 33,181 | 24,400 |

The last two counts come from the emulator's sprite memory, accounting for horizontal clipping. These count requests including transparent pixels. They cannot measure how many missing pixels a player sees. The hardware limit still causes flicker when fighters overlap.

From the local probe directory run python tests/alley25bench.py OLD_ROM al25/l24f --record and then python tests/alley25bench.py NEW_ROM al25/l24f with the same state prefix. Local emulator states and input tapes are excluded from the archive.

The existing perf21.py rooftop, church and dumpster sample recorded 2,592 updates, 168 overflow displays and 11 full lists in 2,600 displays. The v0.24 counts were 2,589, 172 and 13.

---

# Version 0.21 · matched NTSC samples

LakeSnes perf21.py replays 13 local snapshots for 100 displays each, first with two input tapes and then with the P1 tape and P2 CPU. Both builds used the same snapshots and inputs. The figures count gameplay clock advances. Timings can change later combat.

| Encounter | Displays per mode | v0.20 manual | v0.21 manual | v0.20 CPU | v0.21 CPU |
|---|---:|---:|---:|---:|---:|
| Rooftop | 400 | 382 | 397 | 373 | 397 |
| Church | 500 | 500 | 500 | 500 | 500 |
| Alleyway dumpster | 400 | 396 | 397 | 395 | 398 |

Missed updates fell from 54 to 11 across 2,600 displays. The restored dumpster uses five more 16x16 sprites. The hardware hit the scanline tile limit on 47 of the 800 dumpster displays, up from 3. Full sprite tables rose from 10 to 13. This can produce flicker despite faster updates. Rooftop and church tile overflow counts held steady. The tests do not guarantee full speed across the campaign.

---

# Version 0.11 CPU partner · NTSC

The CPU uses existing target distances, refreshes its choice every fourth game tick and holds combat inputs between decisions. Both actors and enemy logic still run at their regular cadence.

Snes9x matched11.py recorded 4,800 displays per hero and mode on Street, then replayed each generated input sequence through the second port. All 19,200 comparisons matched for update count, scroll, both heroes' horizontal and depth coordinates, action and lives. Each run had 4,800 updates. Separately, 48 CPU crowd trials counted 38 unchanged updates in 81,600 displays. No consecutive holds and no detected locks. A running counter cannot rule out a blocked objective.

LakeSnes perf11.py used recorded P1 inputs and replayed the CPU's decisions via pad two, adjusting for the probe's one-display input delay. Both modes started each segment from the same snapshot. A missed update can change subsequent combat.

| Encounter | Displays | PAD updates | CPU updates | Mean clocks in decision routines per update |
|---|---:|---:|---:|---:|
| Rooftop | 400 | 385 | 383 | 2,456 |
| Church | 500 | 500 | 500 | 2,112 |
| Dumpster | 400 | 399 | 396 | 2,429 |
| Total | 1,300 | 1,284 | 1,279 | |

The decision routine counts exclude call sites. Both modes can still slow down. With the original perf05.py --duo controller tapes, standard PAD mode delivered 383, 500 and 397 updates respectively, matching 0.10. The older snapshots need their leftover title cursor cleared before PAD testing.

---

# Version 0.10 timing · NTSC

LakeSnes perf05.py --duo, same local snapshots and input tapes as 0.9. The counter measures game updates per display interval.

| Encounter | Displays | 0.9 updates | 0.10 updates |
|---|---:|---:|---:|
| Rooftop | 400 | 380 | 383 |
| Church | 500 | 500 | 500 |
| Dumpster | 400 | 395 | 397 |

Individual roof segments delivered 100, 93, 92 and 98 updates. Combat can diverge after the first punch, and old timing snapshots lack the newer graphics. Do not use these snapshots to assess appearance. Four sampled displays hit the sprite limit in the last dumpster segment. These results do not establish full speed.

Snes9x crowd.py ran 12 trials of 1,700 displays for each hero order and mode on both versions. On 0.10, 227 of 81,600 displays had an unchanged counter, compared with 47 on 0.9. Venom first recorded 10 compared with 11. Spider-Man first recorded 217 compared with 36. The pursuit logic now takes Spider-Man to a different wave before the test starts (camera 1408 vs 1152). These runs have different inputs, targets and time spent in combat. The longest unchanged stretch lasted six displays. In Standard Spider-Man trial 0 this happened with no live opponents counted and both heroes idle. No run crossed the 12-display lock threshold. A live counter alone cannot establish that a wave can finish.

---

# Version 0.9 timing · NTSC

Same local states and controller tapes, perf05.py --duo, 0.8 versus 0.9. See tests/results/v09 for the segment logs.

| Encounter | Display frames | 0.8 updates | 0.9 updates |
|---|---:|---:|---:|
| Rooftop | 400 | 379 | 380 |
| Church | 500 | 500 | 500 |
| Dumpster | 400 | 395 | 395 |

The four Rooftop segments changed from 100, 89, 93, 97 to 100, 91, 91, 98. Faster logic can change subsequent encounters even with the same input. One sample lost two updates. The gain is small and tile overflow remains. In a separate 45-display adaptive-input profile from load06b700, player and actor work averaged 185,653 master clocks per update, down from 195,650. Preprocessing went from 5,515 to 7,656. These measurements do not cover full campaigns.

---

# Version 0.7 timing · NTSC

Replayed the same 13 controller tapes from the same assisted LakeSnes states with perf05.py --duo on 0.6 and 0.7. The states predate both releases. The test sets $1F3E for loaded HUD art. Total game updates count changes in $A0. Replays can diverge after an earlier update, so these samples measure throughput during the specified inputs. They do not establish campaign-wide parity.

| Encounter | Display frames | 0.6 updates | 0.7 updates | 0.7 tile overflow frames |
|---|---:|---:|---:|---:|
| Rooftop | 400 | 359 | 379 | 10 |
| The Hall | 500 | 500 | 500 | 55 |
| Alleyway dumpster | 400 | 395 | 395 | 10 |

The first rooftop missed 21 updates, down from 41. The PPU tile overflow counts were unchanged. The new collision code avoids building a full response for rejected obstacles. The object list now uses constant addresses for inactive slots.

On Snes9x, 48 Street stress trials covered 81,600 displays. The logic tick was unchanged on 35 displays, with a longest run of one. The two Rooftop 2 controller fights had 25 unchanged ticks in 3,888 displays with Spider-Man first and 11 in 4,699 with Venom first. These fights had different inputs and outcomes. No comparison to solo speed is implied.

---

# Version 0.5 timing · NTSC

Instrumented LakeSnes. The local 0.4 run supplied 13 separate starting states and 100 displays of recorded pad values per state. Compared against the exact 0.5 test binary. The 0.5 replay sets $1F3E for the resident duo HUD because the snapshots predate the portrait move. The samples use assisted stage entry and Spider-Man first. They compare combat under identical starting conditions. Faster updates can change subsequent contact timing.

| Encounter | Displays | Updates in 0.4 | Updates in 0.5 | Tile overflow displays in 0.4 → 0.5 |
|---|---:|---:|---:|---:|
| Rooftop | 400 | 259 | 360 | 12 → 10 |
| Church, The Hall | 500 | 497 | 500 | 56 → 55 |
| Alleyway by dumpster | 400 | 353 | 395 | 45 → 10 |

The update count is the change in $A0. The church sample was already close to one update per display. Its average fraction of the display spent before the first wait at $82AD43 fell from 70.1% to 56.3%. This leaves more time for combat. The room still shows sprite loss during stacked knockdowns. The CPU measure includes interrupts, caps a display with no wait at 100% and is most useful when nearly every display updates. The probe reports hardware tile overflow, which does not always imply visible flicker. Carried and airborne props have not been timed separately.

See tests/results/v05 for the two raw tables. Columns are stage tag, start offset, updates, mean pre-wait percent, range overflow, tile overflow, displays at 128 or more scheduled objects, and calls to original pose drawing. From work, use tests/perf05.py run04.sfc --record and tests/perf05.py test.sfc --duo with the local probe and the specified snapshots. The logs exclude load06b0 because its interrupted return does not survive code relocation. Fresh boot tests are documented in TESTING.md.

---

# Timing measurements · 0.3

tests/measure.py runs original and modified images in the same instrumented LakeSnes build. The probe logs CPU PCs, master clocks, DMA requests and PPU flags. For each image it samples 90 idle displays, then 300 displays of repeating Y after walking right for 72 displays. A separate run from the same arrival state walks right for 134 displays before 300 attack displays. The latter engages the opening enemies. P2 follows the same walk with staggered attacks. Positions and enemy responses can diverge.

**Every sample below had one $818193 entry and both controller reads per display.** The mean interval was 357,366 master ticks, about 16.64 ms or 60.10 Hz using 21.47727 MHz. The final column counts changes of P1's resident pose. Each pair in the timing, transfer and object columns is mean / maximum.

| Workload | Before wait | NMI µs | DMA bytes | VRAM bytes | OBJ count | Pose changes |
|---|---:|---:|---:|---:|---:|---:|
| Original idle | 26.6% | 501 / 1261 | 986 / 2900 | 137 / 2048 | 27 / 27 | 6 |
| Patched 1P idle | 24.4% | 524 / 1275 | 1009 / 2900 | 159 / 2048 | 27 / 27 | 6 |
| Patched 2P idle | 42.4% | 587 / 1275 | 1073 / 2808 | 319 / 2048 | 50 / 51 | 7 |
| Original 72 | 28.4% | 653 / 1261 | 1359 / 2888 | 519 / 2048 | 29 / 29 | 76 |
| Patched 1P 72 | 26.2% | 667 / 1275 | 1359 / 2888 | 519 / 2048 | 29 / 29 | 76 |
| Patched 2P 72 | 61.2% | 979 / 1500 | 2001 / 3092 | 1297 / 2432 | 69 / 91 | 76 |
| Original 134 | 46.0% | 802 / 1261 | 1682 / 2872 | 891 / 2048 | 44 / 61 | 74 |
| Patched 1P 134 | 43.7% | 817 / 1275 | 1677 / 2872 | 896 / 2048 | 44 / 61 | 76 |
| Patched 2P 134 | 62.3% | 953 / 1500 | 1909 / 3144 | 1231 / 2432 | 74 / 91 | 72 |

## Interpretation

- Before wait measures elapsed time to the first $82AD43 synchronization loop, including NMI and DMA stalls. It is a workload proxy. The loop also performs work, so this is not exact processor utilization. A missing wait counts as 100%.
- NMI timing covers $82A814 to the start of RTI at $82A920. The co-op peak of 1.50 ms is roughly 64% of a nominal 37-line NTSC VBlank of 2.35 ms. Transfers outside that window, HDMA and blanking changes require separate tracing.
- DMA totals include internal WRAM work. VRAM bytes count requests to $2118/$2119. Visible OBJ count uses OAM Y below 224, including HUD and excluding wrapped entries. No range/time overflow flag was observed at the probe's sampling boundary in these windows. This does not exclude line-specific dropout in action.
- From the same idle state, B reached jump state $0050 on the second emulated frame call in original and patched solo, and for both actors in co-op. This measures input to logic at one frame phase. TV, controller and visible animation latency remain unmeasured.

## Street fights with two controllers

In tests/matched.py the stock Snes9x core starts from four 0.2 Street snapshots, one for each hero order and mode. Each begins with at least three live enemies during the unchanged synchronization code with no active exchange. Each pair uses the same initial snapshot and the same 120 pairs of controller masks. There are 30 clips per setup. Inputs can repeat and the actors can diverge during playback. The values below are changes in the $A0 logic counter over 3,600 displays in each row. Logs are tests/results/v03/match*.log.

| First hero | Mode | 0.2 updates | 0.3 updates |
|---|---|---:|---:|
| Spider-Man | Standard | 3,187 | 3,506 |
| Spider-Man | All Stages | 3,411 | 3,560 |
| Venom | Standard | 3,212 | 3,519 |
| Venom | All Stages | 3,218 | 3,519 |
| Both orders | Both modes | 13,028 | 14,104 |

Across 14,400 displays, missed updates fell from 1,372 to 296 (78.4% fewer). The average rose from 90.47% to 97.94% of display rate, or approximately 54.4 to 58.9 logic updates per second at 60.10 Hz. The slowest clip in each set went from 94 to 113 updates per 120 displays. This measure includes hit stops. It does not establish the rendering frame rate or guarantee a sustained speed in longer fights.

**Longer adaptive trials.** In 240 runs of 1,700 displays on 0.3 the counter stayed unchanged on 14,876 of 408,000 displays. Venom first still has bad stretches. Standard trial 8 recorded 355 unchanged displays, including 45 in one block of 100. The longest consecutive pause was six displays across all trials. These tests reach their own checkpoint per ROM and react to player and enemy positions. Compare versions with the paired test above. See [Testing](TESTING.md) for the detector and conditions.

**Implementation.** The patch unrolls the object and pose scans, skips an empty early pass, avoids some idle helper exchanges, compares precomputed graphics sheet identities and rotates aligned HUD data in words. The 0.2 fast draw plans remain active. No enemies were removed or attack values reduced to obtain these results.
