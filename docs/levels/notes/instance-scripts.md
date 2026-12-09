# Per-instance clip-event scripts with logic: doors, shines, switches, platforms, decorations and unnamed props

This note covers the **643 clip-event scripts** (475 `onClipEvent(load)`, 168
`onClipEvent(enterFrame)`) on **594 placements** of 65 object types in 116 layers of 91
courses. Each of these per-instance scripts does more than set literal parameters. Load
blocks that only assign literals are counted elsewhere as documented. Signs, doors, shines,
switches, platforms, enemies, decorations and 26 placed unnamed sprites (plus their child #3707) are covered here.
The trigger zones and the ToadNPC scripts have their own notes:
[triggers.md](triggers.md) and [npc-dialogue.md](npc-dialogue.md).
Per-script status is in [docs/progress/instance-scripts.csv](../../progress/instance-scripts.csv).

The object sprites themselves are described in the engine notes. This note links to them
rather than repeating them:

* collectibles, doors, switches, launchers, platforms, water, signs:
  [level-objects.md](../../engine/level-objects.md) (sections are linked per type below)
* enemies (Koopa, Big Bully, Thwomp, Pendulum, caps):
  [enemies-objects.md](../../engine/enemies-objects.md)
* King Bob-omb, King Boo and the Kamek fights:
  [bosses-cutscenes.md](../../engine/bosses-cutscenes.md)
* course props by world: [worlds-1-7-castle-mini.md](worlds-1-7-castle-mini.md),
  [world-8.md](world-8.md), [world-9.md](world-9.md)

**Conventions**

* Script paths are relative to `src/as/`. In the tables, the **Depth** column links to the
  placement's script directory, `DefineSprite_<layer>/frame_<f>/PlaceObject*_<id>_<depth>/`.
* **Cluster labels.** `L0, L1, …` label load handlers and `E0, E1, …` label enterFrame
  handlers. The labels are numbered separately for each type, largest cluster first. A
  placement with both handlers shows e.g. `E0+L2`.
* `C.` stands for `_root.Course.Char` (Mario), and `Course.` for `_root.Course`.
* "Pause-gated" means the code runs only while `_root.PauseGame == false &&
  _root.playpause == false`.
* The game runs at 32 fps (`_root.framerate = 32`). "f" means frames.
* **Load order.** Many objects follow the "defaults if undefined" pattern in their frame-1
  `DoAction`. Whether a placement's `onClipEvent(load)` runs before or after that frame-1
  action is still open ([level-objects §10](../../engine/level-objects.md#10-open-questions), Q1).
  Where an instance script depends on the order, this note says so.
* Guesses are marked **(hypothesis)**.

## 1. Method

1. **Clustering.** For every script on the work list, strings were replaced by `"S"` and
   numbers by `N`, and whitespace was collapsed. The scripts were then grouped by type and
   event. Groups that differ only in a target name were merged by hand. Each remaining
   cluster got a label (see Conventions). The values that differ inside a cluster are
   given in the **Key values** column of the tables.
2. **Placement data.** Course, layer, frame, depth, x/y, instance name and literal load
   parameters come from `data/level_objects.csv`, joined on `script_dir`.
3. **Unnamed sprites.** I read each sprite's own `DefineSprite_<id>/frame_*/DoAction.as`
   and its display list. I rendered the art with ffdec to check what it shows. The proposed
   names are in §13.
4. **Cross-checks.** Every global and every `_parent.<name>` that a script reads was
   searched in `src/as/` for its writers. Every `attachSound` linkage name was checked
   against `data/sounds.csv`. Each art/solid twin pair (same sprite, same position in a
   graphics layer and in `Platforms`) was compared value by value.

## 2. Overview

| Type | Sprite | Scripts | Placements | Clusters | Courses | Section |
|---|---|---:|---:|---:|---|---|
| ShineSpriteClip | 1002 | 61 | 36 | 19 | 1-1, 1-2, 1-4, 1-5, 2-2, … (35) | §3.1 |
| SilverStar | 3669 | 10 | 5 | 2 | 5-2 | §3.2 |
| StarCoin | 2841 | 2 | 1 | 2 | 5-2 | §3.2 |
| WheelGFX | 4713 | 1 | 1 | 1 | 5-2 | §3.2 |
| BooKeyPickup | 4426 | 2 | 2 | 1 | 4-5, 4-7 | §3.3 |
| MainDoorClip | 966 | 35 | 31 | 16 | 2-2A, 4-1, 4-2, 4-3, 4-4, … (12) | §4 |
| LockableDoor | 2480 | 13 | 8 | 10 | C-1, C-10, C-12, C-8 | §4 |
| InvisibleDoor | 2282 | 2 | 2 | 2 | 5-4, C-6 | §4 |
| SwitchClip | 3114 | 26 | 26 | 17 | 2-2A, 4-10, 4-5, 4-7, 5-5, … (13) | §5.1 |
| WaterSurface | 827 | 11 | 6 | 9 | 8-E1-2, 9-03-2, C-8, M2-1, M2-2, M2-3 | §5.2 |
| WaterPLclip | 3104 | 10 | 10 | 4 | M2-1, M2-2 | §5.3 |
| CannonClip | 2276 | 6 | 4 | 6 | 8-2, 9-03-2, Castle, M2-1 | §5.4 |
| CodedSign | 1011 | 19 | 18 | 11 | 1-1, 2-1, 2-2, 2-2A, 2-4, … (13) | §6 |
| RotatingBlockPlat | 3089 | 65 | 65 | 6 | 2-2, 2-4, 4-5, 7-3, 8-10, … (9) | §7.1 |
| PendulumCode | 3205 | 16 | 16 | 1 | M3-1, M3-2, M3-3 | §7.2 |
| FlippingPL | 3528 | 16 | 16 | 2 | M3-2, M3-3 | §7.2 |
| PendulumArrow | 7228 | 2 | 2 | 1 | M3-3 | §7.2 |
| TouchMovingGreenPlatform | 3338 | 4 | 3 | 3 | 8-6, 8-E3-1 | §7.3 |
| MovingGreenPlatform | 977 | 2 | 2 | 2 | C-4H | §7.3 |
| FallingBlockSpawner | 5190 | 14 | 14 | 1 | 7-2 | §7.4 |
| SlideBrakeBlock | 4044 | 6 | 6 | 2 | 2-3 | §7.4 |
| SwingingShip | 2427 | 1 | 1 | 1 | 7-2 | §7.4 |
| SlingStarBackGFX | 2187 | 4 | 4 | 4 | 5-4, 8-E5-2, BC-3, C-4H | §7.5 |
| ThwompClip | 5383 | 15 | 15 | 2 | 8-E2-1 | §8.1 |
| BigBullyCode | 4090 | 13 | 13 | 3 | 2-4, 5-8, 8-10-b, 9-08, 9-10, … (7) | §8.2 |
| KoopaCode | 3429 | 13 | 13 | 1 | 8-10-b, BC-2, BC-3 | §8.3 |
| KingBooWindow | 4528 | 2 | 2 | 1 | 4-10 | §8.4 |
| KingBobomb | 3913 | 1 | 1 | 1 | 1-4 | §8.4 |
| BulletBillLauncher | 2363 | 14 | 14 | 2 | 8-1, 8-15 | §8.5 |
| BobombCannonEmitter | 4677 | 3 | 3 | 1 | 5-1 | §8.5 |
| DecoLoop | 2301 | 43 | 43 | 8 | 1-3, 2-1, 2-2A, 2-5, 3-1, … (27) | §9.1 |
| DecoLoopRandomStart | 4959/5002 | 58 | 58 | 1 | 6-1, 6-1-2, 6-3 | §9.2 |
| DecoLoopJitter | 6551 | 27 | 27 | 1 | 9-03 | §9.2 |
| DecoRandomScale | 5084 | 16 | 16 | 1 | 6-3 | §9.2 |
| DecoRandomScaleStart | 5083 | 8 | 8 | 1 | 6-3 | §9.2 |
| DecoLoopPaused | 3629 | 2 | 2 | 1 | 1-3 | §9.2 |
| DecoIntroLoop | 4184 | 1 | 1 | 1 | 3-2 | §9.2 |
| #275 | 275 | 4 | 4 | 2 | 6-3, 8-11 | §9.3 |
| HeatShimmer | 573 | 4 | 4 | 2 | BC-1, BC-2, BC-3 | §9.3 |
| #3436 | 3436 | 7 | 7 | 2 | 8-E1-1, M2-3 | §9.4 |
| #3672 | 3672 | 1 | 1 | 1 | 1-2 | §10.1 |
| #3709 | 3709 | 2 | 2 | 1 | 1-4 | §10.2 |
| #3708 | 3708 | 1 | 1 | 1 | 1-4 | §10.2 |
| #3714 | 3714 | 1 | 1 | 1 | 1-4 | §10.3 |
| #5285 | 5285 | 12 | 12 | 2 | 8-1, 8-5, 9-08 | §10.4 |
| #5280 | 5280 | 4 | 4 | 2 | 8-1, 9-08 | §10.4 |
| #5273 | 5273 | 1 | 1 | 1 | 8-1 | §10.4 |
| #5550 | 5550 | 2 | 2 | 2 | 8-10-b | §10.5 |
| #5561 | 5561 | 2 | 2 | 2 | 8-10-b | §10.5 |
| #6913 | 6913 | 12 | 12 | 4 | BC-2 | §10.6 |
| #6915 | 6915 | 8 | 8 | 2 | BC-2 | §10.6 |
| #6917 | 6917 | 8 | 8 | 4 | BC-2 | §10.6 |
| #6919 | 6919 | 8 | 8 | 4 | BC-2 | §10.6 |
| #6022 | 6022 | 2 | 2 | 2 | BC-1 | §10.6 |
| #6882 | 6882 | 2 | 2 | 2 | BC-1 | §10.6 |
| #6886 | 6886 | 2 | 2 | 2 | BC-1 | §10.6 |
| #6888 | 6888 | 2 | 2 | 2 | BC-1 | §10.6 |
| #6890 | 6890 | 2 | 2 | 2 | BC-1 | §10.6 |
| #6910 | 6910 | 2 | 2 | 2 | BC-2 | §10.6 |
| #6921 | 6921 | 2 | 2 | 2 | BC-2 | §10.6 |
| #6999 | 6999 | 2 | 2 | 2 | BC-3 | §10.6 |
| #7001 | 7001 | 2 | 2 | 2 | BC-3 | §10.6 |
| #7003 | 7003 | 2 | 2 | 2 | BC-3 | §10.6 |
| FallingDebrisArt | 6908 | 1 | 1 | 1 | BC-2 | §10.6 |
| #6925 | 6925 | 1 | 1 | 1 | BC-2 | §10.6 |
| **Total** | | **643** | **594** | | | |

## 3. Collectibles

### 3.1 ShineSpriteClip (1002)

The sprite is described in
[level-objects §2.6](../../engine/level-objects.md#26-shinespriteclip-1002-and-its-appear-animation-1001). 61 scripts on 36
shines in 35 courses. All hidden shines use one idea. The load handler sets `invis = true` and
`timecount = 0`. An enterFrame handler then clears `invis` once a condition holds and
`timecount > 12`. The 12-frame delay keeps the reveal animation from playing while the
course is still being built.

**Load clusters**

* **L0 (21 placements): hidden shine with a coin slot.** It sets `invis = true`, `starnum`
  and `timecount = 0`, then takes the next slot from `Course.coincountnum` exactly like a
  coin ([level-objects §1.5](../../engine/level-objects.md#15-coin-slots-and-persistence)). If
  `coindata<course>[coinnum] == 1`, the shine starts visible.
  * This answers [level-objects §10](../../engine/level-objects.md#10-open-questions) Q3
    and corrects §2.6 ("the shine never sets `coinnum`"). These 21 shines and the two L2
    shines do own a slot.
  * The `coindata[coinnum] = 1` that their enterFrame handlers write records that **the
    shine has been revealed**, not that it was collected. When the area reloads, the
    shine is already visible and does not need its condition again.
* **L1 (5): intro-camera shines.** These set only `starnum` and `_parent.star = this`. The
  shine is not hidden.
  * The course intro camera of 1-5, 3-8 and 4-11 reads `BackGFX.star`.
  * 2-3, 2-4 and 2-5 set it, but nothing in those courses reads it.
* **L2 (2): L0 with `_parent.coincountnum`.** Used in M2-3 and M3-2. See bug B1 (§11).
* **L3 (1, 3-8):** hidden, `starnum = 15`, `_parent.star = this`, no slot.
* **L4 (1, 4-10):** hidden unless `kingBoodefeated` is already true.

**EnterFrame clusters.** The reveal condition is given per placement in the table.

* **E0 (13): reveal when `RedCoins >= 8` and write the slot.** This is the red-coin
  shine.
* **E1 (4): the Silver Star version (`SilverStars >= 5`) that also sets
  `_parent.shineappeared = true`.** Used in 1-2, 9-02, 9-11 and M2-1.
  Only the 1-2 BombF prop in 1-2BackGFX reads `shineappeared`. In the other three courses
  the flag has no effect.
* **E2 (3), E3, E7, E8:** E0 with other conditions: Silver Stars (5-2, 6-3, 6-5),
  `kingBombdefeated` (1-4), `L5VolStar` (5-4) and `bully.deadcount > 32` (5-8).
* **E4 (2-4), E5 (3-8), E6 (4-10), E10 (9-05):** reveal without writing a slot, so the
  reveal is not remembered.
* **E9 (8-E2-1):** `RedCoins >= 8` with no `timecount` delay. It writes
  `coindata[coinnum]`, but this shine's load is literal-only and never sets `coinnum`.
  The write goes to `coindata[undefined]`, so the reveal is not remembered either.
* **E11 (9-07):** unconditional reveal after 12 frames. The shine sits on BackGFX frame 6,
  which is only reached after the Kamek fight
  ([bosses-cutscenes §3.3](../../engine/bosses-cutscenes.md#33-kamek-9-07-peachs-garden--definesprite_6708-in-definesprite_6739_9-07backgfx-star-50)).
* **E12 (9-08):** reveals when `bully1.deadcount > 32` and sends `Course.FrontGFX` to
  frame 1.
* **E13 (Level1):** `RedCoins >= 8`, no delay, no slot.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 1-1 | BackGFX/1 | [595](../../../src/as/DefineSprite_3609_1-1BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_595) |  | 805.45 | 113.6 | E0+L0 | starnum 4; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 1-2 | BackGFX/1 | [379](../../../src/as/DefineSprite_3674_1-2BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_379) |  | 1239.15 | -591.3 | E1+L0 | starnum 3; slot via Course; reveal: `SilverStars >= 5` + slot write + `shineappeared` |
| 1-4 | BackGFX/3 | [843](../../../src/as/DefineSprite_3711_1-4BackGFX/frame_3/PlaceObject2_1002_ShineSpriteClip_843) |  | 943.4 | -1406.45 | E3+L0 | starnum 1; slot via Course; reveal: `kingBombdefeated == true` + slot write |
| 1-5 | BackGFX/1 | [7](../../../src/as/DefineSprite_3928_1-5BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_7) | secretstar | 2524.75 | -853.05 | L1 | starnum 5; `_parent.star = this` |
| 2-2 | BackGFX/1 | [621](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_621) |  | 441.1 | -319.05 | E0+L0 | starnum 9; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 2-3 | BackGFX/1 | [591](../../../src/as/DefineSprite_4050_2-3BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_591) |  | 821.7 | -1567 | L1 | starnum 6; `_parent.star = this` |
| 2-4 | BackGFX/1 | [118](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_118) |  | -1707.4 | -161.85 | E4 | starnum 8; reveal: `bully.deadcount > 32` |
| 2-4 | BackGFX/1 | [1325](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_1325) |  | -523.95 | -389.8 | L1 | starnum 7; `_parent.star = this` |
| 2-5 | BackGFX/1 | [155](../../../src/as/DefineSprite_4120_2-5BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_155) |  | 1342.6 | -16.05 | L1 | starnum 10; `_parent.star = this` |
| 3-5 | BackGFX/1 | [794](../../../src/as/DefineSprite_4262_3-5BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_794) |  | -561.65 | -149.95 | E0+L0 | starnum 14; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 3-8 | BackGFX/1 | [12](../../../src/as/DefineSprite_4353_3-8BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_12) | secretstar | 2474.85 | 764.4 | E5+L3 | starnum 15; `_parent.star = this`; reveal: `SilverStars >= 5` |
| 4-10 | BackGFX/1 | [193](../../../src/as/DefineSprite_4531_4-10BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_193) |  | 1655.9 | -41.4 | E6+L4 | starnum 18; reveal: `kingBoodefeated == true`; load: visible if `kingBoodefeated` |
| 4-11 | BackGFX/1 | [287](../../../src/as/DefineSprite_4574_4-11BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_287) | secretstar | 833.8 | -1985.45 | L1 | starnum 20; `_parent.star = this` |
| 4-2 | BackGFX/1 | [183](../../../src/as/DefineSprite_1012_4-2BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_183) |  | 322.95 | -422.5 | E0+L0 | starnum 19; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 5-2 | BackGFX/1 | [38](../../../src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_38) |  | 856.8 | -51 | E2+L0 | starnum 23; slot via Course; reveal: `SilverStars >= 5` + slot write |
| 5-3 | BackGFX/1 | [298](../../../src/as/DefineSprite_4749_5-3BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_298) |  | -1788.1 | -250.3 | E0+L0 | starnum 24; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 5-4 | BackGFX/1 | [161](../../../src/as/DefineSprite_4789_5-4BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_161) |  | 54.5 | -471.55 | E7+L0 | starnum 22; slot via Course; reveal: `L5VolStar == true` + slot write |
| 5-8 | BackGFX/1 | [274](../../../src/as/DefineSprite_4891_5-8BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_274) |  | 165.65 | -791 | E8+L0 | starnum 21; slot via Course; reveal: `bully.deadcount > 32` + slot write |
| 6-2 | BackGFX/1 | [396](../../../src/as/DefineSprite_4979_6-2BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_396) |  | 1131 | -112.9 | E0+L0 | starnum 29; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 6-3 | BackGFX/1 | [800](../../../src/as/DefineSprite_5080_6-3BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_800) |  | -592.65 | -630.95 | E2+L0 | starnum 27; slot via Course; reveal: `SilverStars >= 5` + slot write |
| 6-5 | BackGFX/1 | [136](../../../src/as/DefineSprite_5108_6-5BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_136) |  | -12.7 | 54.8 | E2+L0 | starnum 30; slot via Course; reveal: `SilverStars >= 5` + slot write |
| 7-5 | BackGFX/1 | [14](../../../src/as/DefineSprite_5174_7-5BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_14) |  | -962.35 | -32.2 | E0+L0 | starnum 34; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 8-2 | BackGFX/1 | [521](../../../src/as/DefineSprite_5352_8-2BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_521) |  | -0.1 | -508 | E0+L0 | starnum 37; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 8-E2-1 | BackGFX/1 | [456](../../../src/as/DefineSprite_6391_8-E2-1BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_456) |  | -275.9 | -1613.4 | E9 | starnum 40; reveal: `RedCoins >= 8` + slot write |
| 8-E5-3 | BackGFX/1 | [696](../../../src/as/DefineSprite_6458_8-E5-3BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_696) |  | 1267.05 | -149.25 | E0+L0 | starnum 42; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 9-02 | BackGFX/1 | [159](../../../src/as/DefineSprite_6518_9-02BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_159) |  | 610.15 | -13.25 | E1+L0 | starnum 45; slot via Course; reveal: `SilverStars >= 5` + slot write + `shineappeared` |
| 9-03-D | BackGFX/1 | [760](../../../src/as/DefineSprite_6561_9-03-DBackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_760) |  | 1410.2 | -361.25 | E0+L0 | starnum 46; slot via Course; reveal: `RedCoins >= 8` + slot write |
| 9-05 | BackGFX/1 | [452](../../../src/as/DefineSprite_6596_9-05BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_452) |  | 750.6 | -1971.45 | E10 | starnum 48; reveal: `RedCoins >= 8` |
| 9-07 | BackGFX/6 | [127](../../../src/as/DefineSprite_6739_9-07BackGFX/frame_6/PlaceObject3_1002_ShineSpriteClip_127) |  | 598.5 | -13.3 | E11 | starnum 50; reveal: `timecount > 12` |
| 9-08 | BackGFX/3 | [542](../../../src/as/DefineSprite_6777_9-08BackGFX/frame_3/PlaceObject3_1002_ShineSpriteClip_542) |  | 809.45 | -64.05 | E12 | starnum 51; reveal: `bully1.deadcount > 32` + `FrontGFX.gotoAndStop(1)` |
| 9-11 | BackGFX/1 | [990](../../../src/as/DefineSprite_6856_9-11BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_990) |  | 585.2 | -1038.7 | E1+L0 | starnum 54; slot via Course; reveal: `SilverStars >= 5` + slot write + `shineappeared` |
| Level1 | FrontGFX/1 | [49](../../../src/as/DefineSprite_7246_Level1FrontGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_49) |  | 75.95 | -51.7 | E13 | starnum 2; reveal: `RedCoins >= 8` |
| M1-1 | BackGFX/1 | [14](../../../src/as/DefineSprite_7022_M1-1BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_14) |  | 397.25 | -76.3 | E0+L0 | starnum 56; slot via Course; reveal: `RedCoins >= 8` + slot write |
| M2-1 | BackGFX/1 | [254](../../../src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_254) |  | 166.7 | 87.25 | E1+L0 | starnum 60; slot via Course; reveal: `SilverStars >= 5` + slot write + `shineappeared` |
| M2-3 | BackGFX/1 | [225](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_225) |  | -1548.65 | 947.95 | E0+L2 | starnum 59; slot via _parent; reveal: `RedCoins >= 8` + slot write |
| M3-2 | BackGFX/1 | [325](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_325) |  | -566.8 | -157.45 | E0+L2 | starnum 62; slot via _parent; reveal: `RedCoins >= 8` + slot write |

### 3.2 SilverStar, StarCoin and WheelGFX on the 5-2 wheel

5-2 has a big rotating wheel. Its solid is `Platforms.Wheel` and its art is a `WheelGFX`
(4713) copy whose enterFrame copies `Platforms.Wheel._rotation` (E0). The wheel itself is
described in [worlds-1-7 F6](worlds-1-7-castle-mini.md#f6-rotating-platforms-4722-5-2-and-5115-6-5-with-graphics-4713--5110).

Five Silver Stars and Star Coin 26 ride the wheel:

* **Load (L0).** Each stores its polar offset from the wheel centre (1350, 30) as
  `saverot`/`distance`. The Star Coin's L0 also sets `StarCoinNum = 26`.
* **EnterFrame (E0).** Each frame it re-places itself at
  `(1350 + sin(r)·distance, 30 − cos(r)·distance)`, where `r = rad(Wheel._rotation + 90) + saverot`.
  The `+90` cancels the sin/−cos convention, so at wheel rotation 0 the object sits at its
  placed point.
* The handler also sets `_rotation` to `r` in degrees, so the pickups spin with the wheel
  and are tilted by 90° plus their polar angle.
* Neither handler is pause-gated. Freezing the wheel also freezes them.

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 5-2 | SilverStar | BackGFX/1 | [46](../../../src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_3669_SilverStar_46) |  | 1318.4 | 75.35 | E0+L0 | orbits (1350, 30) with `Platforms.Wheel` |
| 5-2 | SilverStar | BackGFX/1 | [52](../../../src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_3669_SilverStar_52) |  | 1420.25 | -198.9 | E0+L0 | orbits (1350, 30) with `Platforms.Wheel` |
| 5-2 | SilverStar | BackGFX/1 | [58](../../../src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_3669_SilverStar_58) |  | 1132.55 | -118.05 | E0+L0 | orbits (1350, 30) with `Platforms.Wheel` |
| 5-2 | SilverStar | BackGFX/1 | [64](../../../src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_3669_SilverStar_64) |  | 1184.55 | 226.95 | E0+L0 | orbits (1350, 30) with `Platforms.Wheel` |
| 5-2 | SilverStar | BackGFX/1 | [70](../../../src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_3669_SilverStar_70) |  | 1545.5 | 132.6 | E0+L0 | orbits (1350, 30) with `Platforms.Wheel` |
| 5-2 | StarCoin | BackGFX/1 | [76](../../../src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_2841_76) |  | 1318.65 | -266.75 | E0+L0 | orbits (1350, 30) with `Platforms.Wheel`; StarCoinNum 26 |
| 5-2 | WheelGFX | BackGFX/1 | [5](../../../src/as/DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_4713_5) |  | 1350 | 30 | E0 | `_rotation = Platforms.Wheel._rotation` |

### 3.3 BooKeyPickup (4426)

The two Boo keys of 4-5 and 4-7 ([level-objects §2.7](../../engine/level-objects.md#27-key-pickups-4426-5377-2938)).

* The load handler sets `key` (`lvl4keyA`/`lvl4keyB`).
* On star 1 it goes to frame 2 (4-5) or 3 (4-7), which shows the key. On any other star
  it goes to frame 4, so the key is shown only on the first mission.
* The pickup's frame 1 installs an `onEnterFrame`. If load runs before frame 1, frame 1
  never runs after the `gotoAndStop` (see open question 1).

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 4-5 | BackGFX/1 | [267](../../../src/as/DefineSprite_4429_4-5BackGFX/frame_1/PlaceObject2_4426_267) |  | 1286 | -559.6 | L0 | key = "lvl4keyA"; gotoAndStop(2) |
| 4-7 | BackGFX/1 | [215](../../../src/as/DefineSprite_4455_4-7BackGFX/frame_1/PlaceObject2_4426_215) |  | 779.3 | -500.05 | L0 | key = "lvl4keyB"; gotoAndStop(3) |

## 4. Doors: MainDoorClip (966), LockableDoor (#2480), InvisibleDoor (2282)

The door sprites are described in [level-objects §4.1–§4.3](../../engine/level-objects.md#41-maindoorclip-966).
The full list of locked castle doors and their thresholds is in
[§4.5](../../engine/level-objects.md#45-locked-doors-in-the-game). The instance scripts follow one
template:

```
doorplace = "<target>"; locked = true; keytype = <art>;
if(<condition> || _root.CheatCastleUnlock == true) removelock = true;
doorlockfunction = function(){ C.attack = true; C.attackFrame = "Sign"; PlayMessage("<text>");
   sound "Bowser - Laugh Muffled" (castle) / "Boo" (world 4);
   onEnterFrame: pull Mario to the door, playpause = true; on Z (or C/Space) and count > 5:
   StopMessage, unpause after 5 more frames, gotoAndStop(1) }
```

**Clusters**

* **Castle threshold doors.** These are MainDoorClip L2, L4 and L12 (C-1) and L1 (C-4,
  Star Coins), and LockableDoor L0–L4. Their conditions are `TotalStars >= N` or `TotalStarCoins >= N`, and some set
  `dooropenarray`.
* **E0/E1/E2 (LockableDoor and MainDoorClip).** These re-test the same condition every
  frame and set `removelock = true` once it holds. A door therefore unlocks without
  reloading the room.
* **Bowser-key doors.** MainDoorClip L3 (C-1), L5 (C-6) and L7 (C-4H) test
  `BowserKey1`/`BowserKey2`.
  * L5 and L7 also set `dooropenarray` and `unlockitem`.
  * The C-1 copies (L3) have neither.
* **Special-shine doors.**
  * MainDoorClip L6 (C-7) and L11 (Castle) test `Star[50]` (Kamek 9-07 shine), with
    `unlockitem = "GreenStar"`. The Castle copy also needs `BowserKey1`.
  * LockableDoor L5 (C-10 → C-12-1) tests `Star[51]`, `unlockitem = "RedStar"`.
* **World 4 Boo doors.**
  * MainDoorClip L0 (7): never opens. These are fake doors with flavour text and the
    "Boo" sound.
  * L8, L9 and L10 (4-2) and L14 (4-4) are locked only on star 1. L9 opens with
    `lvl4keyA` and L10 with `lvl4keyB`.
* **L13 (2-2A):** permanently locked, "The door is locked. You can't get in...". Its
  `doortype` is 3.
* **LockableDoor L6 (C-12 → C-13-1).** It needs 32 stars and Mario.
  * Luigi gets "Your are not my Rival! Go Away and bring Mario!" (the typo is in the
    game).
  * After any message, the handler sets `_root.door = doorplace` and
    `gotoAndStop("play")`, so Mario enters C-13 anyway. This is intended: below 32 stars or
    as Luigi, C-13 is the endless staircase
    ([worlds-1-7 C-13](worlds-1-7-castle-mini.md#c-13--the-staircase-manifest)).
* **InvisibleDoor L0 (C-6 → C-O-1):** the 10-star back door.
* **InvisibleDoor L1 (5-4 → 5-5):** on load, if `L5VolErupt` or `L5VolStar` is set, it
  moves itself to `_Y = 2000`, out of reach.

Oddities B3–B5 in §11 come from these scripts: two missing sounds, doors that close on
C/Space instead of Z, and mismatched `keytype` values.

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 2-2A | MainDoorClip | BackGFX/1 | [50](../../../src/as/DefineSprite_4024_2-2ABackGFX/frame_1/PlaceObject2_966_MainDoorClip_50) |  | 224.95 | 34.25 | L13 | never opens |
| 4-1 | MainDoorClip | BackGFX/1 | [75](../../../src/as/DefineSprite_4368_4-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_75) |  | 996.4 | -1029.85 | L0 | never opens; sound `Boo` |
| 4-1 | MainDoorClip | BackGFX/1 | [84](../../../src/as/DefineSprite_4368_4-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_84) |  | 974.65 | -1029.85 | L0 | never opens; sound `Boo` |
| 4-2 | MainDoorClip | BackGFX/1 | [4](../../../src/as/DefineSprite_1012_4-2BackGFX/frame_1/PlaceObject2_966_MainDoorClip_4) |  | 250 | -15.2 | L9 | → 4-6-1; open if `lvl4keyA == true`; locked only on star 1; item lvl4keyA; sound `Boo` |
| 4-2 | MainDoorClip | BackGFX/1 | [31](../../../src/as/DefineSprite_1012_4-2BackGFX/frame_1/PlaceObject2_966_MainDoorClip_31) |  | -400 | -15.2 | L8 | → 4-4-1; locked (no unlock) on star 1 only; sound `Boo` |
| 4-2 | MainDoorClip | BackGFX/1 | [67](../../../src/as/DefineSprite_1012_4-2BackGFX/frame_1/PlaceObject2_966_MainDoorClip_67) |  | -400 | -371.75 | L10 | → 4-4-3; open if `lvl4keyB == true`; locked only on star 1; item lvl4keyB; sound `Boo` |
| 4-3 | MainDoorClip | BackGFX/1 | [118](../../../src/as/DefineSprite_4395_4-3BackGFX/frame_1/PlaceObject2_966_MainDoorClip_118) |  | -200 | -1783.9 | L0 | never opens; sound `Boo` |
| 4-4 | MainDoorClip | BackGFX/1 | [218](../../../src/as/DefineSprite_4414_4-4BackGFX/frame_1/PlaceObject2_966_MainDoorClip_218) |  | -1285.55 | 6.45 | L14 | → 4-5-1; locked (no unlock) on star 1 only; closes on C/Space; sound `Boo` |
| 4-4 | MainDoorClip | BackGFX/1 | [540](../../../src/as/DefineSprite_4414_4-4BackGFX/frame_1/PlaceObject2_966_MainDoorClip_540) |  | -100 | -1787.9 | L0 | never opens; sound `Boo` |
| 4-8 | MainDoorClip | BackGFX/1 | [42](../../../src/as/DefineSprite_4471_4-8BackGFX/frame_1/PlaceObject2_966_MainDoorClip_42) |  | 800 | 77 | L0 | never opens; sound `Boo` |
| 4-8 | MainDoorClip | BackGFX/1 | [69](../../../src/as/DefineSprite_4471_4-8BackGFX/frame_1/PlaceObject2_966_MainDoorClip_69) |  | 1380.2 | 76.95 | L0 | never opens; sound `Boo` |
| 4-8 | MainDoorClip | BackGFX/1 | [78](../../../src/as/DefineSprite_4471_4-8BackGFX/frame_1/PlaceObject2_966_MainDoorClip_78) |  | 1358.4 | 76.95 | L0 | never opens; sound `Boo` |
| 5-4 | InvisibleDoor | BackGFX/3 | [324](../../../src/as/DefineSprite_4789_5-4BackGFX/frame_3/PlaceObject2_2282_InvisibleDoor_324) |  | 34.5 | -414.1 | L1 | → 5-5; hidden if `L5VolErupt \|\| L5VolStar` |
| C-1 | LockableDoor | BackGFX/1 | [175](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_2480_175) |  | -432.35 | -696.75 | L1 | → C-5-1; open if `TotalStars >= 8`; closes on C/Space |
| C-1 | LockableDoor | BackGFX/1 | [187](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_2480_187) |  | 430.45 | -697.45 | L2 | → C-4-1; open if `TotalStarCoins >= 5`; closes on C/Space |
| C-1 | LockableDoor | BackGFX/1 | [231](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_2480_231) |  | -457.5 | -209.6 | E0+L3 | → C-5-1; open if `TotalStars >= 8`; array 3; + per-frame recheck |
| C-1 | LockableDoor | BackGFX/1 | [239](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_2480_239) |  | 457.5 | -209.6 | L4 | → C-4-1; open if `TotalStarCoins >= 5`; array 6 |
| C-1 | MainDoorClip | BackGFX/1 | [45](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_45) |  | 9 | -723.5 | L3 | → C-9-1; open if `BowserKey2 == true`; closes on C/Space |
| C-1 | MainDoorClip | BackGFX/1 | [54](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_54) |  | -9 | -723.5 | L3 | → C-9-1; open if `BowserKey2 == true`; closes on C/Space |
| C-1 | MainDoorClip | BackGFX/1 | [63](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_63) |  | -240 | -649 | L4 | → C-2-2; open if `TotalStars >= 3`; closes on C/Space |
| C-1 | MainDoorClip | BackGFX/1 | [72](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_72) |  | 240 | -649 | L4 | → C-3-2; open if `TotalStars >= 2`; closes on C/Space |
| C-1 | MainDoorClip | BackGFX/1 | [119](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_119) |  | -390 | -37 | E0+L12 | → C-2-2; open if `TotalStars >= 3`; array 2; + per-frame recheck |
| C-1 | MainDoorClip | BackGFX/1 | [128](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_128) |  | 390 | -37 | E0+L2 | → C-3-2; open if `TotalStars >= 5`; array 5; + per-frame recheck |
| C-1 | MainDoorClip | BackGFX/1 | [195](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_195) |  | -544.95 | -85.05 | E0+L2 | → C-2-1; open if `TotalStars >= 1`; array 0; + per-frame recheck |
| C-1 | MainDoorClip | BackGFX/1 | [204](../../../src/as/DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_204) |  | 551.95 | -85.05 | E0+L2 | → C-3-1; open if `TotalStars >= 2`; array 1; + per-frame recheck |
| C-10 | LockableDoor | BackGFX/1 | [86](../../../src/as/DefineSprite_3171_C-10BackGFX/frame_1/PlaceObject3_2480_86) |  | 720 | -185 | E1+L5 | → C-12-1; open if `Star[51] == true`; array 12; item RedStar; sound `BowserLaugh`; + per-frame recheck |
| C-10 | LockableDoor | BackGFX/1 | [108](../../../src/as/DefineSprite_3171_C-10BackGFX/frame_1/PlaceObject2_2480_108) |  | -222 | -14 | E0+L0 | → C-11-1; open if `TotalStars >= 24`; array 11; + per-frame recheck |
| C-12 | LockableDoor | BackGFX/1 | [7](../../../src/as/DefineSprite_3221_C-12BackGFX/frame_1/PlaceObject2_2480_7) |  | 80 | -263 | E2+L6 | → C-13-1; open if `TotalStars >= 32 && CurrentPlayer == "Mario"`; + per-frame recheck; enters anyway after message |
| C-4 | MainDoorClip | BackGFX/1 | [96](../../../src/as/DefineSprite_2894_C-4BackGFX/frame_1/PlaceObject2_966_MainDoorClip_96) |  | 1100.5 | -12.3 | L1 | → C-4-L; open if `TotalStarCoins >= 32` |
| C-4 | MainDoorClip | BackGFX/1 | [105](../../../src/as/DefineSprite_2894_C-4BackGFX/frame_1/PlaceObject2_966_MainDoorClip_105) |  | 1036.5 | -12.3 | L1 | → C-4-SC1; open if `TotalStarCoins >= 16` |
| C-4 | MainDoorClip | BackGFX/1 | [125](../../../src/as/DefineSprite_2894_C-4BackGFX/frame_1/PlaceObject2_966_MainDoorClip_125) |  | 1164.5 | -12.3 | L1 | → C-4-SC2; open if `TotalStarCoins >= 48` |
| C-4 | MainDoorClip | BackGFX/1 | [134](../../../src/as/DefineSprite_2894_C-4BackGFX/frame_1/PlaceObject2_966_MainDoorClip_134) |  | 1264.5 | -12.3 | L1 | → C-MR; open if `TotalStarCoins >= 64` |
| C-4H | MainDoorClip | BackGFX/1 | [61](../../../src/as/DefineSprite_3131_C-4HBackGFX/frame_1/PlaceObject2_966_MainDoorClip_61) |  | 397.5 | -73 | L7 | → C-9-1; open if `BowserKey2 == true`; array 4; item BowserKeyB |
| C-4H | MainDoorClip | BackGFX/1 | [70](../../../src/as/DefineSprite_3131_C-4HBackGFX/frame_1/PlaceObject2_966_MainDoorClip_70) |  | 378.5 | -73 | L7 | → C-9-1; open if `BowserKey2 == true`; array 4; item BowserKeyB |
| C-6 | InvisibleDoor | BackGFX/1 | [71](../../../src/as/DefineSprite_2961_C-6BackGFX/frame_1/PlaceObject2_2282_InvisibleDoor_71) |  | -1.6 | -95.5 | L0 | → C-O-1; open if `TotalStars >= 10`; array 7 |
| C-6 | MainDoorClip | BackGFX/1 | [35](../../../src/as/DefineSprite_2961_C-6BackGFX/frame_1/PlaceObject2_966_MainDoorClip_35) |  | -10 | 82.95 | L5 | → C-7-1; open if `BowserKey1 == true`; array 8; item BowserKeyA |
| C-6 | MainDoorClip | BackGFX/1 | [44](../../../src/as/DefineSprite_2961_C-6BackGFX/frame_1/PlaceObject2_966_MainDoorClip_44) |  | 9 | 82.95 | L5 | → C-7-1; open if `BowserKey1 == true`; array 8; item BowserKeyA |
| C-7 | MainDoorClip | BackGFX/1 | [46](../../../src/as/DefineSprite_3007_C-7BackGFX/frame_1/PlaceObject2_966_MainDoorClip_46) |  | -811.95 | 7.35 | L6 | → C-8-1; open if `Star[50] == true`; array 9; item GreenStar |
| C-7 | MainDoorClip | BackGFX/1 | [55](../../../src/as/DefineSprite_3007_C-7BackGFX/frame_1/PlaceObject2_966_MainDoorClip_55) |  | -831.95 | 7.35 | L6 | → C-8-1; open if `Star[50] == true`; array 9; item GreenStar |
| C-8 | LockableDoor | BackGFX/1 | [33](../../../src/as/DefineSprite_3115_C-8BackGFX/frame_1/PlaceObject2_2480_33) |  | 784 | -33 | E0+L0 | → C-7-3; open if `TotalStars >= 20`; array 10; sound `BowserLaugh`; + per-frame recheck |
| Castle | MainDoorClip | BackGFX/1 | [114](../../../src/as/DefineSprite_2432_CastleBackGFX/frame_1/PlaceObject2_966_MainDoorClip_114) |  | 1396.9 | 374.9 | L11 | → C-8-3; open if `Star[50] == true && BowserKey1 == true`; array 9; item GreenStar |

## 5. Switches, water and cannons

### 5.1 SwitchClip (3114)

[level-objects §3.2](../../engine/level-objects.md#32-switchclip-3114) describes the
switch: pressing it calls `Switchfunction()` and the clip stays at its `"end"` frame until
something calls `play()`. Instance scripts give it its effect, and many of them re-arm it
by calling `play()` from an `onEnterFrame` once the effect is undone.

* **L0 (M2-1, M2-2): water-level radio buttons.** Each switch sets the shared key
  `_root["M2-1WaterLevel"]` to its own value (0, −430, −180, −80 or −248) and pops back up
  when the level changes to anything else. The level starts at −200 on mini-course entry
  (M2-1BackGFX frame 12), which matches no switch, so all start up.
* **L1 (2-2A, 8-E3-1):** `Course.BackGFX.nextFrame()`, no re-arm. 8-E3-1 has two such
  switches, so each advances BackGFX once.
* **L2 (9-03-2, three switches):** `BackGFX.waterlevel = this._y`. The water rises or falls
  to the switch's own height. Each re-arms when `waterlevel` changes.
* **L13 (9-03-2):** starts pressed (`gotoAndStop("end")`) and sets `waterlevel = -60`, the
  initial level. Together with L2 this makes a four-way radio group.
* **L3 (5-5, M2-3):** `_parent.SwitchPL = true`, re-arms when the timed platform resets it
  ([worlds-1-7 F4](worlds-1-7-castle-mini.md#f4-switch-timed-platforms-tick-timers-48374842-5-5-71167130-m2-3-7071-m2-1-5196-7-2); the M2-3 timer is
  [triggers.md §3.12](triggers.md#312-tt-m2-3-switch-platform-timer-4-scripts)).
* **L4/L5 (C-8): basement drain/flood pair.**
  * L4 starts pressed. It shows "Oh No! The Castle's Basement Drain has been opened! …"
    and then sets `C8Switch = false`.
  * L5 shows the flood message and sets `C8Switch = true`.
  * Each re-arms when the other has been pressed.
  * C-8BackGFX frame 1 sets `C8Switch = false`, so every visit starts drained.
* **L6/L7 (4-5, 4-7):** `lvl4GreenSwitch`/`lvl4YellowSwitch` with a message (L6 also plays
  "Boo").
* **L8/L9 (4-10):** open King Boo's windows `w1`/`w2` and step the screen filter by
  −17.5. See [worlds-1-7 4-10](worlds-1-7-castle-mini.md#4-10--king-boo-manifest) and §8.4.
* **L10 (7-2):** plays both `traingles` (sic) rotating triangles.
* **L11 (9-03):** `_parent.Switched = true`, which sinks the gate bar #6540
  ([world-9 SwitchGateBar](world-9.md)).
* **L12 (9-03-2):** `BackGFX.Cannonvar = true`, which opens the cannon (§5.4).
* **L14 (M2-1):** `BackGFX["M2-1-SPL1I"].nextFrame()` (M2-1 switch platform, F4 7071).
* **L15/L16 (M2-3):** set `M2-3WaterLevel` to the switch's own y (226.5) or y + 20
  (1168). The water follows (§5.2), and the hint arrows #3436 fade once it passes 1000
  (§9.4).

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 2-2A | BackGFX/1 | [221](../../../src/as/DefineSprite_4024_2-2ABackGFX/frame_1/PlaceObject3_3114_SwitchClip_221) |  | 1327.85 | 69 | L1 | `BackGFX.nextFrame()`, no re-arm |
| 4-10 | BackGFX/3 | [137](../../../src/as/DefineSprite_4531_4-10BackGFX/frame_3/PlaceObject2_3114_SwitchClip_137) |  | -1907.05 | 202.95 | L8 | opens window `w1`, screen filter −17.5 |
| 4-10 | BackGFX/3 | [140](../../../src/as/DefineSprite_4531_4-10BackGFX/frame_3/PlaceObject2_3114_SwitchClip_140) |  | 557.6 | 155.5 | L9 | opens window `w2`, screen filter −17.5 |
| 4-5 | BackGFX/1 | [193](../../../src/as/DefineSprite_4429_4-5BackGFX/frame_1/PlaceObject3_3114_SwitchClip_193) |  | -1327.4 | -552.5 | L6 | `lvl4GreenSwitch`, Boo sound + message |
| 4-7 | BackGFX/1 | [151](../../../src/as/DefineSprite_4455_4-7BackGFX/frame_1/PlaceObject3_3114_SwitchClip_151) |  | 885.95 | -1077 | L7 | `lvl4YellowSwitch` + message |
| 5-5 | BackGFX/1 | [283](../../../src/as/DefineSprite_4838_5-5BackGFX/frame_1/PlaceObject2_3114_SwitchClip_283) |  | 1425.4 | 133.95 | L3 | `_parent.SwitchPL = true`, re-arm when false |
| 7-2 | BackGFX/1 | [42](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_3114_SwitchClip_42) |  | 1309.1 | -363.65 | L10 | plays both `traingles` |
| 8-E3-1 | BackGFX/1 | [429](../../../src/as/DefineSprite_6351_8-E3-1BackGFX/frame_1/PlaceObject3_3114_SwitchClip_429) |  | 1342.95 | 589.8 | L1 | `BackGFX.nextFrame()`, no re-arm |
| 8-E3-1 | BackGFX/1 | [432](../../../src/as/DefineSprite_6351_8-E3-1BackGFX/frame_1/PlaceObject3_3114_SwitchClip_432) |  | 1187.45 | 738.45 | L1 | `BackGFX.nextFrame()`, no re-arm |
| 9-03 | BackGFX/1 | [34](../../../src/as/DefineSprite_6541_9-03BackGFX/frame_1/PlaceObject2_3114_SwitchClip_34) |  | 298.4 | 676.75 | L11 | `_parent.Switched = true` |
| 9-03-2 | BackGFX/1 | [153](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject3_3114_SwitchClip_153) |  | 674 | -51.25 | L13 | starts pressed; `waterlevel = -60` |
| 9-03-2 | BackGFX/1 | [167](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject3_3114_SwitchClip_167) |  | 641.95 | -348.55 | L2 | `BackGFX.waterlevel = this._y` (-348.55), re-arm |
| 9-03-2 | BackGFX/1 | [170](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject3_3114_SwitchClip_170) |  | -22.5 | -751.35 | L2 | `BackGFX.waterlevel = this._y` (-751.35), re-arm |
| 9-03-2 | BackGFX/1 | [370](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject3_3114_SwitchClip_370) |  | 760.2 | -302.9 | L2 | `BackGFX.waterlevel = this._y` (-302.9), re-arm |
| 9-03-2 | BackGFX/1 | [393](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject2_3114_SwitchClip_393) |  | 2332.15 | 156.1 | L12 | `BackGFX.Cannonvar = true` |
| C-8 | BackGFX/1 | [170](../../../src/as/DefineSprite_3115_C-8BackGFX/frame_1/PlaceObject3_3114_SwitchClip_170) |  | 1100.25 | -14.05 | L4 | starts pressed; drain message; `C8Switch = false` |
| C-8 | BackGFX/1 | [173](../../../src/as/DefineSprite_3115_C-8BackGFX/frame_1/PlaceObject3_3114_SwitchClip_173) |  | 1310.9 | -13.8 | L5 | flood message; `C8Switch = true` |
| M2-1 | BackGFX/1 | [7](../../../src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject3_3114_SwitchClip_7) |  | 705.35 | 420.3 | L0 | `M2-1WaterLevel = 0`, re-arm when changed |
| M2-1 | BackGFX/1 | [114](../../../src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject2_3114_SwitchClip_114) |  | 406 | 129.5 | L14 | `BackGFX["M2-1-SPL1I"].nextFrame()` |
| M2-1 | BackGFX/1 | [212](../../../src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject3_3114_SwitchClip_212) |  | 694.95 | -36.55 | L0 | `M2-1WaterLevel = -430`, re-arm when changed |
| M2-1 | BackGFX/1 | [215](../../../src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject2_3114_SwitchClip_215) |  | 1444.45 | 240.5 | L0 | `M2-1WaterLevel = -180`, re-arm when changed |
| M2-2 | BackGFX/1 | [111](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject3_3114_SwitchClip_111) |  | -375.7 | 349.5 | L0 | `M2-1WaterLevel = -80`, re-arm when changed |
| M2-2 | BackGFX/1 | [171](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject3_3114_SwitchClip_171) |  | -929.6 | 181.1 | L0 | `M2-1WaterLevel = -248`, re-arm when changed |
| M2-3 | BackGFX/1 | [192](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject3_3114_SwitchClip_192) |  | -1561.45 | 226.5 | L15 | `M2-3WaterLevel = this._y` (226.5) |
| M2-3 | BackGFX/1 | [195](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject3_3114_SwitchClip_195) |  | -1545.4 | 1148 | L16 | `M2-3WaterLevel = this._y + 20` (1168) |
| M2-3 | BackGFX/1 | [414](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject2_3114_SwitchClip_414) |  | -1238.4 | 1157.35 | L3 | `_parent.SwitchPL = true`, re-arm when false |

### 5.2 WaterSurface (#827)

See [level-objects §7](../../engine/level-objects.md#7-watersurface-827). These are the
water surfaces in `<course>Water` layers whose height is scripted:

* **E0+L0 (M2-1, M2-2):** a local `Y` follows `M2-1WaterLevel` 2 px/f at a time, with a
  ±3 px dead band. It is drawn at `_Y = Y + 420`. Pause-gated.
* **E1+L1 (C-8, instance `watergfx`):** `Y` moves −0.5 px/f (water rises) while
  `C8Switch` is true and +0.5 px/f otherwise. It is clamped to [−150, 0] and drawn at
  `Y + 20`. A full flood takes 300 f ≈ 9.4 s.
* **E2+L3 (9-03-2):** follows `BackGFX.waterlevel` (2 px/f, dead band 3). The load
  initialises `waterlevel = -60`.
* **E3+L4 (M2-3):** the load sets `M2-3WaterLevel = 50`. The surface then follows it at
  5 px/f (dead band 5) and is drawn at `_Y = Y`.
* **L2 (8-E1-2):** a literal setup with a stray `de;` statement, an expression that does
  nothing.

Whether Mario swims is decided by hitTests against the `Course.Water` layer that holds
these clips. Moving the surface clip therefore moves the swim boundary **(hypothesis:
the fill below the surface is part of the clip and is what hitTest finds)**.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 8-E1-2 | Water/1 | [1](../../../src/as/DefineSprite_6333_8-E1-2Water/frame_1/PlaceObject2_827_1) |  | 1380.8 | -63 | L2 | stray `de;` statement (no effect) — WaterLength=360; polygons=30 |
| 9-03-2 | Water/1 | [1](../../../src/as/DefineSprite_6849_9-03-2Water/frame_1/PlaceObject2_827_1) |  | -392 | 0 | E2+L3 | follows `BackGFX.waterlevel` (init −60) at 2 px/f, dead band 3 — WaterDeepness=2000; WaterLength=3050; polygons=70 |
| C-8 | Water/1 | [1](../../../src/as/DefineSprite_3123_C-8Water/frame_1/PlaceObject2_827_1) | watergfx | -163.5 | 19.95 | E1+L1 | `Y` −/+0.5 px/f on `C8Switch`, clamp [−150, 0], `_Y = Y + 20` — WaterLength=1800; polygons=180; count=0; Y=0 |
| M2-1 | Water/1 | [1](../../../src/as/DefineSprite_7065_M2-1Water/frame_1/PlaceObject2_827_1) |  | -212 | 0 | E0+L0 | follows `M2-1WaterLevel` + 420 at 2 px/f, dead band 3 — WaterDeepness=2000; WaterLength=1800; polygons=100 |
| M2-2 | Water/1 | [1](../../../src/as/DefineSprite_7095_M2-2Water/frame_1/PlaceObject2_827_1) |  | -1092 | 0 | E0+L0 | follows `M2-1WaterLevel` + 420 at 2 px/f, dead band 3 — WaterDeepness=2000; WaterLength=1800; polygons=100 |
| M2-3 | Water/1 | [1](../../../src/as/DefineSprite_7107_M2-3Water/frame_1/PlaceObject2_827_1) |  | -2152 | 50 | E3+L4 | sets `M2-3WaterLevel = 50`; follows it at 5 px/f, dead band 5 — WaterDeepness=3000; WaterLength=2700; polygons=120 |

### 5.3 WaterPLclip (3104)

Floating rafts in M2-1/M2-2 ([level-objects §6.8](../../engine/level-objects.md#68-waterplclip-3104)).

* All ten load handlers place the raft at `_Y = M2-1WaterLevel + 420`, the current water
  surface (L0–L3).
* Most then clamp `_Y` to a per-raft band, for example `min(_Y, -40)` and `max(_Y, -300)`.
  This keeps a raft that starts while the water is low or high inside its shaft.
* After load the raft's own buoyancy code takes over.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| M2-1 | BackGFX/1 | [218](../../../src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_218) |  | -61.05 | 192.95 | L1 | `_Y = M2-1WaterLevel + 420`, clamp min(_Y,420) |
| M2-2 | BackGFX/1 | [155](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_155) |  | 157.3 | 219.55 | L2 | `_Y = M2-1WaterLevel + 420` |
| M2-2 | BackGFX/1 | [159](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_159) |  | 18.35 | 171.6 | L3 | `_Y = M2-1WaterLevel + 420`, clamp max(_Y,-300) |
| M2-2 | BackGFX/1 | [163](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_163) |  | -442.75 | 139.85 | L0 | `_Y = M2-1WaterLevel + 420`, clamp min(_Y,385); max(_Y,-70) |
| M2-2 | BackGFX/1 | [167](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_167) |  | -790.65 | -16.45 | L0 | `_Y = M2-1WaterLevel + 420`, clamp min(_Y,-40); max(_Y,-300) |
| M2-2 | BackGFX/1 | [180](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_180) |  | -304.7 | -39.45 | L0 | `_Y = M2-1WaterLevel + 420`, clamp min(_Y,-40); max(_Y,-300) |
| M2-2 | BackGFX/1 | [192](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_192) |  | -427.8 | -38.45 | L0 | `_Y = M2-1WaterLevel + 420`, clamp min(_Y,-40); max(_Y,-300) |
| M2-2 | BackGFX/1 | [196](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_196) |  | -647.65 | -19.4 | L0 | `_Y = M2-1WaterLevel + 420`, clamp min(_Y,-40); max(_Y,-140) |
| M2-2 | BackGFX/1 | [200](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_200) |  | -830.65 | -356.8 | L1 | `_Y = M2-1WaterLevel + 420`, clamp min(_Y,-356) |
| M2-2 | BackGFX/1 | [204](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_3104_WaterPLclip_204) |  | -745.65 | 318.6 | L0 | `_Y = M2-1WaterLevel + 420`, clamp min(_Y,385); max(_Y,-70) |

### 5.4 CannonClip (2276)

Cannon gating is described in [level-objects §5.1](../../engine/level-objects.md#51-cannonclip-2276).

* **Castle (E0+L0).** The cannon is closed (`cannonsetup = false`) below 63 stars. It
  sets `side = "Both"`, `Xpower = 30` and `Ypower = 40`. Once `TotalStars >= 63`, Mario is
  not in an attack state and 12 frames have passed, it opens.
* **8-2 (E1+L1).**
  * The load sets `Xpower 40` and `Ypower 50`, counts the keys `lvl8keyA..D` into
    `keycount` (once, at load) and takes a coin slot.
  * If the slot is already 1, it opens at once.
  * Otherwise, with at least 2 keys, it opens after 12 f and writes `coindata[coinnum] = 1`.
    The cannon then stays open on later visits.
* **9-03-2 (E2, `cannon2`).** Opens when `BackGFX.Cannonvar` is set by switch L12. It also
  sends the floating solid `Platforms.cannon` (#6847) to frame 2
  ([world-9](world-9.md), FloatingCannonBuoy/Solid).
* **M2-1 (E3, `cannon2`).** On its first frame (`firstrun == false`, set by the literal
  load) it moves to `M2-1WaterLevel + 420` and sends `Platforms.cannon` to frame 2. The
  buoy #6834 then drives it.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 8-2 | BackGFX/1 | [458](../../../src/as/DefineSprite_5352_8-2BackGFX/frame_1/PlaceObject2_2276_CannonClip_458) |  | 1 | -651.1 | E1+L1 | own coin slot; opens with ≥ 2 of `lvl8keyA..D` (then writes the slot) |
| 9-03-2 | BackGFX/1 | [1](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject2_2276_CannonClip_1) | cannon2 | 849.85 | -223.75 | E2 | opens when `BackGFX.Cannonvar` (switch 393); also `Platforms.cannon` → f2 |
| Castle | BackGFX/1 | [81](../../../src/as/DefineSprite_2432_CastleBackGFX/frame_1/PlaceObject2_2276_CannonClip_81) |  | 1028.6 | 174.8 | E0+L0 | closed unless `TotalStars >= 63`; opens after 12 f when Mario is free |
| M2-1 | BackGFX/1 | [36](../../../src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject2_2276_CannonClip_36) | cannon2 | 513.5 | 415.2 | E3 | first frame: `_Y = M2-1WaterLevel + 420`, `Platforms.cannon` → f2 |

## 6. CodedSign (1011)

The sign sprite ([level-objects §8.1](../../engine/level-objects.md#81-codedsign-1011)) shows
`signmessage`. With `picture = true`, the message is a frame label of the picture clip.
`othercamcenter` moves the camera while the sign is read.

* **L0 (1-1, 2-1, 2-2, 2-2A, 2-4):** a map picture (`1m`, `2m`, …). On star 4 it shows the
  red-coin map (`1mrc`, `2mrc`) instead. **L4 (3-5)** is the same with the labels swapped
  around (`3mrc` on star 4, else `3m2`).
* **L2 (3-2):** text sign "Cave-in Ahead" on stars 1–2, then "Notice: Cave-in has been
  cleared".
* **L1, L3, L7, L8 (tutorial, 8-E1-x and 8-E3-x):** picture signs (`goomba`, `bomb`,
  `stomp`, `refill`, `hover`, `turbo`, `rocket`) that point the camera at a named marker
  in BackGFX (`target2`, `target3`, `wawa`, `hoover`). All markers exist in their layers.
* **L6 (8-E1-1, `controls`):** `completefunction` sends `Course.Platforms` to frame 2 after
  reading. On any later visit the layer goes to frame 2 by itself: its frame 1 calls
  `nextFrame()` unless `TotalStars == 0` and Mario is left of the start. Frame 2 also
  starts the fade of the arrow #3436 (§9.4) **(hypothesis: frame 2 drops the collision that
  keeps a new player at the start until the controls have been read)**.
* **E0+L5 (8-E1-1, `Start`): the forced first sign.** It runs while `TotalStars == 0`,
  Mario is left of the sign and not respawning:
  * Mario is placed at `y = 60` once.
  * He is held in an attack pose for 60 frames.
  * He is then walked right for 12 frames (`xspeed += 3; xspeed *= 0.6`).
  * The handler plays the sign as if it had been read.
  * The camera goes to an empty clip it created 60 px above `BackGFX.sign2`
    (`sign2center<depth>`).
  * `_root.Controll = false` is written each frame, but CharCode resets it to true every
    unpaused frame, so Mario is held only by `attack = true`.
* **L9 (9-03-2):** a text sign that builds its message from `_root.CurrentPlayer`: "The
  Invisible Cap turns Mario/Luigi invisible, …".

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 1-1 | BackGFX/1 | [489](../../../src/as/DefineSprite_3609_1-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_489) |  | 689.2 | 184.05 | L0 | "1m" / "1mrc"; 2nd on star 4 |
| 2-1 | BackGFX/1 | [722](../../../src/as/DefineSprite_3969_2-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_722) |  | 956.45 | -244.4 | L0 | "2m" / "2mrc"; 2nd on star 4 |
| 2-2 | BackGFX/1 | [683](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_683) |  | 340.45 | -228.2 | L0 | "2mice" / "2mrc"; 2nd on star 4 |
| 2-2A | BackGFX/1 | [435](../../../src/as/DefineSprite_4024_2-2ABackGFX/frame_1/PlaceObject2_1011_CodedSign_435) |  | 102.55 | -1 | L0 | "2mice" / "2mrc"; 2nd on star 4 |
| 2-4 | BackGFX/1 | [1306](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_1011_CodedSign_1306) |  | -1322.4 | -121.35 | L0 | "2mmaze" / "2mrc"; 2nd on star 4 |
| 3-2 | BackGFX/1 | [422](../../../src/as/DefineSprite_4205_3-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_422) |  | 579.3 | 2167.85 | L2 | "Cave-in Ahead" / "Notice:\nCave-in\nhas been cleared"; 1st on stars 1–2 |
| 3-2 | BackGFX/1 | [432](../../../src/as/DefineSprite_4205_3-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_432) |  | 540.25 | 2533.1 | L2 | "Cave-in Ahead" / "Notice:\nCave-in\nhas been cleared"; 1st on stars 1–2 |
| 3-5 | BackGFX/1 | [430](../../../src/as/DefineSprite_4262_3-5BackGFX/frame_1/PlaceObject2_1011_CodedSign_430) |  | -914.45 | 19.1 | L4 | "3mrc" / "3m2"; 2nd on star 4 |
| 8-E1-1 | BackGFX/1 | [2](../../../src/as/DefineSprite_6280_8-E1-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_2) |  | 1133.45 | -18.25 | L3 | "goomba"; camera `target3` |
| 8-E1-1 | BackGFX/1 | [105](../../../src/as/DefineSprite_6280_8-E1-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_105) |  | 36 | 95.05 | E0+L5 | "Start"; camera = point 60 px above `sign2`; forced read (E0) |
| 8-E1-1 | BackGFX/1 | [115](../../../src/as/DefineSprite_6280_8-E1-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_115) | sign2 | 146 | 95.05 | L6 | "controls"; `completefunction`: `Platforms.gotoAndStop(2)` |
| 8-E1-1-2 | BackGFX/1 | [43](../../../src/as/DefineSprite_6304_8-E1-1-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_43) |  | 88.95 | 18.7 | L1 | "bomb"; camera `target2` |
| 8-E1-1-2 | BackGFX/1 | [323](../../../src/as/DefineSprite_6304_8-E1-1-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_323) |  | 665.5 | 56.25 | L3 | "stomp"; camera `target3` |
| 8-E1-2 | BackGFX/1 | [40](../../../src/as/DefineSprite_6322_8-E1-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_40) |  | 1204.9 | -192.2 | L7 | "refill"; camera `wawa` |
| 8-E1-2 | BackGFX/1 | [50](../../../src/as/DefineSprite_6322_8-E1-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_50) |  | 473 | -1.95 | L8 | "hover"; camera `hoover` |
| 8-E3-1 | BackGFX/1 | [6](../../../src/as/DefineSprite_6351_8-E3-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_6) |  | 776.6 | 5.05 | L1 | "turbo"; camera `target2` |
| 8-E3-2 | BackGFX/1 | [776](../../../src/as/DefineSprite_6364_8-E3-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_776) |  | 840 | 63.2 | L1 | "rocket"; camera `target2` |
| 9-03-2 | BackGFX/1 | [247](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject2_1011_CodedSign_247) |  | 1439.9 | -384.45 | L9 | "The Invisible Cap turns " + CurrentPlayer + " invisible, so he can travel through certain walls." |

## 7. Platforms

### 7.1 RotatingBlockPlat (3089)

See [level-objects §6.4](../../engine/level-objects.md#64-rotatingblockplat-3089). All 65
handlers are full parameter blocks. They count as logic because they set
`scale = _width` (L0, L4) or `scale = _xscale` (L1, L2, L3, L5), so the sprite's
`scale` % comes from how the block was placed.

* `_xscale` is exact.
* `_width` is the width in pixels of the frame-1 art, shape 3038, which is 101 px wide at
  100 %. So `scale = _width` gives 1 % too much: a block placed at 50 % becomes 50.5 %,
  32 → 32.32 and 64 → 64.64. The error is invisible in play.

Clusters:

* **L0 (41, `scale = _width`): blocks that never turn.** `rotwait "none"` with
  `rotspeed 2`, which is never used. All but one move back and forth with the motion block:
  * 2-2: blocktype 30, X 50 or Y 25
  * 2-4: blocktype 18, Y 32–76
  * 7-3: blocktypes 11 and 2, 40 px
  * 8-3: blocktypes 10 and 2, X 75–150; one 8-3 block does not move at all
* **L1 (13, `_xscale`): turning blocks.**
  * 8-8: rotwait 32 at 6 °/f, or rotwait 0 at 4 °/f (turns again at once)
  * 8-10: rotwait 0 at 1 °/f, plus a small X/Y motion
  * 8-14: rotwait 16 or 32 at 6 °/f
* **L2 (4, 8-14):** never turn, move 32 px horizontally.
* **L3 (3, M2-3):** rotwait 32 with the default 3 °/f. Only four parameters are set; the
  rest default.
* **L4 (2, 2-2):** rotwait 64 at 2 °/f, `scale = _width`.
* **L5 (2, 4-5):** rotwait 48 or 64 at 2 °/f, `scale = _xscale`.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 2-2 | BackGFX/1 | [148](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_148) |  | 1227.9 | 8.85 | L4 | blocktype 30; scale = _width; rotwait 64; Right 2°/f |
| 2-2 | BackGFX/1 | [159](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_159) |  | 1302.9 | 8.85 | L4 | blocktype 30; scale = _width; rotwait 64; Left 2°/f |
| 2-2 | BackGFX/1 | [293](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_293) |  | 942.9 | -17.15 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; Y 25/0.25/2 |
| 2-2 | BackGFX/1 | [304](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_304) |  | 1017.9 | 32.85 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; Y 25/0.25/2 |
| 2-2 | BackGFX/1 | [325](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_325) |  | 824.9 | -321 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; Y 25/0.25/2 |
| 2-2 | BackGFX/1 | [336](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_336) |  | 914.9 | -271 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; Y 25/0.25/2 |
| 2-2 | BackGFX/1 | [347](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_347) |  | 644.9 | -321 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; Y 25/0.25/2 |
| 2-2 | BackGFX/1 | [358](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_358) |  | 734.9 | -271 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; Y 25/0.25/2 |
| 2-2 | BackGFX/1 | [515](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_515) |  | 372.55 | -363 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; X 50/0.25/2 |
| 2-2 | BackGFX/1 | [526](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_526) |  | 322.55 | -413 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; X 50/0.25/2 |
| 2-2 | BackGFX/1 | [537](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_537) |  | 272.55 | -463 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; X 50/0.25/2 |
| 2-2 | BackGFX/1 | [548](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_548) |  | 322.55 | -513 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; X 50/0.25/2 |
| 2-2 | BackGFX/1 | [559](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_559) |  | 322.55 | -613 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; X 50/0.25/2 |
| 2-2 | BackGFX/1 | [570](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_570) |  | 272.55 | -663 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; X 50/0.25/2 |
| 2-2 | BackGFX/1 | [657](../../../src/as/DefineSprite_3999_2-2BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_657) |  | 372.55 | -563 | L0 | blocktype 30; scale = _width; rotwait "none"; Left 2°/f; X 50/0.25/2 |
| 2-4 | BackGFX/1 | [461](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_461) |  | -1190.6 | -43.55 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 32/0.25/2 |
| 2-4 | BackGFX/1 | [472](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_472) |  | -1254.6 | -43.55 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 32/0.25/2 |
| 2-4 | BackGFX/1 | [483](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_483) |  | -1222.6 | -43.55 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 32/0.25/2 |
| 2-4 | BackGFX/1 | [494](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_494) |  | -1158.6 | -43.55 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 32/0.25/2 |
| 2-4 | BackGFX/1 | [557](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_557) |  | -919.9 | -196.5 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 32/0.25/2 |
| 2-4 | BackGFX/1 | [568](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_568) |  | -983.9 | -218.5 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 32/0.25/2 |
| 2-4 | BackGFX/1 | [579](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_579) |  | -855.9 | -174.5 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 32/0.25/2 |
| 2-4 | BackGFX/1 | [965](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_965) |  | -363.5 | -271.5 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 49/0.25/2 |
| 2-4 | BackGFX/1 | [976](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_976) |  | -299.5 | -271.5 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 60/0.25/2 |
| 2-4 | BackGFX/1 | [987](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_987) |  | -267.5 | -357.5 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 44/0.25/2 |
| 2-4 | BackGFX/1 | [998](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_998) |  | -203.5 | -271.5 | L0 | blocktype 18; scale = _width; rotwait "none"; Left 2°/f; Y 76/0.25/2 |
| 4-5 | BackGFX/1 | [324](../../../src/as/DefineSprite_4429_4-5BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_324) |  | 978 | -224.55 | L5 | blocktype 2; scale = _xscale; rotwait 64; Left 2°/f |
| 4-5 | BackGFX/1 | [355](../../../src/as/DefineSprite_4429_4-5BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_355) |  | 868 | -324.55 | L5 | blocktype 2; scale = _xscale; rotwait 48; Right 2°/f |
| 7-3 | BackGFX/1 | [657](../../../src/as/DefineSprite_5217_7-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_657) |  | 1899.3 | -633.8 | L0 | blocktype 2; scale = _width; rotwait "none"; Left 2°/f; Y 40/0.5/2 |
| 7-3 | BackGFX/1 | [668](../../../src/as/DefineSprite_5217_7-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_668) |  | 1775.3 | -553.8 | L0 | blocktype 2; scale = _width; rotwait "none"; Left 2°/f; Y 40/0.5/2 |
| 7-3 | BackGFX/1 | [679](../../../src/as/DefineSprite_5217_7-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_679) |  | 1651.3 | -633.8 | L0 | blocktype 2; scale = _width; rotwait "none"; Left 2°/f; Y 40/0.5/2 |
| 7-3 | BackGFX/1 | [690](../../../src/as/DefineSprite_5217_7-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_690) |  | 1487.45 | -594 | L0 | blocktype 11; scale = _width; rotwait "none"; Left 2°/f; X 40/0.5/2 |
| 7-3 | BackGFX/1 | [701](../../../src/as/DefineSprite_5217_7-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_701) |  | 1455.45 | -658 | L0 | blocktype 11; scale = _width; rotwait "none"; Left 2°/f; X 40/0.5/2 |
| 7-3 | BackGFX/1 | [712](../../../src/as/DefineSprite_5217_7-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_712) |  | 1423.45 | -722 | L0 | blocktype 11; scale = _width; rotwait "none"; Left 2°/f; X 40/0.5/2 |
| 8-10 | BackGFX/1 | [152](../../../src/as/DefineSprite_5532_8-10BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_152) |  | 216.25 | -108.1 | L1 | blocktype 10; scale = _xscale; rotwait 0; Left 1°/f; X 20/1/1; Y 15/0.25/1 |
| 8-10 | BackGFX/1 | [167](../../../src/as/DefineSprite_5532_8-10BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_167) |  | 346.25 | -108.1 | L1 | blocktype 10; scale = _xscale; rotwait 0; Left 1°/f; X 20/1/1; Y 15/0.25/1 |
| 8-10 | BackGFX/1 | [178](../../../src/as/DefineSprite_5532_8-10BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_178) |  | 436.25 | -108.1 | L1 | blocktype 10; scale = _xscale; rotwait 0; Left 1°/f; X 20/1/1; Y 15/0.25/1 |
| 8-14 | BackGFX/1 | [70](../../../src/as/DefineSprite_5739_8-14BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_70) |  | 400 | -506.85 | L1 | blocktype 2; scale = _xscale; rotwait 32; Right 6°/f |
| 8-14 | BackGFX/1 | [81](../../../src/as/DefineSprite_5739_8-14BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_81) |  | 235 | -526.85 | L1 | blocktype 2; scale = _xscale; rotwait 32; Right 6°/f |
| 8-14 | BackGFX/1 | [92](../../../src/as/DefineSprite_5739_8-14BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_92) |  | 70 | -546.85 | L1 | blocktype 2; scale = _xscale; rotwait 16; Right 6°/f |
| 8-14 | BackGFX/1 | [103](../../../src/as/DefineSprite_5739_8-14BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_103) |  | -110 | -566.85 | L1 | blocktype 2; scale = _xscale; rotwait 16; Right 6°/f |
| 8-14 | BackGFX/1 | [145](../../../src/as/DefineSprite_5739_8-14BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_145) |  | 520.85 | -1031.45 | L2 | blocktype 19; scale = _xscale; rotwait "none"; Right 6°/f; X 32/0.5/2 |
| 8-14 | BackGFX/1 | [156](../../../src/as/DefineSprite_5739_8-14BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_156) |  | 584.85 | -1155.45 | L2 | blocktype 19; scale = _xscale; rotwait "none"; Right 6°/f; X 32/0.5/2 |
| 8-14 | BackGFX/1 | [167](../../../src/as/DefineSprite_5739_8-14BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_167) |  | 520.85 | -1279.45 | L2 | blocktype 19; scale = _xscale; rotwait "none"; Right 6°/f; X 32/0.5/2 |
| 8-14 | BackGFX/1 | [178](../../../src/as/DefineSprite_5739_8-14BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_178) |  | 584.85 | -1403.45 | L2 | blocktype 19; scale = _xscale; rotwait "none"; Right 6°/f; X 32/0.5/2 |
| 8-3 | BackGFX/1 | [57](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_57) |  | -714.45 | 58.45 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f; X 100/0.25/2 |
| 8-3 | BackGFX/1 | [68](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_68) |  | -314.45 | -141.55 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f; X 150/0.25/2 |
| 8-3 | BackGFX/1 | [79](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_79) |  | -504.45 | -41.55 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f; X 150/0.25/2 |
| 8-3 | BackGFX/1 | [90](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_90) |  | -614.45 | 58.45 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f; X 100/0.25/2 |
| 8-3 | BackGFX/1 | [101](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_101) |  | -514.45 | 58.45 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f; X 100/0.25/2 |
| 8-3 | BackGFX/1 | [112](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_112) |  | -754.45 | 8.45 | L0 | blocktype 2; scale = _width; rotwait "none"; Left 2°/f; X 90/0.25/1 |
| 8-3 | BackGFX/1 | [123](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_123) |  | -554.45 | 8.45 | L0 | blocktype 2; scale = _width; rotwait "none"; Left 2°/f; X 75/0.25/2 |
| 8-3 | BackGFX/1 | [134](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_134) |  | -554.45 | -41.55 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f; X 150/0.25/2 |
| 8-3 | BackGFX/1 | [145](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_145) |  | -504.45 | -91.55 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f; X 150/0.25/2 |
| 8-3 | BackGFX/1 | [156](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_156) |  | -414.45 | -141.55 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f; X 150/0.25/2 |
| 8-3 | BackGFX/1 | [167](../../../src/as/DefineSprite_5378_8-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_167) |  | -714.45 | -41.55 | L0 | blocktype 10; scale = _width; rotwait "none"; Left 2°/f |
| 8-8 | BackGFX/1 | [3](../../../src/as/DefineSprite_5481_8-8BackGFX/frame_1/PlaceObject3_3089_RotatingBlockPlat_3) |  | -267 | 30.9 | L1 | blocktype 12; scale = _xscale; rotwait 0; Right 4°/f |
| 8-8 | BackGFX/1 | [14](../../../src/as/DefineSprite_5481_8-8BackGFX/frame_1/PlaceObject3_3089_RotatingBlockPlat_14) |  | -397 | 30.9 | L1 | blocktype 12; scale = _xscale; rotwait 0; Left 4°/f |
| 8-8 | BackGFX/1 | [25](../../../src/as/DefineSprite_5481_8-8BackGFX/frame_1/PlaceObject3_3089_RotatingBlockPlat_25) |  | -527 | 30.9 | L1 | blocktype 12; scale = _xscale; rotwait 0; Right 4°/f |
| 8-8 | BackGFX/1 | [121](../../../src/as/DefineSprite_5481_8-8BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_121) |  | -556.3 | -2229.95 | L1 | blocktype 10; scale = _xscale; rotwait 32; Left 6°/f |
| 8-8 | BackGFX/1 | [132](../../../src/as/DefineSprite_5481_8-8BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_132) |  | -492.3 | -2293.95 | L1 | blocktype 10; scale = _xscale; rotwait 32; Right 6°/f |
| 8-8 | BackGFX/1 | [144](../../../src/as/DefineSprite_5481_8-8BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_144) |  | -428.3 | -2357.95 | L1 | blocktype 10; scale = _xscale; rotwait 32; Left 6°/f |
| M2-3 | BackGFX/1 | [1068](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_1068) |  | -1399.15 | 969.4 | L3 | blocktype 2; scale = _xscale; rotwait 32; Left 3 (default)°/f |
| M2-3 | BackGFX/1 | [1079](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_1079) |  | -1213.4 | 935.85 | L3 | blocktype 11; scale = _xscale; rotwait 32; Right 3 (default)°/f |
| M2-3 | BackGFX/1 | [1090](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject2_3089_RotatingBlockPlat_1090) |  | -1149.4 | 871.85 | L3 | blocktype 11; scale = _xscale; rotwait 32; Left 3 (default)°/f |

### 7.2 Clock objects: PendulumCode (3205), PendulumArrow (7228), FlippingPL (3528)

These are in the Tick-Tock Clock mini-courses M3-1, M3-2 and M3-3.

* Every load handler scales its speed by `_parent.clockspeed`, e.g.
  `speed = 900 * _parent.clockspeed`. `clockspeed = 1` is set by the M3-x BackGFX frame-1
  action.
* If a placement's load ran before its parent's frame-1 action, `clockspeed` would be
  undefined and `speed` NaN, and the object would freeze. The clocks work in the game,
  which suggests that the parent's frame-1 script runs first (open question 2).
* Pendulums: [enemies §2.15](../../engine/enemies-objects.md#215-pendulum-clock--definesprite_3205_pendulumcode). The keys
  are `distance` (rod length), `angle` (amplitude), `bellsize`, `basesize`, `thickness` and
  `offstart` (phase).
* FlippingPL: [level-objects §6.7](../../engine/level-objects.md#67-flippingpl-3528).
  * L0 sets `speed` ±1/±1.5/±2 and `scale` 1 or 2.
  * L1 sets speed only.
* PendulumArrow (7228, M3-3) takes the same parameters as PendulumCode. Its two copies
  share a pivot at (−599.2, −1111.1), with rods of 250 and 400 px and speeds 0.5 and 0.3
  **(hypothesis: the hands of the clock face)**.

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| M3-1 | PendulumCode | BackGFX/1 | [119](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_119) |  | -445.9 | -239.05 | L0 | speed 900; distance 158; angle 35; bell 50; offstart 0 |
| M3-1 | PendulumCode | BackGFX/1 | [161](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_161) |  | 418.7 | -548.95 | L0 | speed 1200; distance 250; angle 45; bell 45; offstart 0 |
| M3-1 | PendulumCode | BackGFX/1 | [227](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_227) |  | 6.7 | -919.1 | L0 | speed 900; distance 140; angle 35; bell 50; offstart 0 |
| M3-1 | PendulumCode | BackGFX/1 | [242](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_242) |  | -327.3 | -919.1 | L0 | speed 1000; distance 180; angle 34; bell 40; offstart -20 |
| M3-1 | PendulumCode | BackGFX/1 | [248](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_248) |  | -423.3 | -919.1 | L0 | speed 1000; distance 140; angle 30; bell 40; offstart 0 |
| M3-1 | PendulumCode | BackGFX/1 | [254](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_254) |  | -123.3 | -919.1 | L0 | speed 1000; distance 110; angle 40; bell 40; offstart 30 |
| M3-1 | PendulumCode | BackGFX/1 | [260](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_260) |  | 146.7 | -919.1 | L0 | speed 700; distance 90; angle 50; bell 40; offstart -30 |
| M3-1 | PendulumCode | BackGFX/1 | [266](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_266) |  | 178.7 | -919.1 | L0 | speed 1200; distance 185; angle 25; bell 40; offstart 0 |
| M3-1 | PendulumCode | BackGFX/1 | [272](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_272) |  | -189.3 | -919.1 | L0 | speed 1500; distance 260; angle 40; bell 40; offstart 0 |
| M3-1 | PendulumCode | BackGFX/1 | [334](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_334) |  | -423.3 | -919.1 | L0 | speed 2000; distance 380; angle 28; bell 50; offstart 0 |
| M3-1 | PendulumCode | BackGFX/1 | [340](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_340) |  | -519.3 | -919.1 | L0 | speed 1500; distance 210; angle 30; bell 40; offstart 0 |
| M3-1 | PendulumCode | BackGFX/1 | [346](../../../src/as/DefineSprite_7176_M3-1BackGFX/frame_1/PlaceObject2_3205_PendulumCode_346) |  | -551.3 | -919.1 | L0 | speed 1700; distance 280; angle 18; bell 40; offstart 0 |
| M3-2 | FlippingPL | BackGFX/1 | [25](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_25) |  | -882.75 | -354.15 | L1 | speed 1 °/f; scale 1 (default) |
| M3-2 | FlippingPL | BackGFX/1 | [38](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_38) |  | -475.5 | -353.5 | L0 | speed 1.5 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [40](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_40) |  | -358.5 | -353.5 | L0 | speed -1.5 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [42](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_42) |  | -511.5 | -497.5 | L0 | speed 1.5 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [44](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_44) |  | -361.5 | -497.5 | L0 | speed 1.5 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [46](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_46) |  | -875.75 | -572.55 | L0 | speed 1 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [48](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_48) |  | -646.5 | -581.5 | L0 | speed -1.5 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [50](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_50) |  | -595.5 | -353.5 | L0 | speed -1 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [52](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_52) |  | -235.5 | -394.5 | L0 | speed 1.5 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [54](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_54) |  | -236.5 | -498.5 | L0 | speed 1.5 °/f; scale 1 |
| M3-2 | FlippingPL | BackGFX/1 | [56](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_56) |  | -712.75 | -354.15 | L1 | speed 1 °/f; scale 1 (default) |
| M3-2 | FlippingPL | BackGFX/1 | [58](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_58) |  | -796.5 | -442.4 | L1 | speed 1 °/f; scale 1 (default) |
| M3-2 | FlippingPL | BackGFX/1 | [60](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_60) |  | -796.5 | -272.4 | L1 | speed 1 °/f; scale 1 (default) |
| M3-2 | FlippingPL | BackGFX/1 | [62](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3528_FlippingPL_62) |  | -422.65 | -610.55 | L0 | speed 1.5 °/f; scale 1 |
| M3-2 | PendulumCode | BackGFX/1 | [150](../../../src/as/DefineSprite_7213_M3-2BackGFX/frame_1/PlaceObject2_3205_PendulumCode_150) |  | -740.85 | -1183.7 | L0 | speed 2100; distance 330; angle 60; bell 60; offstart 0 |
| M3-3 | FlippingPL | BackGFX/1 | [25](../../../src/as/DefineSprite_7233_M3-3BackGFX/frame_1/PlaceObject2_3528_FlippingPL_25) |  | -572.5 | -498 | L0 | speed -2 °/f; scale 2 |
| M3-3 | FlippingPL | BackGFX/1 | [117](../../../src/as/DefineSprite_7233_M3-3BackGFX/frame_1/PlaceObject2_3528_FlippingPL_117) |  | -697.5 | -498 | L0 | speed 2 °/f; scale 2 |
| M3-3 | PendulumArrow | BackGFX/1 | [119](../../../src/as/DefineSprite_7233_M3-3BackGFX/frame_1/PlaceObject2_7228_PendulumArrow_119) |  | -599.2 | -1111.1 | L0 | speed 0.5; distance 250; angle 70; bell 50; offstart — |
| M3-3 | PendulumArrow | BackGFX/1 | [125](../../../src/as/DefineSprite_7233_M3-3BackGFX/frame_1/PlaceObject2_7228_PendulumArrow_125) |  | -599.2 | -1111.1 | L0 | speed 0.3; distance 400; angle 20; bell 50; offstart — |
| M3-3 | PendulumCode | BackGFX/1 | [45](../../../src/as/DefineSprite_7233_M3-3BackGFX/frame_1/PlaceObject2_3205_PendulumCode_45) |  | -395.65 | -464.1 | L0 | speed 1200; distance 210; angle 45; bell 50; offstart 0 |
| M3-3 | PendulumCode | BackGFX/1 | [51](../../../src/as/DefineSprite_7233_M3-3BackGFX/frame_1/PlaceObject2_3205_PendulumCode_51) |  | -863.45 | -464.1 | L0 | speed 1400; distance 240; angle 45; bell 60; offstart 0 |
| M3-3 | PendulumCode | BackGFX/1 | [65](../../../src/as/DefineSprite_7233_M3-3BackGFX/frame_1/PlaceObject2_3205_PendulumCode_65) |  | -395.65 | -464.1 | L0 | speed 900; distance 115; angle 45; bell 45; offstart 20 |

### 7.3 MovingGreenPlatform (977) and TouchMovingGreenPlatform (3338)

* **MovingGreenPlatform, C-4H (L0, L1).** A vertical lift pair: same parameters, one
  starting Up and one Down. Each defines the sprite's `enterframe` hook
  ([level-objects §6.2](../../engine/level-objects.md#62-movinggreenplatform-977)), which
  places a Toad (`_parent.td1`/`td2`) at `_Y − 20 − currentspeedY`. The two Toads ride the
  lifts ([npc-dialogue §2.21](npc-dialogue.md#221-c-4h-3131)).
* **TouchMovingGreenPlatform (8-6 E0, 8-E3-1 E1+L0): fade-in.** The load sets
  `_alpha = 0` and the enterFrame adds 1 per frame up to 100.
  * The sprite's own loop sets `_alpha = alpha` (default 100) every unpaused frame
    ([level-objects §6.3](../../engine/level-objects.md#63-touchmovinggreenplatform-3338)). So the
    fade only shows while the game is paused by a message (`playpause`), which freezes the
    sprite loop but not the clip event.
  * In **8-E3-1** that is the case: the L0 `OEF` hook shows "A platform has appeareed."
    (sic), centres the camera on the platform and holds `playpause` until Z/C/X. The
    platform fades in during the message.
  * In **8-6** nothing pauses the game, so the fade is overwritten at once and has no
    visible effect (see B9).

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 8-6 | TouchMovingGreenPlatform | BackGFX/1 | [399](../../../src/as/DefineSprite_5448_8-6BackGFX/frame_1/PlaceObject2_3338_TouchMovingGreenPlatform_399) |  | 1953.7 | 331.9 | E0 | _alpha=0; DirectionX=Right; DirectionY=Up; distanceX=300; distanceY=200; accelX=0.3; accelY=0.2; speedX=3; speedY=2; scale=1; disapearcount=48.333333333333336 |
| 8-6 | TouchMovingGreenPlatform | BackGFX/4 | [535](../../../src/as/DefineSprite_5448_8-6BackGFX/frame_4/PlaceObject3_3338_TouchMovingGreenPlatform_535) |  | 1535.3 | 920.55 | E0 | _alpha=0; DirectionX=Left; DirectionY=Up; distanceX=300; distanceY=200; accelX=0.3; accelY=0.2; speedX=3; speedY=2; scale=1; disapearcount=100 |
| 8-E3-1 | TouchMovingGreenPlatform | BackGFX/7 | [707](../../../src/as/DefineSprite_6351_8-E3-1BackGFX/frame_7/PlaceObject3_3338_TouchMovingGreenPlatform_707) |  | 1083.4 | 35 | E1+L0 | _alpha=0; DirectionX=Left; DirectionY=Up; distanceX=0; distanceY=300; accelX=0; accelY=0.2; speedX=0; speedY=3; scale=3; disapearcount=110; count=0 |
| C-4H | MovingGreenPlatform | BackGFX/1 | [20](../../../src/as/DefineSprite_3131_C-4HBackGFX/frame_1/PlaceObject2_977_MovingGreenPlatform_20) | toadpl | -406.4 | -187 | L0 | DirectionX=Right; DirectionY=Up; distanceX=0; distanceY=116.66666666666667; accelX=0; accelY=0.2; speedX=0; speedY=3; scale=3; pauses=false |
| C-4H | MovingGreenPlatform | BackGFX/1 | [97](../../../src/as/DefineSprite_3131_C-4HBackGFX/frame_1/PlaceObject2_977_MovingGreenPlatform_97) | toadpl2 | -336.4 | -567 | L1 | DirectionX=Right; DirectionY=Down; distanceX=0; distanceY=116.66666666666667; accelX=0; accelY=0.2; speedX=0; speedY=3; scale=3; pauses=false |

### 7.4 FallingBlockSpawner (#5190), SwingingShip (#2427), SlideBrakeBlock (4044)

* **FallingBlockSpawner, 7-2 (14 × L0):** `fallspeed = _root.gravity / 3` (0.333…). This
  corrects [level-objects §6.9](../../engine/level-objects.md#69-fallinglog-3343-and-fallingblockspawner-5190), which
  says these placements set no parameters and use the gravity/5 default.
* **SwingingShip, 7-2 (L0):** `_X += 20`, `distance 200`, `basesize 150`, `angle −50`
  ([level-objects §6.12](../../engine/level-objects.md#612-swinging-ship-2427)).
* **SlideBrakeBlock, 2-3 (L0 BackGFX art, L1 Platforms solid with `ground = true`).** These
  are three art/solid pairs of the brake block
  ([worlds-1-7 2-3](worlds-1-7-castle-mini.md#2-3--snowmans-land-manifest)).
  * The pairs are placed at x 950.3/900.3/850.3 (Platforms +3 px), start at
    `gotoAndPlay(1/41/81)` and are shifted `_X += 50/100/150`.
  * After the shift **all three pairs sit at the same x**: 1000.3 (BackGFX) and 1003.3
    (Platforms). Their animation phases are 40 frames apart.
  * The worlds note gives the placed x values (850/900/950), which are not where the blocks
    are in play. Three copies of the 150-frame loop at one point make the obstacle cycle
    about every 40–70 frames **(hypothesis about the intent)**.

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 2-3 | SlideBrakeBlock | BackGFX/1 | [3](../../../src/as/DefineSprite_4050_2-3BackGFX/frame_1/PlaceObject2_4044_3) |  | 950.3 | -222.2 | L0 | gotoAndPlay(1); _X = _X + 50 |
| 2-3 | SlideBrakeBlock | BackGFX/1 | [8](../../../src/as/DefineSprite_4050_2-3BackGFX/frame_1/PlaceObject2_4044_8) |  | 900.3 | -222.2 | L0 | gotoAndPlay(41); _X = _X + 100 |
| 2-3 | SlideBrakeBlock | BackGFX/1 | [13](../../../src/as/DefineSprite_4050_2-3BackGFX/frame_1/PlaceObject2_4044_13) |  | 850.3 | -222.2 | L0 | gotoAndPlay(81); _X = _X + 150 |
| 2-3 | SlideBrakeBlock | Platforms/1 | [2](../../../src/as/DefineSprite_4063_2-3Platforms/frame_1/PlaceObject2_4044_2) |  | 953.3 | -219.2 | L1 | gotoAndPlay(1); _X = _X + 50 |
| 2-3 | SlideBrakeBlock | Platforms/1 | [7](../../../src/as/DefineSprite_4063_2-3Platforms/frame_1/PlaceObject2_4044_7) |  | 903.3 | -219.2 | L1 | gotoAndPlay(41); _X = _X + 100 |
| 2-3 | SlideBrakeBlock | Platforms/1 | [12](../../../src/as/DefineSprite_4063_2-3Platforms/frame_1/PlaceObject2_4044_12) |  | 853.3 | -219.2 | L1 | gotoAndPlay(81); _X = _X + 150 |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [73](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_73) |  | 1371.3 | 662.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [100](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_100) |  | 1441.05 | 394.05 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [103](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_103) |  | 1402.05 | 308.05 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [106](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_106) |  | 1346.05 | 256.05 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [136](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_136) |  | 1582.3 | 662.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [139](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_139) |  | 1606.3 | 662.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [142](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_142) |  | 1630.3 | 662.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [145](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_145) |  | 1582.3 | 582.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [148](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_148) |  | 1606.3 | 592.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [151](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_151) |  | 1606.3 | 522.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [154](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_154) |  | 1630.3 | 512.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [157](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_157) |  | 1477.3 | 662.85 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [459](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_459) |  | 1657.5 | 432.75 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | FallingBlockSpawner | BackGFX/1 | [462](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_5190_462) |  | 1544.5 | 394.05 | L0 | `fallspeed = _root.gravity / 3` |
| 7-2 | SwingingShip | BackGFX/1 | [2](../../../src/as/DefineSprite_5199_7-2BackGFX/frame_1/PlaceObject2_2427_2) |  | 772.15 | -877.7 | L0 | distance=200; basesize=150; angle=-50 |

### 7.5 SlingStarBackGFX (2187)

The back half of a sling star ([level-objects §5.2](../../engine/level-objects.md#52-slingstar-slingstarbackgfx-2187-slingstarfrontgfx-2440))
has a front half `FrontGFX.ss1`. These handlers keep the two in step:

* C-4H (L0) and BC-3 (L3) copy their `_xscale` (BC-3 also sets `trackclip = "sst1"`).
* 8-E5-2 (L2) copies x, y, both scales and rotation.
* **5-4 (L1)** only does `this._y += 500`. That moves the back half 500 px down, away from
  its front half, so the sling star is probably meant to be unusable there
  **(hypothesis)**.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 5-4 | BackGFX/1 | [148](../../../src/as/DefineSprite_4789_5-4BackGFX/frame_1/PlaceObject2_2187_SlingStarBackGFX_148) |  | -182.75 | -84.45 | L1 | `this._y += 500` on load; yblast=-24; xblast=4.5 |
| 8-E5-2 | BackGFX/1 | [989](../../../src/as/DefineSprite_6444_8-E5-2BackGFX/frame_1/PlaceObject2_2187_SlingStarBackGFX_989) |  | -953.4 | 74.95 | L2 | copies x, y, scales, rotation to `FrontGFX.ss1`; otherstar=ss1; yblast=-35; xblast=3 |
| BC-3 | BackGFX/1 | [33](../../../src/as/DefineSprite_6996_BC-3BackGFX/frame_1/PlaceObject2_2187_SlingStarBackGFX_33) |  | -2999.5 | 24.65 | L3 | `trackclip = "sst1"`; copies `_xscale` to `ss1`; trackclip=sst1; otherstar=ss1; yblast=0; xblast=0 |
| C-4H | BackGFX/1 | [22](../../../src/as/DefineSprite_3131_C-4HBackGFX/frame_1/PlaceObject2_2187_SlingStarBackGFX_22) |  | -520.65 | -226.55 | L0 | copies its `_xscale` to `FrontGFX.ss1`; otherstar=ss1; yblast=-22.5; xblast=7.5 |

## 8. Enemies and bosses

### 8.1 ThwompClip (5383)

8-E2-1 places 15 Thwomps ([enemies §2.13](../../engine/enemies-objects.md#213-thwomp--definesprite_5383_thwompclip)).
Each load sets `risespeed` (6, 7 or 8), `waittime` (s × framerate), `count` (start phase)
and `groundwaittime`.

* `risespeed` has no effect. The sprite's frame 1 sets `risespeed = 3` and
  `riseaccel` unconditionally (`DefineSprite_5383_ThwompClip/frame_1/DoAction.as:41-42`),
  which overwrites the instance value if load runs first (B6).
* The other three values are guarded by "if undefined" and take effect.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 8-E2-1 | FrontGFX/2 | [42](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_42) |  | 1651 | -1454.5 | L0 | waittime 3.5 s; count 1 s; groundwait 0.5 s; risespeed 7 (ignored) |
| 8-E2-1 | FrontGFX/2 | [47](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_47) |  | 1706 | -1494.5 | L1 | waittime 4 s; count 0; groundwait 0.5 s; risespeed 7 (ignored) |
| 8-E2-1 | FrontGFX/2 | [52](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_52) |  | 1761 | -1514.5 | L0 | waittime 5.5 s; count 1 s; groundwait 1 s; risespeed 7 (ignored) |
| 8-E2-1 | FrontGFX/2 | [57](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_57) |  | 1816 | -1494.5 | L0 | waittime 5 s; count 2 s; groundwait 0.5 s; risespeed 7 (ignored) |
| 8-E2-1 | FrontGFX/2 | [62](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_62) |  | 1871 | -1454.5 | L0 | waittime 5.5 s; count 3 s; groundwait 0.75 s; risespeed 7 (ignored) |
| 8-E2-1 | FrontGFX/2 | [67](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_67) |  | 1651 | -1344.5 | L1 | waittime 4 s; count 0; groundwait 1 s; risespeed 6 (ignored) |
| 8-E2-1 | FrontGFX/2 | [72](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_72) |  | 1706 | -1384.5 | L0 | waittime 5 s; count 2 s; groundwait 1 s; risespeed 6 (ignored) |
| 8-E2-1 | FrontGFX/2 | [77](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_77) |  | 1761 | -1404.5 | L0 | waittime 4.5 s; count 3 s; groundwait 0.5 s; risespeed 6 (ignored) |
| 8-E2-1 | FrontGFX/2 | [82](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_82) |  | 1816 | -1384.5 | L0 | waittime 5.5 s; count 5.5 s; groundwait 0.5 s; risespeed 6 (ignored) |
| 8-E2-1 | FrontGFX/2 | [87](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_87) |  | 1871 | -1344.5 | L1 | waittime 4.5 s; count 0; groundwait 0.5 s; risespeed 6 (ignored) |
| 8-E2-1 | FrontGFX/2 | [92](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_92) |  | 1651 | -1564.5 | L0 | waittime 4.5 s; count 1 s; groundwait 0.5 s; risespeed 8 (ignored) |
| 8-E2-1 | FrontGFX/2 | [97](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_97) |  | 1706 | -1604.5 | L1 | waittime 4 s; count 0; groundwait 0.5 s; risespeed 8 (ignored) |
| 8-E2-1 | FrontGFX/2 | [102](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_102) |  | 1761 | -1624.5 | L0 | waittime 7.5 s; count 1 s; groundwait 1 s; risespeed 8 (ignored) |
| 8-E2-1 | FrontGFX/2 | [107](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_107) |  | 1816 | -1604.5 | L0 | waittime 6 s; count 2 s; groundwait 0.5 s; risespeed 8 (ignored) |
| 8-E2-1 | FrontGFX/2 | [112](../../../src/as/DefineSprite_6393_8-E2-1FrontGFX/frame_2/PlaceObject2_5383_ThwompClip_112) |  | 1871 | -1564.5 | L0 | waittime 6 s; count 1 s; groundwait 0.75 s; risespeed 8 (ignored) |

### 8.2 BigBullyCode (4090)

See [enemies §2.8](../../engine/enemies-objects.md#28-big-bully--definesprite_4090_bigbullycode).

* **E0 (10; 8-10-b, 9-10, BC-1, BC-3):** sets `bounceto` to Mario's x every frame
  (`C._x − Course.BackGFX._x`). The bully then always charges at Mario instead of its spawn point.
* **E1 (2-4, 5-8):** clamps `_X` to a range, [−1980, −1415] in 2-4 and [−40, 375] in 5-8,
  so the bully cannot be pushed off its platform.
* **E2 (9-08, `bully1`):** grows as it is hurt.
  * The sprite's `scale` is 2, 2.5 or 3 at HP 3, 2 or 1. The handler draws it at
    `scale·50` %, that is 100, 125 or 150 %.
  * At HP 0 it shrinks by 0.025 per frame down to 0.5.
  * `_X` is clamped to [520, 1100] and `bounceto` stays 815.
  * The sprite uses `scale` when drawing and for push resistance. Its hit box (`wide`,
    `tall`) is set once in init and does not grow **(hypothesis: the hit box stays the size
    of the scale-2 bully)**.
  * The shine (§3.1 E12) reveals when its `deadcount > 32`.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 2-4 | BackGFX/1 | [537](../../../src/as/DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject3_4090_BigBullyCode_537) | bully | -1781.15 | -87.35 | E1 | clamp _X to [-1980, -1415] |
| 5-8 | BackGFX/1 | [266](../../../src/as/DefineSprite_4891_5-8BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_266) | bully | 61.9 | -716.5 | E1 | clamp _X to [-40, 375] |
| 8-10-b | BackGFX/1 | [295](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_4090_BigBullyCode_295) |  | 268.75 | -765.95 | E0 | `bounceto` = Mario x (layer coords) every frame |
| 8-10-b | BackGFX/1 | [303](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_4090_BigBullyCode_303) |  | -20 | -754.95 | E0 | `bounceto` = Mario x (layer coords) every frame |
| 8-10-b | BackGFX/1 | [357](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_4090_BigBullyCode_357) |  | 348.45 | -1277.5 | E0 | `bounceto` = Mario x (layer coords) every frame |
| 8-10-b | BackGFX/1 | [508](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_4090_BigBullyCode_508) |  | -185.45 | -1284.45 | E0 | `bounceto` = Mario x (layer coords) every frame |
| 9-08 | BackGFX/3 | [550](../../../src/as/DefineSprite_6777_9-08BackGFX/frame_3/PlaceObject3_4090_BigBullyCode_550) | bully1 | 901.7 | 91.45 | E2 | scale 2/2.5/3 at HP 3/2/1, shrinks to 0.5 at HP 0; clamp _X to [520, 1100]; `bounceto` 815 (literal) |
| 9-10 | BackGFX/1 | [562](../../../src/as/DefineSprite_6797_9-10BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_562) |  | 1548.4 | -863.35 | E0 | `bounceto` = Mario x (layer coords) every frame |
| 9-10 | BackGFX/1 | [576](../../../src/as/DefineSprite_6797_9-10BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_576) |  | 1544.4 | -105.5 | E0 | `bounceto` = Mario x (layer coords) every frame |
| BC-1 | BackGFX/1 | [299](../../../src/as/DefineSprite_6892_BC-1BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_299) |  | -1644.25 | 549.25 | E0 | `bounceto` = Mario x (layer coords) every frame |
| BC-3 | BackGFX/1 | [189](../../../src/as/DefineSprite_6996_BC-3BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_189) |  | -1882.3 | 122.35 | E0 | `bounceto` = Mario x (layer coords) every frame |
| BC-3 | BackGFX/1 | [197](../../../src/as/DefineSprite_6996_BC-3BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_197) |  | -1150.35 | 52.5 | E0 | `bounceto` = Mario x (layer coords) every frame |
| BC-3 | BackGFX/1 | [587](../../../src/as/DefineSprite_6996_BC-3BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_587) |  | -2684.3 | 85.45 | E0 | `bounceto` = Mario x (layer coords) every frame |

### 8.3 KoopaCode (3429)

13 placements in 8-10-b, BC-2 and BC-3 do `State = "Flying"` and `_xscale = −_xscale`.
They are winged Koopas (Paratroopas) that start facing the other way
([enemies §2.5](../../engine/enemies-objects.md#25-koopa--definesprite_3429_koopacode)).

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 8-10-b | BackGFX/1 | [395](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_3429_KoopaCode_395) |  | -447.5 | -1491.95 | L0 | `State = "Flying"`; `_xscale` mirrored |
| 8-10-b | BackGFX/1 | [401](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_3429_KoopaCode_401) |  | -447.5 | -1461.95 | L0 | `State = "Flying"`; `_xscale` mirrored |
| 8-10-b | BackGFX/1 | [407](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_3429_KoopaCode_407) |  | -477.5 | -1494.95 | L0 | `State = "Flying"`; `_xscale` mirrored |
| 8-10-b | BackGFX/1 | [413](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_3429_KoopaCode_413) |  | -477.5 | -1464.95 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-2 | BackGFX/1 | [90](../../../src/as/DefineSprite_6931_BC-2BackGFX/frame_1/PlaceObject2_3429_KoopaCode_90) |  | -1555.45 | 323.85 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-2 | BackGFX/1 | [96](../../../src/as/DefineSprite_6931_BC-2BackGFX/frame_1/PlaceObject2_3429_KoopaCode_96) |  | -345.9 | 144.95 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-2 | BackGFX/1 | [305](../../../src/as/DefineSprite_6931_BC-2BackGFX/frame_1/PlaceObject2_3429_KoopaCode_305) |  | -2129.2 | 398.85 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-2 | BackGFX/1 | [458](../../../src/as/DefineSprite_6931_BC-2BackGFX/frame_1/PlaceObject2_3429_KoopaCode_458) |  | -607.85 | 162.95 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-2 | BackGFX/1 | [464](../../../src/as/DefineSprite_6931_BC-2BackGFX/frame_1/PlaceObject2_3429_KoopaCode_464) |  | -873.95 | 77.85 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-3 | BackGFX/1 | [49](../../../src/as/DefineSprite_6996_BC-3BackGFX/frame_1/PlaceObject2_3429_KoopaCode_49) |  | -275.15 | 32.5 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-3 | BackGFX/1 | [60](../../../src/as/DefineSprite_6996_BC-3BackGFX/frame_1/PlaceObject2_3429_KoopaCode_60) |  | -720.1 | 57 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-3 | BackGFX/1 | [561](../../../src/as/DefineSprite_6996_BC-3BackGFX/frame_1/PlaceObject2_3429_KoopaCode_561) |  | -2210.35 | 5 | L0 | `State = "Flying"`; `_xscale` mirrored |
| BC-3 | BackGFX/1 | [567](../../../src/as/DefineSprite_6996_BC-3BackGFX/frame_1/PlaceObject2_3429_KoopaCode_567) |  | -1927.85 | 42.5 | L0 | `State = "Flying"`; `_xscale` mirrored |

### 8.4 KingBobomb (3913) and KingBooWindow (4528)

* **KingBobomb, 1-4 (L0):** goes to frame 5, the defeated pose, if `kingBombdefeated`
  ([bosses §3.5](../../engine/bosses-cutscenes.md#35-king-bob-omb-course-1-4--definesprite_3913-clip-3912-in-definesprite_3914_1-4frontgfx)).
* **KingBooWindow, 4-10 (2 × L0):** `gotoAndStop(11)`, so the windows start open. The King
  Boo intro closes them, and switches L8/L9 (§5.1) open them again
  ([bosses §3.6](../../engine/bosses-cutscenes.md#36-king-boo-course-4-10--definesprite_933-clip-932-in-definesprite_940_4-10frontgfx)).

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 1-4 | KingBobomb | FrontGFX/3 | [40](../../../src/as/DefineSprite_3914_1-4FrontGFX/frame_3/PlaceObject2_3913_40) | boss | 795.95 | -1335.65 | L0 | `gotoAndStop(5)` if `kingBombdefeated` |
| 4-10 | KingBooWindow | BackGFX/1 | [125](../../../src/as/DefineSprite_4531_4-10BackGFX/frame_1/PlaceObject2_4528_125) | w1 | -1538.4 | -308.05 | L0 | `gotoAndStop(11)` (window open) |
| 4-10 | KingBooWindow | BackGFX/1 | [131](../../../src/as/DefineSprite_4531_4-10BackGFX/frame_1/PlaceObject2_4528_131) | w2 | 461.6 | -308.95 | L0 | `gotoAndStop(11)` (window open) |

### 8.5 BulletBillLauncher (2363) and BobombCannonEmitter (4677)

* **BulletBillLauncher** ([level-objects §5.3](../../engine/level-objects.md#53-bulletbilllauncher-2363-and-goldbill-2418)):
  * 8-15 has 13 Black launchers stacked at x 424, 24 px apart, each with
    `offset = random(500)`. Together they make a random wall of bullets.
  * 8-1 has one Red launcher with `random(200)`.
* **BobombCannonEmitter, 5-1 (3 × L0):** `gotoAndPlay(random(200) + 1)` desynchronises
  the three cannons ([worlds-1-7 5-1](worlds-1-7-castle-mini.md#5-1--lethal-lava-land-manifest)).

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 5-1 | BobombCannonEmitter | BackGFX/3 | [1](../../../src/as/DefineSprite_4678_5-1BackGFX/frame_3/PlaceObject2_4677_1) |  | 1045.4 | 68.2 | L0 | `gotoAndPlay(random(200) + 1)` |
| 5-1 | BobombCannonEmitter | BackGFX/3 | [3](../../../src/as/DefineSprite_4678_5-1BackGFX/frame_3/PlaceObject2_4677_3) |  | 1045.4 | -164.8 | L0 | `gotoAndPlay(random(200) + 1)` |
| 5-1 | BobombCannonEmitter | BackGFX/3 | [5](../../../src/as/DefineSprite_4678_5-1BackGFX/frame_3/PlaceObject2_4677_5) |  | 1045.4 | -51.8 | L0 | `gotoAndPlay(random(200) + 1)` |
| 8-1 | BulletBillLauncher | FrontGFX/1 | [31](../../../src/as/DefineSprite_5334_8-1FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_31) |  | 3937.75 | 9.45 | L1 | frame=Red; eat=true; chase=true; limit=1; onlyleft=true; lockedside=true; waittime=220; addrandomly=true; offset = random(200) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [575](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_575) |  | 424 | -50.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [577](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_577) |  | 424 | -74.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [579](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_579) |  | 424 | -98.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [581](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_581) |  | 424 | -122.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [583](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_583) |  | 424 | -146.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [585](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_585) |  | 424 | -170.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [587](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_587) |  | 424 | -194.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [589](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_589) |  | 424 | -218.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [591](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_591) |  | 424 | -242.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [593](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_593) |  | 424 | -266.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [595](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_595) |  | 424 | -290.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [597](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_597) |  | 424 | -314.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |
| 8-15 | BulletBillLauncher | FrontGFX/1 | [599](../../../src/as/DefineSprite_5753_8-15FrontGFX/frame_1/PlaceObject3_2363_BulletBillLauncher_599) |  | 424 | -338.05 | L0 | frame=Black; eat=false; chase=false; waittime=500; addrandomly=true; enemyhurt=false; offset = random(500) |

## 9. Decorations and effects

### 9.1 Sprite 2301 ("DecoLoop") is the cap box

`data/sprite_names.csv` names 2301 `DecoLoop` ("pause-aware looping animation"). It is in
fact the **cap box** of [enemies §2.18](../../engine/enemies-objects.md#218-caps--definesprite_2302_capwingcode-2303_capmetalcode-2304_capstarmancode-2305_capinviscode).
Frame 3 tests Mario and calls `starfunction()`, and frames 4–60 play the pop and return to
frame 3. The four `Cap*Code` sprites wrap it, but courses also place 2301 directly (43
placements). Their load handlers define `starfunction` themselves:

| Cluster | Flag set | Music | `PowerTimer` |
|---|---|---|---|
| L0 (15) | `Invisible` | WingCap | 10–30 s, 6-5: 6.4e10 f |
| L1 (14) | `Metal` | **MetalCap** | 6–30 s; 2-5: 9.6e12 f |
| L2 (6) | `WingCap` | WingCap | 20–45 s |
| L3 (3) | `Invincible` | WingCap | 10–30 s |
| L4, L6 (2-5, 6-5) | `Invisible`, clears `Metal`/`Invincible` | WingCap | 6.4e10 / 6.4e11 f |
| L5, L7 (2-5, 6-5) | `Invincible`, clears the others | **MetalCap** | 3.2e9 / 9.6e10 f |

* Unlike the `Cap*Code` wrappers, which always play the WingCap track, the placed Metal
  boxes start the MetalCap music.
* L5/L7 pair Invincible with the Metal track.
* The huge timers in 2-5 (Inside the Igloo) and 6-5 make the power last for the rest of
  the visit. 9.6e12 frames is about 9,500 years. The L4–L7 boxes also clear the other
  flags, so the player can switch between permanent powers.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 1-3 | BackGFX/1 | [406](../../../src/as/DefineSprite_3619_1-3BackGFX/frame_1/PlaceObject3_2301_406) |  | -2607.3 | -808.15 | L2 | WingCap on; WingCap music; 45 s |
| 2-1 | BackGFX/1 | [463](../../../src/as/DefineSprite_3969_2-1BackGFX/frame_1/PlaceObject3_2301_463) |  | -391.4 | -431.95 | L2 | WingCap on; WingCap music; 30 s |
| 2-2A | BackGFX/4 | [445](../../../src/as/DefineSprite_4024_2-2ABackGFX/frame_4/PlaceObject3_2301_445) |  | 1277.35 | 50 | L3 | Invincible on; WingCap music; 10 s |
| 2-5 | BackGFX/1 | [137](../../../src/as/DefineSprite_4120_2-5BackGFX/frame_1/PlaceObject2_2301_137) |  | 1334.4 | 71.95 | L4 | Invisible on, Metal,Invincible off; WingCap music; 6.4e+10 f (permanent) |
| 2-5 | BackGFX/1 | [313](../../../src/as/DefineSprite_4120_2-5BackGFX/frame_1/PlaceObject3_2301_313) |  | 107.5 | -119.05 | L5 | Invincible on, Invisible,Metal off; MetalCap music; 3.2e+09 f (permanent) |
| 2-5 | BackGFX/1 | [315](../../../src/as/DefineSprite_4120_2-5BackGFX/frame_1/PlaceObject2_2301_315) |  | -108.5 | -119.05 | L4 | Invisible on, Metal,Invincible off; WingCap music; 6.4e+10 f (permanent) |
| 2-5 | BackGFX/1 | [317](../../../src/as/DefineSprite_4120_2-5BackGFX/frame_1/PlaceObject3_2301_317) |  | -17.5 | 19.9 | L1 | Metal on; MetalCap music; 9.6e+12 f (permanent) |
| 2-5 | BackGFX/1 | [319](../../../src/as/DefineSprite_4120_2-5BackGFX/frame_1/PlaceObject3_2301_319) |  | 0.5 | -4.1 | L1 | Metal on; MetalCap music; 9.6e+12 f (permanent) |
| 2-5 | BackGFX/1 | [321](../../../src/as/DefineSprite_4120_2-5BackGFX/frame_1/PlaceObject3_2301_321) |  | 18.5 | 19.9 | L1 | Metal on; MetalCap music; 9.6e+12 f (permanent) |
| 3-1 | BackGFX/1 | [620](../../../src/as/DefineSprite_4171_3-1BackGFX/frame_1/PlaceObject2_2301_620) |  | 86.45 | -0.05 | L0 | Invisible on; WingCap music; 30 s |
| 3-3 | BackGFX/1 | [390](../../../src/as/DefineSprite_4292_3-3BackGFX/frame_1/PlaceObject3_2301_390) |  | 459.7 | 1896.65 | L1 | Metal on; MetalCap music; 30 s |
| 3-3 | BackGFX/1 | [504](../../../src/as/DefineSprite_4292_3-3BackGFX/frame_1/PlaceObject3_2301_504) |  | 963.4 | -25.55 | L0 | Invisible on; WingCap music; 30 s |
| 3-6 | BackGFX/1 | [204](../../../src/as/DefineSprite_4311_3-6BackGFX/frame_1/PlaceObject3_2301_204) |  | 1526.4 | 304.95 | L1 | Metal on; MetalCap music; 15 s |
| 3-6 | BackGFX/1 | [206](../../../src/as/DefineSprite_4311_3-6BackGFX/frame_1/PlaceObject3_2301_206) |  | 1840.35 | 431.95 | L1 | Metal on; MetalCap music; 10 s |
| 4-1 | BackGFX/1 | [158](../../../src/as/DefineSprite_4368_4-1BackGFX/frame_1/PlaceObject2_2301_158) |  | 1208.4 | 140.9 | L0 | Invisible on; WingCap music; 30 s |
| 4-7 | BackGFX/1 | [246](../../../src/as/DefineSprite_4455_4-7BackGFX/frame_1/PlaceObject2_2301_246) |  | 322.95 | -425.85 | L0 | Invisible on; WingCap music; 30 s |
| 4-7 | BackGFX/1 | [268](../../../src/as/DefineSprite_4455_4-7BackGFX/frame_1/PlaceObject2_2301_268) |  | 892.45 | -334.35 | L0 | Invisible on; WingCap music; 30 s |
| 5-1 | BackGFX/1 | [123](../../../src/as/DefineSprite_4678_5-1BackGFX/frame_1/PlaceObject3_2301_123) |  | 624.9 | -554.75 | L1 | Metal on; MetalCap music; 30 s |
| 5-3 | BackGFX/1 | [496](../../../src/as/DefineSprite_4749_5-3BackGFX/frame_1/PlaceObject3_2301_496) |  | -2215.6 | -710.95 | L1 | Metal on; MetalCap music; 30 s |
| 5-5 | BackGFX/1 | [125](../../../src/as/DefineSprite_4838_5-5BackGFX/frame_1/PlaceObject3_2301_125) |  | 219.5 | 32.95 | L1 | Metal on; MetalCap music; 20 s |
| 5-5 | BackGFX/1 | [127](../../../src/as/DefineSprite_4838_5-5BackGFX/frame_1/PlaceObject3_2301_127) |  | 1385.4 | 112.95 | L1 | Metal on; MetalCap music; 10 s |
| 6-3 | BackGFX/1 | [861](../../../src/as/DefineSprite_5080_6-3BackGFX/frame_1/PlaceObject3_2301_861) |  | -1468.05 | -1304.4 | L2 | WingCap on; WingCap music; 20 s |
| 6-4 | BackGFX/1 | [201](../../../src/as/DefineSprite_5045_6-4BackGFX/frame_1/PlaceObject3_2301_201) |  | -607 | -857.5 | L2 | WingCap on; WingCap music; 25 s |
| 6-5 | BackGFX/1 | [297](../../../src/as/DefineSprite_5108_6-5BackGFX/frame_1/PlaceObject2_2301_297) |  | -549.25 | 671.95 | L0 | Invisible on; WingCap music; 6.4e+10 f (permanent) |
| 6-5 | BackGFX/1 | [1402](../../../src/as/DefineSprite_5108_6-5BackGFX/frame_1/PlaceObject2_2301_1402) |  | -736.2 | 823.95 | L6 | Invisible on, Invincible off; WingCap music; 6.4e+11 f (permanent) |
| 6-5 | BackGFX/1 | [1579](../../../src/as/DefineSprite_5108_6-5BackGFX/frame_1/PlaceObject3_2301_1579) |  | 573.15 | 805.95 | L7 | Invincible on, Invisible off; MetalCap music; 9.6e+10 f (permanent) |
| 8-10 | BackGFX/1 | [150](../../../src/as/DefineSprite_5532_8-10BackGFX/frame_1/PlaceObject3_2301_150) |  | -648.45 | -16.2 | L3 | Invincible on; WingCap music; 20 s |
| 8-4 | BackGFX/1 | [67](../../../src/as/DefineSprite_5406_8-4BackGFX/frame_1/PlaceObject3_2301_67) |  | 1031.45 | -74.5 | L1 | Metal on; MetalCap music; 6 s |
| 8-4 | BackGFX/1 | [368](../../../src/as/DefineSprite_5406_8-4BackGFX/frame_1/PlaceObject2_2301_368) |  | 1612.75 | -302.7 | L0 | Invisible on; WingCap music; 30 s |
| 8-6 | BackGFX/1 | [334](../../../src/as/DefineSprite_5448_8-6BackGFX/frame_1/PlaceObject2_2301_334) |  | 1574.3 | 926.4 | L0 | Invisible on; WingCap music; 10 s |
| 9-03-2 | BackGFX/1 | [173](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject3_2301_173) |  | 1169.4 | -258.6 | L1 | Metal on; MetalCap music; 15 s |
| 9-03-2 | BackGFX/1 | [175](../../../src/as/DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject3_2301_175) |  | 1141.4 | -429.7 | L0 | Invisible on; WingCap music; 30 s |
| C-10 | BackGFX/1 | [201](../../../src/as/DefineSprite_3171_C-10BackGFX/frame_1/PlaceObject3_2301_201) |  | -234.5 | -861.95 | L3 | Invincible on; WingCap music; 30 s |
| C-8 | BackGFX/1 | [168](../../../src/as/DefineSprite_3115_C-8BackGFX/frame_1/PlaceObject3_2301_168) |  | 291.45 | -346.5 | L1 | Metal on; MetalCap music; 30 s |
| Castle | BackGFX/2 | [147](../../../src/as/DefineSprite_2432_CastleBackGFX/frame_2/PlaceObject3_2301_147) |  | 5.4 | -1026 | L2 | WingCap on; WingCap music; 30 s |
| K-1 | BackGFX/1 | [129](../../../src/as/DefineSprite_3431_K-1BackGFX/frame_1/PlaceObject2_2301_129) |  | 2512.35 | -17.55 | L0 | Invisible on; WingCap music; 20 s |
| K-1 | BackGFX/1 | [555](../../../src/as/DefineSprite_3431_K-1BackGFX/frame_1/PlaceObject3_2301_555) |  | 2621.15 | -610.45 | L2 | WingCap on; WingCap music; 30 s |
| M1-1 | BackGFX/1 | [95](../../../src/as/DefineSprite_7022_M1-1BackGFX/frame_1/PlaceObject2_2301_95) |  | 494.5 | -46.05 | L0 | Invisible on; WingCap music; 30 s |
| M2-1 | BackGFX/1 | [234](../../../src/as/DefineSprite_7072_M2-1BackGFX/frame_1/PlaceObject2_2301_234) |  | 998.95 | 225.45 | L0 | Invisible on; WingCap music; 30 s |
| M2-2 | BackGFX/1 | [34](../../../src/as/DefineSprite_7086_M2-2BackGFX/frame_1/PlaceObject2_2301_34) |  | -555.6 | 374.05 | L0 | Invisible on; WingCap music; 30 s |
| M2-3 | BackGFX/1 | [338](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject3_2301_338) |  | -2003.85 | 1135.35 | L0 | Invisible on; WingCap music; 12 s |
| M2-3 | BackGFX/1 | [340](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject2_2301_340) |  | 173.5 | 1148.5 | L0 | Invisible on; WingCap music; 12 s |
| M2-3 | BackGFX/1 | [1516](../../../src/as/DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject3_2301_1516) |  | -1559.95 | 180.4 | L1 | Metal on; MetalCap music; 30 s |

### 9.2 Random-start decorations

Load handlers that desynchronise looping decorations:

* **DecoLoopRandomStart (4959, 5002; 58):** `gotoAndPlay(random(45 or 50) + 1)` and a
  random scale of 90–109 % (6-1, 6-1-2, 6-3).
* **DecoRandomScale (5084; 16) and DecoRandomScaleStart (5083; 8):** the same, with
  `random(20)` and `random(50)` start frames.
* **DecoLoopJitter (6551; 27, 9-03):** `gotoAndPlay(random(100) + 1)`.
* **DecoLoopPaused (3629; 2, 1-3):** `gotoAndPlay(50)`.
* **DecoIntroLoop (4184; 3-2):** `gotoAndPlay(135)`, which skips the intro part of the
  loop.

Some of these sprites install their pause-aware `onEnterFrame` on a frame after frame 1:

* 5002 on frame 31
* 5083 on frame 17
* 6551 on frame 61

A copy whose random start is past that setup frame skips it on the first pass. It then
plays without pause awareness until it loops back. 3629, 4184, 3708 and 3709 install their
loop on frame 1, so a `gotoAndPlay` from load always skips it on the first pass. This only matters if the instance load
runs before the setup frame (open question 1).

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 1-3 | DecoLoopPaused | FrontGFX/1 | [73](../../../src/as/DefineSprite_3633_1-3FrontGFX/frame_1/PlaceObject2_3629_73) |  | -1410.4 | -312.15 | L0 | `gotoAndPlay(50)` |
| 1-3 | DecoLoopPaused | FrontGFX/1 | [97](../../../src/as/DefineSprite_3633_1-3FrontGFX/frame_1/PlaceObject2_3629_97) |  | -2409.55 | -765.5 | L0 | `gotoAndPlay(50)` |
| 3-2 | DecoIntroLoop | BackGFX/1 | [7](../../../src/as/DefineSprite_4205_3-2BackGFX/frame_1/PlaceObject2_4184_7) |  | 2197.35 | -544.95 | L0 | `gotoAndPlay(135)` |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [80](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_5002_80) |  | -441.95 | 331.95 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [82](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_5002_82) |  | -511.95 | 341.95 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [84](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_5002_84) |  | -571.95 | 351.95 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [86](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_5002_86) |  | -631.95 | 361.95 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [88](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_4959_88) |  | 291 | 86.95 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [90](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_4959_90) |  | 361 | 86.95 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [92](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_4959_92) |  | 301 | 96.95 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [94](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_4959_94) |  | 348 | 92.95 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [96](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_4959_96) |  | 388 | 102.95 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [98](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_4959_98) |  | 388 | 82.95 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1 | DecoLoopRandomStart | FrontGFX/1 | [100](../../../src/as/DefineSprite_5003_6-1FrontGFX/frame_1/PlaceObject2_4959_100) |  | 318 | 76.95 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1-2 | DecoLoopRandomStart | FrontGFX/1 | [135](../../../src/as/DefineSprite_4964_6-1-2FrontGFX/frame_1/PlaceObject2_4959_135) |  | 706.4 | -180 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1-2 | DecoLoopRandomStart | FrontGFX/1 | [137](../../../src/as/DefineSprite_4964_6-1-2FrontGFX/frame_1/PlaceObject2_4959_137) |  | 776.4 | -180 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1-2 | DecoLoopRandomStart | FrontGFX/1 | [139](../../../src/as/DefineSprite_4964_6-1-2FrontGFX/frame_1/PlaceObject2_4959_139) |  | 716.4 | -170 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1-2 | DecoLoopRandomStart | FrontGFX/1 | [141](../../../src/as/DefineSprite_4964_6-1-2FrontGFX/frame_1/PlaceObject2_4959_141) |  | 763.4 | -174 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1-2 | DecoLoopRandomStart | FrontGFX/1 | [143](../../../src/as/DefineSprite_4964_6-1-2FrontGFX/frame_1/PlaceObject2_4959_143) |  | 803.4 | -164 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1-2 | DecoLoopRandomStart | FrontGFX/1 | [145](../../../src/as/DefineSprite_4964_6-1-2FrontGFX/frame_1/PlaceObject2_4959_145) |  | 803.4 | -184 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-1-2 | DecoLoopRandomStart | FrontGFX/1 | [147](../../../src/as/DefineSprite_4964_6-1-2FrontGFX/frame_1/PlaceObject2_4959_147) |  | 733.4 | -190 | L0 | `gotoAndPlay(random(45) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [53](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_53) |  | -1067.55 | -244.95 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [55](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_55) |  | -1027.45 | -272.55 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [57](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_57) |  | -985.45 | -261 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [59](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_59) |  | -1060.45 | -319 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [61](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_61) |  | -1003.55 | -338 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [63](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_63) |  | -1027.45 | -307 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [81](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_81) |  | -789.45 | -505.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [83](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_83) |  | -708.45 | -521.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [85](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_85) |  | -629.45 | -503.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [87](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_87) |  | -551.45 | -509.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [89](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_89) |  | -473.45 | -471.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [91](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_91) |  | -309.45 | -465.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [93](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_93) |  | -233.45 | -505.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [95](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_95) |  | -153.45 | -469.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [97](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_97) |  | -615.45 | -623.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [99](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_99) |  | -537.45 | -655.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [101](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_101) |  | -451.45 | -631.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [103](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_103) |  | -251.45 | -673.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [105](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_105) |  | -282.45 | -597.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [107](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_107) |  | -617.45 | -696.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [109](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_109) |  | -561.45 | -759.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [111](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_111) |  | -477.45 | -765.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [113](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_113) |  | -337.45 | -783.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [115](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_115) |  | -263.45 | -741.8 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [117](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_117) |  | -533 | -569 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [119](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_119) |  | -504.35 | -704 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [153](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_153) |  | -1339.55 | -1200.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [155](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_155) |  | -1275.55 | -1288.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [157](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_157) |  | -1165.55 | -1192.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [159](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_159) |  | -1239.55 | -1200.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [161](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_161) |  | -1131.55 | -1280.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [163](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_163) |  | -1060.45 | -1196.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [165](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_165) |  | -1318.55 | -1354.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [167](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_167) |  | -1218.55 | -1348.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [169](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_169) |  | -1053.55 | -1348.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [171](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_171) |  | -925.55 | -1212.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [173](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_173) |  | -951.55 | -1300.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [175](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_175) |  | -840.45 | -1256.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [177](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_177) |  | -777.55 | -1184.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoLoopRandomStart | FrontGFX/1 | [179](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5002_179) |  | -793.55 | -1328.6 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [121](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_121) |  | -387.45 | -505.8 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [123](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_123) |  | -413.45 | -572.2 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [125](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_125) |  | -413.45 | -607.8 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [127](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_127) |  | -373.45 | -659.4 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [129](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_129) |  | -428 | -702 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [131](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_131) |  | -180 | -557.8 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [133](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_133) |  | -153.45 | -612 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [135](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_135) |  | -134 | -628 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [137](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_137) |  | -169.45 | -686.5 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [139](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_139) |  | -148.5 | -738.5 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [141](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_141) |  | -760 | -602 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [143](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_143) |  | -750.95 | -672.8 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [145](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_145) |  | -733.95 | -733.8 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [147](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_147) |  | -755.95 | -765.8 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [149](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_149) |  | -730.45 | -803.8 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScale | FrontGFX/1 | [151](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5084_151) |  | -364 | -717.8 | L0 | `gotoAndPlay(random(20) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScaleStart | FrontGFX/1 | [65](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5083_65) |  | -1271.6 | -614.95 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScaleStart | FrontGFX/1 | [67](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5083_67) |  | -1324.45 | -609 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScaleStart | FrontGFX/1 | [69](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5083_69) |  | -1385.45 | -628 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScaleStart | FrontGFX/1 | [71](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5083_71) |  | -1474.4 | -612 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScaleStart | FrontGFX/1 | [73](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5083_73) |  | -1536.4 | -628 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScaleStart | FrontGFX/1 | [75](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5083_75) |  | -1564.4 | -612 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScaleStart | FrontGFX/1 | [77](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5083_77) |  | -1602.4 | -628 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 6-3 | DecoRandomScaleStart | FrontGFX/1 | [79](../../../src/as/DefineSprite_5085_6-3FrontGFX/frame_1/PlaceObject2_5083_79) |  | -1422.45 | -617 | L0 | `gotoAndPlay(random(50) + 1)`; scale random(20) + 90 % |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [2](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_2) |  | 363.95 | 624.45 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [6](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_6) |  | 353.45 | 528.55 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [10](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_10) |  | 408.95 | 599.45 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [14](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_14) |  | 308.75 | 612 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [18](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_18) |  | 533.25 | 579.65 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [22](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_22) |  | 218.55 | 558.55 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [26](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_26) |  | 293.5 | 573 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [30](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_30) |  | 344.65 | 596.9 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [34](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_34) |  | 436.75 | 499.4 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [38](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_38) |  | 281.85 | 501 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [42](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_42) |  | 178.25 | 589.75 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [46](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_46) |  | 455.75 | 574.25 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [50](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_50) |  | 622.25 | 547.8 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [54](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_54) |  | 604.15 | 461.95 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [58](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_58) |  | 387.15 | 416.1 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [62](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_62) |  | 394.65 | 652 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [66](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_66) |  | 283.05 | 643.2 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [70](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_70) |  | 98.25 | 588 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [74](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_74) |  | 129.5 | 496.85 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [78](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_78) |  | 164.2 | 411.65 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [82](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_82) |  | 406.25 | 540 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [86](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_86) |  | 550.55 | 409.5 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [90](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_90) |  | 349.65 | 671.75 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [94](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_94) |  | 374.65 | 666.75 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [98](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_98) |  | 389.65 | 691.75 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [102](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_102) |  | 322.55 | 653.6 | L0 | `gotoAndPlay(random(100) + 1)` |
| 9-03 | DecoLoopJitter | FrontGFX/1 | [106](../../../src/as/DefineSprite_6552_9-03FrontGFX/frame_1/PlaceObject2_6551_106) |  | 415.8 | 650.8 | L0 | `gotoAndPlay(random(100) + 1)` |

### 9.3 #275 glint and HeatShimmer (#573)

* **#275** is a small four-point sparkle shape. Its placements spin it:
  * 6-3: +1 °/f
  * 8-11: three copies stacked at (−0.2, −883.65), turning +1, −0.6 and +0.35 °/f (the
    last written `- -0.35`). They make a twinkling star.
  * #6908 uses two internally.
* **HeatShimmer (#573)** is the lava-wall art of the Bowser's Castle escape.
  * E0 (BC-1/2/3): moves `_X −= 1.5` per frame, pause-gated, with the invisible wall #6899
    ([world-9 BC](world-9.md#bc-1--bc-2--bc-3--bowsers-castle-escape)).
  * E1 (BC-1 d90): an empty pause-gated body, so that copy stays still.

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 6-3 | #275 | BackGFX/1 | [4](../../../src/as/DefineSprite_5080_6-3BackGFX/frame_1/PlaceObject2_275_4) |  | -1386.95 | -1055.2 | E0 | _rotation +1 °/f |
| 8-11 | #275 | FrontGFX/1 | [3](../../../src/as/DefineSprite_5575_8-11FrontGFX/frame_1/PlaceObject2_275_3) |  | -0.2 | -883.65 | E0 | _rotation +1 °/f |
| 8-11 | #275 | FrontGFX/1 | [5](../../../src/as/DefineSprite_5575_8-11FrontGFX/frame_1/PlaceObject2_275_5) |  | -0.2 | -883.65 | E1 | _rotation -0.6 °/f |
| 8-11 | #275 | FrontGFX/1 | [7](../../../src/as/DefineSprite_5575_8-11FrontGFX/frame_1/PlaceObject2_275_7) |  | -0.2 | -883.65 | E1 | _rotation +0.35 °/f (written `- -0.35`) |
| BC-1 | HeatShimmer | FrontGFX/1 | [90](../../../src/as/DefineSprite_6878_BC-1FrontGFX/frame_1/PlaceObject2_573_90) |  | -896.25 | 719.3 | E1 | empty pause-gated body |
| BC-1 | HeatShimmer | FrontGFX/1 | [924](../../../src/as/DefineSprite_6878_BC-1FrontGFX/frame_1/PlaceObject2_573_924) |  | 301.7 | 492.35 | E0 | `_X -= 1.5` per frame, pause-gated |
| BC-2 | HeatShimmer | FrontGFX/1 | [922](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_573_922) |  | 234.85 | 236.05 | E0 | `_X -= 1.5` per frame, pause-gated |
| BC-3 | HeatShimmer | FrontGFX/1 | [988](../../../src/as/DefineSprite_7004_BC-3FrontGFX/frame_1/PlaceObject2_573_988) |  | 234.85 | 236.05 | E0 | `_X -= 1.5` per frame, pause-gated |

### 9.4 #3436 hint arrow

The bobbing arrow that #3437/#4118 wrap ([world-9 proposed names](world-9.md#proposed-names)),
placed directly:

* **M2-3 (E0, 6 arrows):** once `M2-3WaterLevel > 1000` (switch L16, §5.1) each fades
  −10 α/f and removes itself.
* **8-E1-1 (E1):** once `Course.Platforms` leaves frame 1 (the `controls` sign, §6), it
  fades. At α ≤ 0 it moves to y 2000, swaps to depth 0 and removes itself.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 8-E1-1 | FrontGFX/1 | [90](../../../src/as/DefineSprite_6286_8-E1-1FrontGFX/frame_1/PlaceObject2_3436_90) |  | 146.35 | -10.65 | E1 | fade out and remove once `Course.Platforms._currentframe !== 1` (first moves to y 2000) |
| M2-3 | FrontGFX/1 | [9](../../../src/as/DefineSprite_7125_M2-3FrontGFX/frame_1/PlaceObject3_3436_9) |  | -1549.4 | 1068.4 | E0 | fade out and remove once `M2-3WaterLevel > 1000` |
| M2-3 | FrontGFX/1 | [11](../../../src/as/DefineSprite_7125_M2-3FrontGFX/frame_1/PlaceObject3_3436_11) |  | -1617.4 | 1099.8 | E0 | fade out and remove once `M2-3WaterLevel > 1000` |
| M2-3 | FrontGFX/1 | [13](../../../src/as/DefineSprite_7125_M2-3FrontGFX/frame_1/PlaceObject3_3436_13) |  | -1474.4 | 1099.8 | E0 | fade out and remove once `M2-3WaterLevel > 1000` |
| M2-3 | FrontGFX/1 | [15](../../../src/as/DefineSprite_7125_M2-3FrontGFX/frame_1/PlaceObject3_3436_15) |  | -1768.35 | 264.35 | E0 | fade out and remove once `M2-3WaterLevel > 1000` |
| M2-3 | FrontGFX/1 | [17](../../../src/as/DefineSprite_7125_M2-3FrontGFX/frame_1/PlaceObject3_3436_17) |  | -1767.35 | 596.45 | E0 | fade out and remove once `M2-3WaterLevel > 1000` |
| M2-3 | FrontGFX/1 | [19](../../../src/as/DefineSprite_7125_M2-3FrontGFX/frame_1/PlaceObject3_3436_19) |  | -1768.35 | 793.4 | E0 | fade out and remove once `M2-3WaterLevel > 1000` |

## 10. Unnamed sprites

### 10.1 #3672 camera zoom-out zone (1-2)

An invisible 2268 × 592 px box in 1-2BackGFX frame 2 (the load sets `_visible = false`).

* While Mario's body touches it and the quality is not LOW/MEDIUM, it lowers
  `_root.CameraZoom` by 1 per frame down to 75. This is pause-gated, and the starting zoom
  is saved in `savezoom`.
* When he leaves, it raises the zoom back by 1 per frame to `savezoom`. That branch is not
  pause-gated.
* This is the same job as the TriggerBox zoom zones
  ([triggers §3.1](triggers.md#31-z1z2z3-camera-zoom-out-zones-92-scripts)), done by a dedicated sprite.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 1-2 | BackGFX/2 | [837](../../../src/as/DefineSprite_3674_1-2BackGFX/frame_2/PlaceObject2_3672_837) |  | 1193.6 | -646.7 | E0 | zoom to 75 inside on HIGH quality, restore on exit; `_visible = false` |

### 10.2 #3708 / #3709 rolling iron balls and #3707 (1-4)

* **#3708 (495 frames) and #3709 (626 frames)** are motion tweens. Each frame 1 installs a
  pause-aware play loop.
  * The tween carries the ball art #3704 at the ends and the hazard #3707 along the path
    (#3708 frames 16–485).
  * 1-4 places one #3708, which starts at frame 200, and two #3709 at the same point,
    which start at frames 210 and 420. The balls on the shared path are therefore spaced.
* **#3707** is the rolling ball itself (`DefineSprite_3707/frame_2/DoAction.as`). Each
  unpaused frame it does two things:
  * It attaches a 30 %-scale `EnemyHurtBox` with `time 1` at its position, so it kills
    enemies it rolls over ([enemies §2.19](../../engine/enemies-objects.md#219-enemyhurtbox--definesprite_63_enemyhurtbox)).
  * If its `box` touches Mario and he is not Invincible or Invisible, it hurts him for 2
    with the squish. In the air he is knocked back ±3. On the ground (`blink <= 0`) he gets
    the `Squish` attack state.
  * The knockback side test is buggy (B8).

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 1-4 | #3708 | BackGFX/1 | [833](../../../src/as/DefineSprite_3711_1-4BackGFX/frame_1/PlaceObject2_3708_833) |  | 1397.5 | -1205.95 | L0 | `gotoAndPlay(200)` |
| 1-4 | #3709 | BackGFX/1 | [837](../../../src/as/DefineSprite_3711_1-4BackGFX/frame_1/PlaceObject2_3709_837) |  | 969.8 | -855 | L0 | `gotoAndPlay(210)` |
| 1-4 | #3709 | BackGFX/1 | [841](../../../src/as/DefineSprite_3711_1-4BackGFX/frame_1/PlaceObject2_3709_841) |  | 969.8 | -855 | L0 | `gotoAndPlay(420)` |

### 10.3 #3714 (1-4)

A FrontGFX overlay whose load sets `_alpha = max(0, Starnum·10 − 20)`: invisible on stars
1–2, 10 % on star 3, and up to 40 % on star 6. It is probably a ground patch that
appears as the course changes from mission to mission **(hypothesis)**.

| Course | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---:|---|---:|---:|---|---|
| 1-4 | FrontGFX/1 | [25](../../../src/as/DefineSprite_3914_1-4FrontGFX/frame_1/PlaceObject2_3714_25) |  | 2088.85 | -97.55 | L0 | `_alpha = max(0, Starnum*10 - 20)` |

### 10.4 Rocking platforms #5273, #5280, #5285 (8-1, 8-5, 9-08)

These sprites are used both as art (BackGFX/FrontGFX) and as the solid in `Platforms`.
The literal load sets `count = 0` and `rotspeed`. The enterFrame does three things:

* adds `rotspeed` to `_rotation`
* reverses `rotspeed` once `count > N` (so the swing is `rotspeed·(N+1)` degrees, e.g.
  0.1 × 81 = 8.1°)
* in the **art** copy (E1 for #5285, E0 for #5280), carries Mario:
  * It hitTests the point 3 px below his feet.
  * It moves him by the frame's `diffx` and by `this.diffY`. `diffY` is undefined
    (identifiers are case-sensitive in SWF 8), so only the x carry works (B10).
  * It adds and removes `diffx` to his `xspeed` when he lands and leaves.

The handlers are not pause-gated.

* **#5273** is art only: a leaning tower in 8-1FrontGFX.
* **#5280** is the block; [world-8](world-8.md) lists a rotate-only copy inside #5297.
* **#5285** is a pillar.

Art and solid must use the same `rotspeed`/`N`. They do, except in 9-08 (B5).

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 8-1 | #5273 | FrontGFX/1 | [4](../../../src/as/DefineSprite_5334_8-1FrontGFX/frame_1/PlaceObject2_5273_4) |  | 767.6 | 240.4 | E0 | -0.1°/f, reverses every 150 f |
| 8-1 | #5280 | BackGFX/1 | [711](../../../src/as/DefineSprite_5331_8-1BackGFX/frame_1/PlaceObject2_5280_711) |  | 1526 | 278.4 | E0 | 0.03°/f, reverses every 260 f, carries Mario |
| 8-1 | #5280 | Platforms/1 | [3](../../../src/as/DefineSprite_5336_8-1Platforms/frame_1/PlaceObject2_5280_3) |  | 1525.95 | 278.4 | E1 | 0.03°/f, reverses every 260 f |
| 8-1 | #5285 | BackGFX/1 | [554](../../../src/as/DefineSprite_5331_8-1BackGFX/frame_1/PlaceObject2_5285_554) |  | 2533.85 | 430.35 | E1 | 0.1°/f, reverses every 100 f, carries Mario |
| 8-1 | #5285 | BackGFX/1 | [715](../../../src/as/DefineSprite_5331_8-1BackGFX/frame_1/PlaceObject2_5285_715) |  | 1002.3 | 340 | E1 | 0.1°/f, reverses every 80 f, carries Mario |
| 8-1 | #5285 | BackGFX/1 | [717](../../../src/as/DefineSprite_5331_8-1BackGFX/frame_1/PlaceObject2_5285_717) |  | 416.75 | 255.7 | E1 | 0.02°/f, reverses every 180 f, carries Mario |
| 8-1 | #5285 | FrontGFX/1 | [2](../../../src/as/DefineSprite_5334_8-1FrontGFX/frame_1/PlaceObject2_5285_2) |  | 1836.65 | 310.15 | E0 | 0.1°/f, reverses every 160 f |
| 8-1 | #5285 | FrontGFX/1 | [7](../../../src/as/DefineSprite_5334_8-1FrontGFX/frame_1/PlaceObject2_5285_7) |  | -24.95 | 435.5 | E0 | 0.1°/f, reverses every 160 f |
| 8-1 | #5285 | Platforms/1 | [7](../../../src/as/DefineSprite_5336_8-1Platforms/frame_1/PlaceObject2_5285_7) |  | 1002.3 | 340 | E0 | 0.1°/f, reverses every 80 f |
| 8-1 | #5285 | Platforms/1 | [9](../../../src/as/DefineSprite_5336_8-1Platforms/frame_1/PlaceObject2_5285_9) |  | 416.75 | 255.7 | E0 | 0.02°/f, reverses every 180 f |
| 8-1 | #5285 | Platforms/1 | [11](../../../src/as/DefineSprite_5336_8-1Platforms/frame_1/PlaceObject2_5285_11) |  | 2533.85 | 430.35 | E0 | 0.1°/f, reverses every 100 f |
| 8-5 | #5285 | FrontGFX/1 | [21](../../../src/as/DefineSprite_5431_8-5FrontGFX/frame_1/PlaceObject2_5285_21) |  | -644.45 | 140.9 | E1 | 0.1°/f, reverses every 80 f, carries Mario |
| 8-5 | #5285 | Platforms/1 | [3](../../../src/as/DefineSprite_5434_8-5Platforms/frame_1/PlaceObject2_5285_3) |  | -644.45 | 140.95 | E0 | 0.1°/f, reverses every 80 f |
| 9-08 | #5280 | BackGFX/1 | [328](../../../src/as/DefineSprite_6777_9-08BackGFX/frame_1/PlaceObject2_5280_328) |  | -27.75 | 115.35 | E0 | 0.03°/f, reverses every 260 f, carries Mario |
| 9-08 | #5280 | Platforms/1 | [2](../../../src/as/DefineSprite_6785_9-08Platforms/frame_1/PlaceObject2_5280_2) |  | -27.5 | 115 | E1 | 0.03°/f, reverses every 260 f |
| 9-08 | #5285 | BackGFX/1 | [376](../../../src/as/DefineSprite_6777_9-08BackGFX/frame_1/PlaceObject2_5285_376) |  | 531.45 | 41.9 | E1 | 0.02°/f, reverses every 180 f, carries Mario |
| 9-08 | #5285 | Platforms/1 | [6](../../../src/as/DefineSprite_6785_9-08Platforms/frame_1/PlaceObject2_5285_6) |  | 531.45 | 41.9 | E0 | 0.1°/f, reverses every 80 f |

### 10.5 #5550 / #5561 sink followers (8-10-b)

Sprite #5550 is BackGFX art and #5561 the Platforms solid that copy the `_y` of the sinking lava
platforms ([world-8 §A.1](world-8.md#a1-4622-sinkinglavaplatform-curated-name-51-placements-in-world-8)). Each frame:

* E0 copies `sink1._y`.
* E1 copies the average of `sink2._y` and `sink3._y`.
* The art is 3 px higher than the solid.

So the pillar rises and sinks with the platforms it joins.

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| 8-10-b | #5550 | BackGFX/1 | [343](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_5550_343) |  | 133.8 | -1235.95 | E0 | `_y = sink1._y − 3` |
| 8-10-b | #5550 | BackGFX/1 | [347](../../../src/as/DefineSprite_5553_8-10-bBackGFX/frame_1/PlaceObject2_5550_347) |  | -362.95 | -1235.95 | E1 | `_y = (sink2._y + sink3._y)/2 − 3` |
| 8-10-b | #5561 | Platforms/1 | [2](../../../src/as/DefineSprite_5562_8-10-bPlatforms/frame_1/PlaceObject2_5561_2) |  | 133.8 | -1235.95 | E0 | `_y = sink1._y` |
| 8-10-b | #5561 | Platforms/1 | [4](../../../src/as/DefineSprite_5562_8-10-bPlatforms/frame_1/PlaceObject2_5561_4) |  | -362.95 | -1235.55 | E1 | `_y = (sink2._y + sink3._y)/2` |

### 10.6 Bowser's Castle escape debris (BC-1, BC-2, BC-3)

The escape levels ([world-9 BC-1/2/3](world-9.md#bc-1--bc-2--bc-3--bowsers-castle-escape)) use one template many times.
The FrontGFX/BackGFX copy is the art. The Platforms copy at the same point is the solid and
also carries Mario: it hitTests the point 3 px below his feet, moves him along the rotation
(`xdiff`/`ydiff`, as for FlippingPL) and the fall, and adds the difference to his speed when
he lands and leaves. Both copies are pause-gated. Their literal loads set `count = 0`,
`landedon = false`, `speed` (°/f) and `fallspeed` (px/f).

* **Always moving.** #6022 (spins −2.5 °/f, sinks 0.1 px/f), #6886 (−0.4 °/f), #6888
  (3 °/f) and #6921 (−0.1 °/f, sinks 0.6 px/f).
* **#6882 sinking slab.** Sinks 0.5 px/f, and `_X += cos(count)·0.5` with an integer
  `count` gives a ±0.5 px jitter, not a slow sway (B11). The carry code uses `this.diffY`
  (B10).
* **Fall when landed on.** #6890 (BC-1 `fall0`), #6910 (BC-2 `fall2`), #6925/#6908
  (BC-2 `fall1`), and #6999, #7001 and #7003 (BC-3 `fall0/1/2`).
  * The solid sets its own `Start`/`started` flag when Mario stands on it, and sets the
    art's flag (`BackGFX.fall0.Start`, `FrontGFX.fallN.started`).
  * From then on both rotate by `speed` and fall by `fallspeed`. #6890 also accelerates
    +0.005 px/f² and drifts −0.4 px/f; #6910 drifts 1.2 px/f.
  * The art starts one frame after the solid, because the solid sets the flag after its
    own move test.
* **Rubble stream (BC-2): #6913, #6915, #6917, #6919.** Four sprites, 18 art/solid pairs,
  falling (`fallspeed > 0`) or rising (`< 0`) through a shaft.
  * Falling pieces wrap with `if(_Y > 700) _Y -= 1400`.
  * Rising pieces should use `if(_Y < -600) _Y += 1400`.
  * Several rising pieces have only the falling wrap, and two art/solid pairs disagree (B4).

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| BC-1 | #6022 | BackGFX/1 | [9](../../../src/as/DefineSprite_6892_BC-1BackGFX/frame_1/PlaceObject2_6022_9) |  | -391.9 | 287.9 | E0 | art only, -2.5°/f, fall 0.1 px/f |
| BC-1 | #6022 | Platforms/1 | [6](../../../src/as/DefineSprite_6895_BC-1Platforms/frame_1/PlaceObject2_6022_6) |  | -391.9 | 287.9 | E1 | carries Mario, -2.5°/f, fall 0.1 px/f |
| BC-1 | #6882 | BackGFX/1 | [3](../../../src/as/DefineSprite_6892_BC-1BackGFX/frame_1/PlaceObject2_6882_3) |  | -65.4 | 184.4 | E0 | art only, fall 0.5 px/f, x jitter ±0.5 |
| BC-1 | #6882 | Platforms/1 | [2](../../../src/as/DefineSprite_6895_BC-1Platforms/frame_1/PlaceObject2_6882_2) |  | -65.4 | 184.4 | E1 | carries Mario, fall 0.5 px/f, x jitter ±0.5 |
| BC-1 | #6886 | BackGFX/1 | [7](../../../src/as/DefineSprite_6892_BC-1BackGFX/frame_1/PlaceObject2_6886_7) |  | -1306.9 | 546.8 | E0 | art only, -0.4°/f, fall 0 px/f |
| BC-1 | #6886 | Platforms/1 | [4](../../../src/as/DefineSprite_6895_BC-1Platforms/frame_1/PlaceObject2_6886_4) |  | -1306.9 | 546.8 | E1 | carries Mario, -0.4°/f, fall 0 px/f |
| BC-1 | #6888 | BackGFX/1 | [11](../../../src/as/DefineSprite_6892_BC-1BackGFX/frame_1/PlaceObject2_6888_11) |  | -829.7 | 224.95 | E0 | art only, 3°/f, fall 0 px/f |
| BC-1 | #6888 | Platforms/1 | [8](../../../src/as/DefineSprite_6895_BC-1Platforms/frame_1/PlaceObject2_6888_8) |  | -829.7 | 224.95 | E1 | carries Mario, 3°/f, fall 0 px/f |
| BC-1 | #6890 | BackGFX/1 | [201](../../../src/as/DefineSprite_6892_BC-1BackGFX/frame_1/PlaceObject2_6890_201) | fall0 | -1651.35 | 585.4 | E0 | art only, 0.5°/f, fall 0.2 px/f, waits for landing, starts `BackGFX.fall0.Start` |
| BC-1 | #6890 | Platforms/1 | [12](../../../src/as/DefineSprite_6895_BC-1Platforms/frame_1/PlaceObject2_6890_12) |  | -1651.35 | 585.4 | E1 | carries Mario, 0.5°/f, fall 0.2 px/f, waits for landing, starts `BackGFX.fall0.Start` |
| BC-2 | #6910 | FrontGFX/1 | [19](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6910_19) | fall2 | -2295.4 | 539.85 | E0 | art only, 0.3°/f, fall 1 px/f, x 1.2 px/f, waits for landing |
| BC-2 | #6910 | Platforms/1 | [4](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6910_4) |  | -2295.4 | 539.85 | E1 | carries Mario, 0.3°/f, fall 1 px/f, x 1.2 px/f, waits for landing, starts `FrontGFX.fall2.started` |
| BC-2 | #6921 | FrontGFX/1 | [877](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6921_877) |  | -32.85 | 107.95 | E0 | art only, -0.1°/f, fall 0.6 px/f |
| BC-2 | #6921 | Platforms/1 | [24](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6921_24) |  | -32.85 | 107.95 | E1 | carries Mario, -0.1°/f, fall 0.6 px/f |
| BC-2 | #6925 | Platforms/1 | [2](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6925_2) |  | -1109.25 | 241.75 | E0 | carries Mario, -0.1°/f, fall 1 px/f, waits for landing, starts `FrontGFX.fall1.started` |
| BC-2 | FallingDebrisArt | FrontGFX/1 | [2](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6908_2) | fall1 | -1144.1 | 239.75 | E0 | art only, -0.1°/f, fall 1 px/f, waits for landing |
| BC-3 | #6999 | FrontGFX/1 | [908](../../../src/as/DefineSprite_7004_BC-3FrontGFX/frame_1/PlaceObject2_6999_908) | fall0 | -1111.05 | 134.5 | E0 | art only, -0.1°/f, fall 1 px/f, waits for landing |
| BC-3 | #6999 | Platforms/1 | [6](../../../src/as/DefineSprite_7010_BC-3Platforms/frame_1/PlaceObject2_6999_6) | fall0 | -1111.05 | 134.5 | E1 | carries Mario, -0.1°/f, fall 1 px/f, waits for landing, starts `FrontGFX.fall0.started` |
| BC-3 | #7001 | FrontGFX/1 | [910](../../../src/as/DefineSprite_7004_BC-3FrontGFX/frame_1/PlaceObject2_7001_910) | fall1 | -1431 | 105.5 | E0 | art only, -0.05°/f, fall 1 px/f, waits for landing |
| BC-3 | #7001 | Platforms/1 | [8](../../../src/as/DefineSprite_7010_BC-3Platforms/frame_1/PlaceObject2_7001_8) | fall1 | -1431 | 105.5 | E1 | carries Mario, -0.05°/f, fall 1 px/f, waits for landing, starts `FrontGFX.fall1.started` |
| BC-3 | #7003 | FrontGFX/1 | [912](../../../src/as/DefineSprite_7004_BC-3FrontGFX/frame_1/PlaceObject2_7003_912) | fall2 | -2731 | 89.05 | E0 | art only, -0.05°/f, fall 1 px/f, waits for landing |
| BC-3 | #7003 | Platforms/1 | [10](../../../src/as/DefineSprite_7010_BC-3Platforms/frame_1/PlaceObject2_7003_10) | fall2 | -2731 | 89.05 | E1 | carries Mario, -0.05°/f, fall 1 px/f, waits for landing, starts `FrontGFX.fall2.started` |

| Course | Sprite | Layer/f | Depth | Inst. | X | Y | Cluster | Key values |
|---|---|---|---:|---|---:|---:|---|---|
| BC-2 | #6913 | FrontGFX/1 | [859](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6913_859) |  | -297.1 | 72 | E0 | art only, -2.5°/f, fall 0.6 px/f, wrap ↓ at y>700 |
| BC-2 | #6913 | FrontGFX/1 | [869](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6913_869) |  | -541.05 | 394.2 | E2 | art only, 1°/f, fall -1 px/f, wrap ↑ at y<−600 |
| BC-2 | #6913 | FrontGFX/1 | [875](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6913_875) |  | -414.1 | 299.05 | E0 | art only, -1°/f, fall 1 px/f, wrap ↓ at y>700 |
| BC-2 | #6913 | FrontGFX/1 | [879](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6913_879) |  | -425.85 | -137.3 | E0 | art only, 0.5°/f, fall 1 px/f, wrap ↓ at y>700 |
| BC-2 | #6913 | FrontGFX/1 | [904](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6913_904) |  | -554.05 | -26 | E0 | art only, 0.2°/f, fall -1 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6913 | FrontGFX/1 | [910](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6913_910) |  | -706.75 | 285.15 | E2 | art only, 0.5°/f, fall -0.7 px/f, wrap ↑ at y<−600 |
| BC-2 | #6913 | Platforms/1 | [6](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6913_6) |  | -297.1 | 72 | E1 | carries Mario, -2.5°/f, fall 0.6 px/f, wrap ↓ at y>700 |
| BC-2 | #6913 | Platforms/1 | [16](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6913_16) |  | -541.05 | 394.2 | E3 | carries Mario, 1°/f, fall -1 px/f, wrap ↑ at y<−600 |
| BC-2 | #6913 | Platforms/1 | [22](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6913_22) |  | -414.1 | 299.05 | E1 | carries Mario, -1°/f, fall 1 px/f, wrap ↓ at y>700 |
| BC-2 | #6913 | Platforms/1 | [26](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6913_26) |  | -425.85 | -137.3 | E1 | carries Mario, 0.5°/f, fall 1 px/f, wrap ↓ at y>700 |
| BC-2 | #6913 | Platforms/1 | [32](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6913_32) |  | -554.05 | -26.75 | E1 | carries Mario, 0.2°/f, fall -1 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6913 | Platforms/1 | [44](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6913_44) |  | -706.7 | 284.8 | E3 | carries Mario, 0.5°/f, fall -0.7 px/f, wrap ↑ at y<−600 |
| BC-2 | #6915 | FrontGFX/1 | [861](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6915_861) |  | -397.5 | 85.5 | E0 | art only, -1.5°/f, fall 1 px/f, wrap ↓ at y>700 |
| BC-2 | #6915 | FrontGFX/1 | [871](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6915_871) |  | -283.9 | -195 | E0 | art only, -1.9°/f, fall 0.6 px/f, wrap ↓ at y>700 |
| BC-2 | #6915 | FrontGFX/1 | [906](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6915_906) |  | -567.65 | -362 | E0 | art only, 1°/f, fall -1 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6915 | FrontGFX/1 | [916](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6915_916) |  | -693.75 | -312.55 | E0 | art only, 1°/f, fall -0.7 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6915 | Platforms/1 | [8](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6915_8) |  | -397.5 | 85.5 | E1 | carries Mario, -1.5°/f, fall 1 px/f, wrap ↓ at y>700 |
| BC-2 | #6915 | Platforms/1 | [18](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6915_18) |  | -283.9 | -195 | E1 | carries Mario, -1.9°/f, fall 0.6 px/f, wrap ↓ at y>700 |
| BC-2 | #6915 | Platforms/1 | [34](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6915_34) |  | -569.95 | -362 | E1 | carries Mario, 1°/f, fall -1 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6915 | Platforms/1 | [42](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6915_42) |  | -694.75 | -312.9 | E1 | carries Mario, 1°/f, fall -0.7 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6917 | FrontGFX/1 | [863](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6917_863) |  | -538.8 | 159.5 | E0 | art only, 2.1°/f, fall -1 px/f, wrap ↑ at y<−600 |
| BC-2 | #6917 | FrontGFX/1 | [865](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6917_865) |  | -294.85 | 286.3 | E1 | art only, 2.1°/f, fall 0.6 px/f, wrap ↓ at y>700 |
| BC-2 | #6917 | FrontGFX/1 | [873](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6917_873) |  | -411.85 | 570.8 | E1 | art only, 1.4°/f, fall 1 px/f, wrap ↓ at y>700 |
| BC-2 | #6917 | FrontGFX/1 | [914](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6917_914) |  | -704.5 | 563.3 | E0 | art only, 0.7°/f, fall -0.7 px/f, wrap ↑ at y<−600 |
| BC-2 | #6917 | Platforms/1 | [10](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6917_10) |  | -538.8 | 159.5 | E2 | carries Mario, 2.1°/f, fall -1 px/f, wrap ↑ at y<−600 |
| BC-2 | #6917 | Platforms/1 | [12](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6917_12) |  | -294.85 | 286.3 | E3 | carries Mario, 2.1°/f, fall 0.6 px/f, wrap ↓ at y>700 |
| BC-2 | #6917 | Platforms/1 | [20](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6917_20) |  | -411.85 | 570.8 | E3 | carries Mario, 1.4°/f, fall 1 px/f, wrap ↓ at y>700 |
| BC-2 | #6917 | Platforms/1 | [46](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6917_46) |  | -704.95 | 562.75 | E2 | carries Mario, 0.7°/f, fall -0.7 px/f, wrap ↑ at y<−600 |
| BC-2 | #6919 | FrontGFX/1 | [867](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6919_867) |  | -560.55 | -204.9 | E2 | art only, -1.2°/f, fall -1 px/f, wrap ↑ at y<−600 |
| BC-2 | #6919 | FrontGFX/1 | [908](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6919_908) |  | -547.55 | 605.3 | E0 | art only, -3.5°/f, fall -1 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6919 | FrontGFX/1 | [912](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6919_912) |  | -680.75 | -17.5 | E0 | art only, 2°/f, fall -0.7 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6919 | FrontGFX/1 | [918](../../../src/as/DefineSprite_6922_BC-2FrontGFX/frame_1/PlaceObject2_6919_918) |  | -745.8 | -469.9 | E0 | art only, -1.7°/f, fall -0.7 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6919 | Platforms/1 | [14](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6919_14) |  | -560.55 | -204.9 | E1 | carries Mario, -1.2°/f, fall -1 px/f, wrap ↑ at y<−600 |
| BC-2 | #6919 | Platforms/1 | [36](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6919_36) |  | -547.55 | 604 | E3 | carries Mario, -3.5°/f, fall -1 px/f, wrap ↓ at y>700, **no wrap for its direction** |
| BC-2 | #6919 | Platforms/1 | [38](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6919_38) |  | -680.75 | -16.6 | E1 | carries Mario, 2°/f, fall -0.7 px/f, wrap ↑ at y<−600 |
| BC-2 | #6919 | Platforms/1 | [40](../../../src/as/DefineSprite_6927_BC-2Platforms/frame_1/PlaceObject2_6919_40) |  | -746.45 | -470.5 | E1 | carries Mario, -1.7°/f, fall -0.7 px/f, wrap ↑ at y<−600 |

## 11. Bugs and oddities

Each item was checked against the scripts and, where it matters, against the sprite's own
code.

* **B1. M2-3 and M3-2 shines share coin slot 0.**
  * The L2 shines take their slot from `_parent.coincountnum` (BackGFX), but every coin,
    box and coin-slot object uses `_root.Course.coincountnum`
    ([level-objects §1.5](../../engine/level-objects.md#15-coin-slots-and-persistence)). The shine is
    the only user of the BackGFX counter, so it gets `coinnum = 0`.
  * Slot 0 already belongs to the first slot object of the area (M2-3 and M3-2 have many
    gold coins and boxes).
  * Revealing the shine writes `coindata[0] = 1`, so after a reload that coin or box
    starts as collected.
  * Collecting the slot-0 object makes the shine start visible on the next load.
  * Paths: `DefineSprite_7117_M2-3BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_225/`,
    and the M3-2 shine in `DefineSprite_7213_M3-2BackGFX`.
* **B2. Missing sound "BowserLaugh".** The lock messages of LockableDoor C-8 d33 (→C-7-3)
  and C-10 d86 (→C-12-1) call `attachSound("BowserLaugh")`. No sound is exported under
  that linkage name (`data/sounds.csv` has only "Bowser - Laugh Muffled", which the other
  castle doors use), so these two doors are silent.
* **B3. Seven door messages close only on C/Space.** Their handlers test `_root.KeySPACE()`
  instead of `_root.KeyZ()`, unlike every other door:
  * C-1 LockableDoor d175 and d187
  * C-1 MainDoorClip d45, d54, d63 and d72
  * 4-4 MainDoorClip d218

  Pressing Z does nothing until the player tries C/Space (the FLUDD key).
* **B4. BC-2 rubble wraps.**
  * Rising pieces with only the `_Y > 700` wrap rise forever and leave the shaft:
    * #6913 d904 / Platforms d32
    * #6915 d906/d34 and d916/d42
    * #6919 d908/d36
  * #6919 FrontGFX d912 and d918 have no up-wrap, but their solids Platforms d38 and d40
    do. When a solid wraps it jumps 1400 px down, while its art keeps rising. This creates
    an invisible platform below and a visible non-solid rock above.
  * d40 wraps after about 186 f (from y −470.5 at 0.7 px/f, about 6 s into the level) and
    d38 after about 834 f.
* **B5. 9-08 rocking pillar desync.** #5285 BackGFX d376 (the art, which also carries
  Mario) turns 0.02 °/f and reverses after 180 f. Its solid, Platforms d6, turns 0.1 °/f
  and reverses after 80 f. The art values match the 8-1 d717/d9 pair, so they were
  probably copied. The visible pillar and its collision drift apart by several degrees,
  and Mario is carried by the slower art motion. All 8-1 and 8-5 pairs match.
* **B6. Thwomp `risespeed` ignored (8-E2-1).** All 15 set `risespeed` 6–8, but the
  sprite's frame 1 sets `risespeed = 3` without an undefined test
  (`DefineSprite_5383_ThwompClip/frame_1/DoAction.as:41-42`). The other three values are
  guarded and apply. This assumes load runs first. If frame 1 ran first, the instance
  values would win (open question 1).
* **B7. `keytype` oddities (cosmetic).**
  * The two halves of the C-7 Green-Star door (MainDoorClip d46/d55) use `keytype` 5 and
    4.
  * LockableDoor C-1 d239, C-8 d33 and C-10 d86/d108 assign `keytype = 1` and later a
    second value (6/10/12/11) in the same handler.
* **B8. #3707 knockback side.** `if(C._x > _X + _parent._x + _parent._x)` adds the ball
  tween's x twice (`DefineSprite_3707/frame_2/DoAction.as:9`). With the 1-4 placements at
  x 1397.5 and 969.8, the test point is about 1000–1400 px right of the ball, so the
  airborne squish always knocks Mario left (−3).
* **B9. 8-6 platform fade-in has no effect.** See §7.3. The instance raises `_alpha` by 1
  per frame, but the sprite resets it to 100 every unpaused frame. The fade works only in
  8-E3-1, where a message pauses the game.
* **B10. `this.diffY` (undefined) in carry code.** #5280 and #5285 art copies and the
  #6882 solid move Mario by `this.diffY`, but the variable is `diffy`. Vertical carry is
  therefore lost. This is the same bug documented for SwingingShip and Pendulum.
* **B11. #6882 jitter.** `Math.cos(count)` with `count` in whole radians gives an erratic
  ±0.5 px shake each frame. A smooth sway would need e.g. `cos(count/20)`
  **(hypothesis about intent)**.
* **B12. Minor.**
  * The 8-E2-1 shine writes `coindata[undefined]` (§3.1 E9).
  * WaterSurface 8-E1-2 contains a stray `de;`.
  * `shineappeared` is written in four courses but read only in 1-2.
  * `_parent.star` is set in 2-3, 2-4 and 2-5 but never read.
  * RotatingBlockPlat `scale = _width` is 1 % too large (§7.1).
  * C-1 d72 (→C-3-2) needs 2 stars while the other C-3-2 door, d128, needs 5. This is
    already listed in [level-objects §4.5](../../engine/level-objects.md#45-locked-doors-in-the-game).

Checked and **not** bugs:

* The C-12 door entering C-13 after a refusal message is intended (§4).
* Every sign camera target exists.
* `M2-1WaterLevel` is initialised on mini-course entry.
* `C8Switch` is reset by C-8BackGFX frame 1.

## 12. Open questions

1. **Load vs frame-1 order.** *Resolved: `load` runs first and the parent's frame-1 script runs before both* (see [level-objects §10 Q1](../../engine/level-objects.md#10-open-questions)). B6 is therefore a real bug (`ThwompClip/frame_1/DoAction.as:41-42` reset the values), and Q2 below is answered. Original text: several results depend on whether a placement's
   `onClipEvent(load)` runs before the sprite's frame-1 `DoAction`:
   * the Thwomp `risespeed` override (B6)
   * whether the BooKeyPickup's `gotoAndStop(2/3/4)` skips the sprite's frame-1
     `onEnterFrame` setup
   * whether the random-start decorations skip their setup frame (§9.2)

   [level-objects §10](../../engine/level-objects.md#10-open-questions) Q1 asks the same
   question. A test in a Flash Player 8 runtime would settle it.
2. **`_parent.clockspeed`.** *Resolved: the parent's frame-1 script runs before the children's `load` (measured).* The clock objects (§7.2) need the parent's frame-1 action to
   have run before their own load. If load ran first, every speed would be NaN. That the
   clocks visibly work suggests the parent timeline's frame-1 script runs before the
   children's load events. This needs confirming together with Q1.
3. **5-4 sling star.** Is `_y += 500` on the back half meant to disable the sling star, for
   example until a later mission?
4. **#3714 art.** What exactly does the 1-4 overlay show? A render is needed to confirm the
   sand/dirt reading.
5. **Water hitTest.** Does moving a `WaterSurface` clip move the swim area (§5.2), or does
   the course's `Water` layer contain a separate fill?
6. **Big Bully 9-08 hit box.** Does the sprite re-read `scale` for its push/hit box, so that
   the growing bully also gets a larger hit area (§8.2)?

## 13. Proposed names

`char_id | name | evidence`

Already curated and kept: 6908 FallingDebrisArt, 573 HeatShimmer, 4959/5002
DecoLoopRandomStart and the other `Deco*` names. 2301 is proposed for renaming.

* `2301 | CapBox | DefineSprite_2301/frame_3/DoAction.as tests Mario and calls starfunction(); 43 direct placements define starfunction setting WingCap/Metal/Invisible/Invincible + PowerTimer; curated name DecoLoop is wrong (enemies-objects §2.18)`
* `275 | GlintSparkle | four-point sparkle shape; 6-3/8-11 placements spin it +1/−0.6/+0.35 °/f (PlaceObject2_275_* enterFrame); two copies inside #6908`
* `3436 | HintArrow | bobbing arrow child of #3437/#4118; placed alone in M2-3FrontGFX (6) and 8-E1-1FrontGFX (1) with fade-out-and-remove clip events`
* `3672 | CameraZoomOutZone | 1-2BackGFX f2 PlaceObject2_3672_837: _visible=false; enterFrame hitTest body lowers CameraZoom to 75 on HIGH quality and restores it on exit`
* `3707 | RollingBallHazard | DefineSprite_3707/frame_2/DoAction.as:6 attaches EnemyHurtBox each frame; :7-23 MarioHit(2,…,"Mario-Squish")`
* `3708 | RollingBallPathA | 495-frame tween carrying #3707 on frames 16-485; frame_1 pause-aware play(); 1-4 placement starts at frame 200`
* `3709 | RollingBallPathB | 626-frame tween variant; two 1-4 placements at the same point start at frames 210 and 420`
* `3714 | StarFadeOverlay | 1-4FrontGFX PlaceObject2_3714_25 load: _alpha = max(0, Starnum*10-20) (low confidence)`
* `5273 | RockingTowerArt | 8-1FrontGFX PlaceObject2_5273_4 enterFrame: rotspeed -0.1, reverses every 151 f; no solid twin`
* `5280 | RockingBlock | 8-1/9-08 art+Platforms twins; enterFrame rotates 0.03 °/f, reverses every 261 f; art copy carries Mario`
* `5285 | RockingPillar | 8-1/8-5/9-08 art+Platforms twins; enterFrame rotates 0.02-0.1 °/f with reversal; art copy carries Mario`
* `5550 | SinkPillarArt | 8-10-bBackGFX enterFrame: _y = sink1._y - 3 or mean(sink2, sink3) - 3`
* `5561 | SinkPillarSolid | 8-10-bPlatforms enterFrame: _y = sink1._y or mean(sink2, sink3)`
* `6022 | BC1SpinningDebris | BC-1 BackGFX/Platforms twins: speed -2.5 °/f, fallspeed 0.1; Platforms copy carries Mario`
* `6882 | BC1SinkingSlab | BC-1 twins: _Y += 0.5, _X += cos(count)*0.5; Platforms copy carries Mario`
* `6886 | BC1RotatingRubble | BC-1 twins: speed -0.4 °/f, no fall`
* `6888 | BC1SpinningChunk | BC-1 twins: speed 3 °/f, no fall`
* `6890 | BC1FallingSlab | BC-1 fall0: Platforms copy starts on landing (sets BackGFX.fall0.Start), accelerates +0.005, drifts -0.4 px/f`
* `6910 | BC2FallingWall | BC-2 fall2: starts on landing (FrontGFX.fall2.started), falls 1 px/f, drifts 1.2 px/f`
* `6913 | BC2RubbleStreamA | BC-2FrontGFX/Platforms twins (6 pairs): rotate + fall/rise with 700/-600 wrap`
* `6915 | BC2RubbleStreamB | BC-2 rubble stream, 4 pairs; two rising pairs lack the up-wrap`
* `6917 | BC2RubbleStreamC | BC-2 rubble stream, 4 pairs`
* `6919 | BC2RubbleStreamD | BC-2 rubble stream, 4 pairs; art/solid wrap mismatch at FrontGFX d912/d918`
* `6921 | BC2SinkingSlab | BC-2 twins: speed -0.1 °/f, fallspeed 0.6`
* `6925 | BC2FallingDebrisSolid | BC-2Platforms solid for #6908 fall1; enterFrame sets FrontGFX.fall1.started on landing`
* `6999 | BC3FallingDebrisA | BC-3 fall0 twins: start on landing, -0.1 °/f, 1 px/f`
* `7001 | BC3FallingDebrisB | BC-3 fall1 twins: start on landing, -0.05 °/f, 1 px/f`
* `7003 | BC3FallingDebrisC | BC-3 fall2 twins: start on landing, -0.05 °/f, 1 px/f`
