# Spider-Man and Venom · Maximum Co-Op

**Development build v0.27.1** · See [results and next steps](PROGRESS.md).

Version 0.27.1 restores the missing bottom row of the PAUSE lettering in two-player mode. Pausing temporarily hides both enemy panels. The panels return when play resumes, with their display timers preserved. This build also fixes missing pixels on the fallen heroes during the transition from Chase to Times Square.

Co-op sprint scrolling now keeps pace in both directions. Alleyway's four-boss fight uses fewer sprite slots and misses fewer updates. All four enemies retain their original size, artwork and moves. Some flicker remains when the fighters overlap. Start from a fresh boot when switching versions.

## Play

1. Open the locally built SFC in an SNES emulator. With the distribution archive, apply the BPS to the clean unheadered US SFC using Floating IPS, or follow [BUILD.md](BUILD.md). Use normal NTSC settings. Map **Select** on each port you want to switch. No runtime scripts are needed.
2. Press Start on any opening logo to enter the Maximum Co-Op menu. You can also hold Start from power-on, then release it in the menu. Port 1 operates the menu.
3. Use Up/Down to select a row. On **Lives**, press Left, Right or Start to toggle Limited (default) and Unlimited for every mode. Choose **1 Player** or **2 Players** to pick P1 with Left/Right and switch Standard or All Stages with X. **1P Original** uses the story character for the starting stage and leaves later choices to the game. Press Start, A or B on a play row.
4. On **Level**, tap Left or Right to cycle through 23 campaign entries and six bonus rooms. L and R change the level from any row. Both directions wrap. Start on Level returns to a play row. Highlight the mode you want and press Start to launch. New York Street is the default on a fresh boot. A direct start uses fresh lives and inventory, and scripted sequences still run. A bonus start continues after its host stage. All Stages also includes any remaining room for that host.
5. **2 Players** starts with a human P1 and a CPU partner. Only controller 1 is needed to play with the CPU. For two human players, press Select on controller 2 once both heroes are in play. During play, press **Select** on controller 1 to turn CPU control on or off for Player 1. Controller 2 Select does the same for Player 2. A **CPU** label appears beside that hero's score. Hold Select for one change, then release it before toggling again. Both can fight automatically, but keep one player under manual control to lead traversal and trigger objectives. Player 1 can press Start to pause.
6. Move with the D-pad. B jumps, Y attacks. The game retains its original action routines and control combinations. Standard's original “Select Hero” interstitial now chooses the story path. Use a direction tap, release, then press Start. The next interactive stage restores the selected pair.

**While paused**, press **Select on controller 1** to switch Player 2 between CPU and manual control. The CPU label updates on the pause screen. Press Start to resume. In any mode, hold **L + R + Y together on controller 1** during pause to abandon the current run and return to the mod menu with default settings.

The switches work while both heroes are in play. They persist through stage changes and temporary scripted departures. Each new two-player game restores the P2 CPU default. With limited lives, a lone survivor returns to manual control. If P2 was CPU-controlled and is the last hero, controller 1 takes over.

## Scripted stages

In 1 Player and 2 Players, Chase uses the selected lead hero. It remains an automatic solo sequence. The partner returns in Times Square. On Fantastic 4 HQ, let the opening split play out. P2 runs in from the left before passing control to pad two or the CPU.

In Alleyway, the script can recover if the first helper disappears while still marked busy or the second misses its final animation cue. A fallen rooftop boss at zero HP now goes through the normal defeat sequence.

In **The End...** and **Ruined Boys Home**, two-player games keep the two heroes and disable the solo character swap. Solo play retains the original swap. After the final fight, advance the comic with B or skip with Start. The full credits return to the Maximum Co-Op menu a few seconds after the last line scrolls away. The menu restarts the title music and restores the default settings for a fresh game.

## Opening route

Choose **2 Players** and either hero. For the longer opening, select **All Stages**. New York Street leads to Climb, a bonus room, Rooftop, Alleyway and The Hall. Standard skips the automatic bonus room. On Climb, jump toward the wall with B and hold Up. Face the gap and use X with the direction of travel to swing across. Hold Up to catch a wall again. After a lightning hit, the lower player can regain a grip if the other player is already on the wall. Stay close during long crossings.

This build fixes observed Street combat freezes involving web projectiles, grabs and throws. It also handles a Rooftop transition when the boss still holds one player. Start from power-on without loading older states. Try Venom first, have both players attack the same group, then cross sides during grabs and web pulls. If progress stops, note the port assignments, mode, last attacks and whether enemies or other animations still move. Save a state from this build if possible.

Each player's red life bar flashes as that hero approaches a power hit and flashes faster at full charge. Both heroes can connect with the same enemy independently. Start from power-on when upgrading.

In 0.11, none of 48 CPU crowd trials triggered the lock detector. Slowdown and sprite flicker remain possible. See [Performance](PERFORMANCE.md).

## Implemented in this build

- New title and setup screen after the original intro, with cartridge poses and a custom tiled heading.
- Separate input histories, player state, enemies targeting both characters, separate health and lives, a compact second HUD and a survivor handoff. Players can cross. Neither is inserted as an enemy in the other's collision scan.
- Separate graphics destinations and palettes, depth sorting, a faster path for unclipped sprites, group camera and some protection against separation on Climb.
- Standard route choices independent of the setup choice. All Stages visits both main forks and the six bonus-room IDs. The original game drives cutscenes, music and level logic. No difficulty scaling, new chips, save format or emulator changes.
- Reproducible ROM construction, checksum gate, BPS generation and byte comparison after reapplying the patch.

## Scope and handoff

[Known issues](KNOWN_ISSUES.md) lists important limitations affecting gameplay. [Testing](TESTING.md) distinguishes normal play from forced transitions. [Performance](PERFORMANCE.md) describes measured timing. The implementation is documented in [Memory map](MEMORY_MAP.md), [Disassembly notes](DISASSEMBLY_NOTES.md) and [Stage routing](STAGE_ROUTING.md). Resume development from [Progress](PROGRESS.md).

## Distribution

Only the patch, original modification sources, diagnostic harnesses and documentation belong in the distribution archive. Keep the resulting SFC and the original game local.
