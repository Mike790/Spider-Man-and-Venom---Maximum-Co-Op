# Campaign routing

IDs below are hexadecimal. The clean game's three-byte level pointer table starts at $84C196, indexed by 3 × (ID / 2). The word at descriptor offset $1E supplies the nominal next ID through $82AEA1. $84C1FD + ID gives the selection word. $82EC83 adds twice the selected nibble. $84C23D and $84C27D provide scene and stage flags. The name pointers begin at $84C2BC. These are script IDs. Several point at the same data and some only drive story scenes.

## Verified opening in 0.3

Starting at the title with two controllers, both hero orders reached active play in 0A. Standard followed 02 → 04 → 06 → 08 → 0A. All Stages followed 02 → 04 → 3A → 06 → 08 → 0A. Both used normal exit flags without writing to memory. The chart below extends beyond that test using descriptor analysis and forced exits.

## Standard

| Segment | Original stages in order |
|---|---|
| Shared opening | 02 New York Street → 04 Climb → 06 Rooftop → 08 Alleyway → 0A The Hall |
| First choice, Spider-Man | 0C Chase → 0E Times Square → 14 |
| First choice, Venom | 10 San Francisco → 12 Central Park → 14 |
| Middle | 14 New York Street 2 → 16 The Deep → 18 Fantastic 4 HQ → 1A Fantastic 4 Lab → 1C Rooftop 2 → 1E Prospect Park → 20 Prospect Park 2 |
| Late choice, Spider-Man | 22 Police Station → 26 Manhattan Rooftop → 2C Manhattan Street 1 → 30 |
| Late choice, Venom | 24 → scripted 26 → 28 → scripted 2C → 2E → 2A Statue of Liberty → 30, subject to interstitial flags |
| Shared finale | 30 Manhattan Street 2 → 32 The End… → 34 Ruined Boys Home → FFFF terminal |

The choice words for 0C, 14 and 22 are $8200, $8000 and $8100. Both choices at 14 land on 14. The story identity can still affect subsequent scripts. $09A8 belongs to the story during transitions. Setup saves it in $1E18 and installs the selected playable identity. ExitStage reverses that operation. In a one-survivor game the port flag determines which original assignment to use.

$82EA31–$82EA80 treats 24, 28 and 2E specially. They point at $80B200. $85F863 can run prerecorded segments of 26 and 2C before resuming the Venom path. With repeated Start, the Standard test observed 26, 28, 2C, 2E, 2A and return to active co-op on 30. The intermediate 2A ID alone does not establish whether that traversal played its encounter. In All Stages, 2A was independently loaded as an active two-player stage. Test the Standard sequence again without skipping panels.

## All Stages

The following exact sequence was observed using the forced-clear harness on the current build. The last tested load was 34.

```text
02 → 04 → 3A → 06 → 08 → 0A
   → 0C → 0E → 10 → 38 → 12
   → 14 → 16 → 18 → 1A → 36 → 1C → 1E → 20
   → 22 → 40 → 3C → 26 → 3E → 2C → 2A
   → 30 → 32 → 34
```

Campaign removes the three choice prompts in this mode. NextStage joins 0E to 10 and 2C to 2A. This plays the two Manhattan maps once each and omits their extra interstitial versions. Cleared inserts the six room IDs on host completion, tracks visited rooms and restores the host flags, route and next ID. Original optional triggers remain available. The automatic insertion skips rooms already marked visited. Re-entry via an original secret trigger is still possible.

## Bonus data

$85CB02 checks eight 12-byte entries starting at $84C6F8. The high bit $4000 of the stage field encodes facing. Coordinates are raw engine values in hexadecimal. All six IDs share descriptor $85BE62. Their encounter data can vary. No extra room names are assigned here.

| Host word | Pose | X | Y | Depth | Room |
|---|---|---|---|---|---|
| 0004 | 00A6 | 0310 | 0798 | 0108 | 3A |
| 4010 | 0162 | 0640 | 02C8 | 0100 | 38 |
| 0010 | 0168 | 061A | 02C8 | 0100 | 3A |
| 401A | 0150 | 07A8 | 0210 | 0100 | 36 |
| 0022 | 009E | 0478 | 01A0 | 0100 | 3C |
| 4022 | 0010 | 030A | 016E | 0100 | 40 |
| 4026 | 0094 | 0230 | 0180 | 0110 | 3E |
| 0034 | 0088 | 01D8 | 0240 | 0100 | 3C |

The native secret path sets $0A10 to $2000 plus the room offset, stores the host in $0A96 and enters $36 + offset at $81816A. $82EAAC handles return. The added host stack is one level deep. Nested triggers, deaths inside rooms and bonus reward persistence need verification.

## Script boundaries

$0A82 bit $0020 drives prerecorded input via $82F4FE. ScriptGate parks the extra actor while this flag is set. Chase requires the original Spider-Man actor for its recorded swing. A Venom cast stalled near scroll $01EC in testing. Setup now uses the original actor for that scene and preserves the menu setting. $0330 bit 15 also excludes the late automatic Manhattan demos. $1D48 bit 14 alone was unsafe because it remained set in the next interactive map.

This chart maps stage IDs, conditional interstitials and six room destinations. It does not prove equivalence of every spawn script, boss fight or alternate objective. The terminal pointer and ending code remain original. No successful full campaign or ending is claimed.
