# Matching status (P-code → bytecode round trip)

**Goal:** reassembling `src/pcode` must reproduce the original AVM1 bytecode exactly, byte for
byte. That is what makes this a *matching* disassembly rather than just a readable one.

## How to check

```bash
tools/verify.sh /path/to/sm63.swf /path/to/ffdec-cli.jar
```

1. FFDec (`-importScript`) reassembles every `.pcode` file and writes it into a copy of your SWF.
2. `tools/roundtrip.py` compares every tag with the original, recursing into sprites. For
   `PlaceObject2/3` tags it compares the clip-action bytes separately from the placement fields.
3. Negative control: changing one string in one matching block (`frame_1`) lowers the count by
   exactly one, so the import really replaces scripts.

## Current result (FFDec 26.6.0)

| | Result |
|---|---|
| Action-bearing tags (DoAction, clip actions, button actions) with identical bytecode | **8,417 / 8,430 (99.85%)** |
| Remaining mismatches | 13 blocks, all caused by unreachable code (below) |
| `PlaceObject` tags that FFDec re-serialises | 183. The actions match, and the matrix/cxform *values* are equal but bit-packed differently. This is an artifact of FFDec rewriting the tag, not a disassembly difference. |

### Fixed: negative zero

FFDec prints a pushed `-0.0` double as `0.0`, so the sign is lost on reassembly. Its parser does
accept `-0.0`. `tools/pcode_fixups.py` (run by `export.sh`) finds every `-0.0` push in the original
and patches the literal: 7 literals in 4 blocks (`C-3BackGFX` frame 4 and the `MarioHit(…, -0.0, …)`
calls in Bob-omb, Big Bully and Bully). This took the count from 8,413 to 8,417.

### Open: unreachable code (13 blocks)

Adobe's AS2 compiler emits dead instructions, typically `If L; Jump L; Push x; Return; L:`, where
both branches skip the middle. FFDec's P-code text leaves out unreachable instructions, so the
rebuilt block is 5–140 bytes shorter and its branch offsets shift. FFDec has no setting to keep them.

| Block | Bytes (orig → rebuilt) |
|---|---|
| `frame_2/DoAction_2` | 6607 → 6467 |
| `frame_5/DoAction` | 80008 → 79963 |
| `DefineSprite_2259_CheepCheepCode/frame_1/DoAction` | 1400 → 1395 |
| `DefineSprite_2543/frame_1/DoAction` (ToadNPC) | 3434 → 3429 |
| `DefineSprite_3479_PenguinCode/frame_1/DoAction_2` | 3407 → 3402 |
| `DefineSprite_4090_BigBullyCode/frame_1/DoAction_2` | 2575 → 2565 |
| `DefineSprite_4170_BullyCode/frame_1/DoAction_2` | 2622 → 2612 |
| `DefineSprite_6708/frame_14/DoAction` | 1419 → 1399 |
| `DefineSprite_6776/frame_143/DoAction` | 1789 → 1779 |
| `DefineSprite_6834/frame_1/DoAction` | 959 → 954 |
| `DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_2543_…_399` (Toad) | 889 → 884 |
| `DefineSprite_2894_C-4BackGFX/frame_1/PlaceObject2_2543_…_41` (Toad) | 3105 → 3100 |
| `DefineSprite_3131_C-4HBackGFX/frame_1/PlaceObject2_2543_…_173` (Toad) | 1253 → 1248 |

**Plan to reach 100%:** a project-owned AVM1 disassembler/assembler that emits every instruction,
reachable or not, and round-trips the full encoding (push types, constant-pool indices, branch
offsets, function header sizes). It would run alongside FFDec's P-code, which stays as the readable
view. The same tool would also replace FFDec's tag re-serialisation by writing only the action bytes
into the original tags, which removes the 183 bit-packing differences and allows a SHA-256-identical
rebuild.
