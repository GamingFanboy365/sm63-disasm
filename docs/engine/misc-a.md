# Miscellaneous sprites A: backgrounds, decorations, object children and stubs

Scope: 413 script files in 133 sprites that no other note had marked as documented. Most are
small. They are background clips (`*FarBG`, `*CloseBG`, `CastleColored*`), decorations and
particles, child clips of objects documented elsewhere (the player's per-state sprites, Toad parts,
`BreakableBox` debris, the cannon lid), UI leftovers, and one-line `stop()` /
`gotoAndPlay` stubs. Where a sprite belongs to an object that another note already covers, this
note links to that section and adds only what is new.

Method:

* **Display lists.** Per-frame display lists (who places what, at which depth, with which
  instance name) were rebuilt from the SWF with the repository's PlaceObject parser
  (`tools/levelobjects.py`, `parse_place`). Facts marked "display list" come from that.
* **Art.** Sprite frames were rendered to PNG with FFDec 26.6 (`-format sprite:png`) to see the
  art. Descriptions of what a sprite *looks like* come from those renders.
* **Duplicates.** Identical scripts were grouped by hash and confirmed with `diff`.
  `DefineSprite_1707` and `DefineSprite_2072` have 39 scripts each. All 39 pairs are
  byte-identical, but 1707 is 3 frames longer from frame 160 on (§3.2).

Citations give full paths. Script references in the stub tables (§5) are written as `DefineSprite_N/frame_F`, relative to `src/as/`. "pause-aware loop" means the 11-line handler
`onEnterFrame = function(){ if(_root.PauseGame == false) play(); else stop(); }`, for example
`src/as/DefineSprite_1465/frame_1/DoAction.as:1-11`. "pause+playpause-aware loop" is the same handler
that also stops while `_root.playpause` is set (`src/as/DefineSprite_3288/frame_1/DoAction.as:1-11`).

Related notes: [player.md](player.md), [luigi.md](luigi.md),
[level-objects.md](level-objects.md), [hud-ui.md](hud-ui.md),
[boot-save-menus.md](boot-save-menus.md), [bosses-cutscenes.md](bosses-cutscenes.md),
[input-flow-audio.md](input-flow-audio.md), and the level notes
[worlds-1-7-castle-mini.md](../levels/notes/worlds-1-7-castle-mini.md),
[instance-scripts.md](../levels/notes/instance-scripts.md),
[layer-scripts.md](../levels/notes/layer-scripts.md),
[npc-dialogue.md](../levels/notes/npc-dialogue.md) and [world-8.md](../levels/notes/world-8.md).

---

## 1. Backgrounds and parallax layers

`StartChar` attaches four background clips by linkage name: `_root[id+"FarBackground"]`
(fixed sky), `…Background` (1/10 parallax), `…MidBackground` (1/5) and `…CloseBackground` (1/2)
([input-flow-audio.md §3.1](input-flow-audio.md)). The per-course names are assigned in
`src/as/frame_3/DoAction_2.as`. `data/sprite_graph.csv` lists the clips below as "placed by #7286". 7286
is the linkage holder, whose frame 107 is labelled `linkage`; the clips are really attached by
name.

### 1.1 Quality-switched backgrounds

These clips poll the background-quality option `_root.BGquality` (set on the options page,
[boot-save-menus.md](boot-save-menus.md)) every frame and show a cheaper frame on lower
settings.

| Sprite | Linkage | Used as | Frames chosen | Art (renders) | Evidence |
|---|---|---|---|---|---|
| 3572 | `1-FarBG` | FarBackground of 1-1…1-4, 9-02, 9-05, 9-07, M2-1, M2-2 | HIGH → f1, MEDIUM → f2, else f3 | ocean, sky and clouds; f3 is a smaller copy. f4 (plain blue) is never selected | `src/as/DefineSprite_3572_1-FarBG/frame_1/DoAction.as:1-15` |
| 4136 | `3-BG` | Background of 3-1…3-8, 9-03, 9-03-D, 9-03-2, 9-10, 9-10-2 | same code | cave lattice; f3 is empty | `src/as/DefineSprite_4136_3-BG/frame_1/DoAction.as:1-15` |
| 4140 | `3-farBG` | FarBackground of 3-1…3-7, 9-03 family, 9-10 family | same code | cave scene; f3 is a flat dark fill | `src/as/DefineSprite_4140_3-farBG/frame_1/DoAction.as:1-15` |
| 2175 | `CastleColoredBG` | Background of most castle rooms (C-2-2, C-4, C-7, C-10, C-11, C-O, 8-E1-1, …) | LOW → f2 (empty), else f1 | green hills `GrassandHillsBG` (2174), star-tinted (§1.2) | `src/as/DefineSprite_2175_CastleColoredBG/frame_1/DoAction.as:1-11` |
| 2457 | `CastleColoredBGHigh` | Background of C-1 only | identical to 2175 | same hills | `src/as/DefineSprite_2457_CastleColoredBGHigh/frame_1/DoAction.as:1-11` |
| 2169 | `CastleColoredFarBG` | FarBackground of the castle rooms | LOW → f3, MEDIUM → f2, else f1 | cloud sky, star-tinted (§1.2) | `src/as/DefineSprite_2169_CastleColoredFarBG/frame_1/DoAction.as:26-37` |
| 3950 | child `bg` of `2-1MidBG` (3951) | MidBackground of 2-1 and 2-3 | HIGH → f2, MEDIUM → f3, else f4 (empty) | snowy hills; f2 adds a snowman (3948) | `src/as/DefineSprite_3950/frame_1/DoAction.as:1-15` |
| 4451 | — | BackGFX of 4-7, 8-1, 8-E2-1, M3-1; inside 7164 (M3-1/M3-2 CloseBG) | `_root._quality` HIGH or BEST → f1, else f2 | lattice girder; f2 has fewer struts | `src/as/DefineSprite_4451/frame_1/DoAction.as:1-11` |

Notes:

* 2175 and 2457 differ only in the linkage name. Their scripts are byte-identical, and so are the
  clip events on the hills (`src/as/DefineSprite_2175_CastleColoredBG/frame_1/PlaceObject2_2174_GrassandHillsBG_1/CLIPACTIONRECORD onClipEvent(load).as`, `src/as/DefineSprite_2175_CastleColoredBG/frame_1/PlaceObject2_2174_GrassandHillsBG_1/CLIPACTIONRECORD onClipEvent(enterFrame).as`; 2457 has the same pair).
* 4451 reads the Flash render quality `_root._quality`, not `BGquality`. So its detail follows
  the automatic quality system ([hud-ui.md §9](hud-ui.md)) rather than the background option.
* **3950 in 2-3.** Frame 2 runs `if(_root.playingcourse == "2-3") { snowman.gotoAndStop(2); this._xscale = -50; }`
  (`src/as/DefineSprite_3950/frame_2/DoAction.as:1-5`). This mirrors the hills and hides the snowman
  (3948 f2 is empty). `playingcourse` is set by `StartChar` before the layers are attached
  (`src/as/frame_3/DoAction.as:3`). The snowman also checks for itself: `if(_parent._xscale == -50) gotoAndStop(2)`
  (`src/as/DefineSprite_3948/frame_1/DoAction.as:1-5`). However, the frame-2 script only runs when the
  quality is HIGH (`gotoAndStop(2)`). On MEDIUM, `gotoAndStop(3)` from frame 1 skips frame 2's
  actions, but the snowman (placed on f2 and removed on f4) is still on the display list. So on
  MEDIUM, 2-3 shows the unmirrored 2-1 hills **with** the snowman (bug B5).

### 1.2 Star-count tint (castle sky, hills, distant castle)

The castle backgrounds and the distant castle use the castle-tint formula described in
[layer-scripts.md §9](../levels/notes/layer-scripts.md) and
[world-8.md](../levels/notes/world-8.md):

* `color` starts at `round(TotalStars·1.5)+25` and eases by `round(target−color)/7` per frame.
* The R/G/B multiplier is `0.5·color + 50 − |100−color|/3` %: 37.5 % at 0 stars, 100 % at 50.
* Above 100, `color` is temporarily pushed by `2.5·|100−color|`, which over-brightens the art.
* `CheatCastleRestore` forces 100.

| Sprite | Where | Evidence |
|---|---|---|
| 2169 `CastleColoredFarBG` | whole clip | `src/as/DefineSprite_2169_CastleColoredFarBG/frame_1/DoAction.as:1-25` |
| 2175 / 2457, hills instance 2174 | load event uses a different formula: red `100 − (c2/2 + max(c2−50,0)) − c2/5`, green = blue = `color` (c2 = `|100−color|`). That is 22.5 % red and 25 % green/blue at 0 stars. From the next frame on, the enterFrame event replaces it with the standard formula. The load-time tint is therefore only visible on the first frame (hypothesis), the same pattern as `CastleBackGFX` f1 in layer-scripts §9 | `src/as/DefineSprite_2175_CastleColoredBG/frame_1/PlaceObject2_2174_GrassandHillsBG_1/CLIPACTIONRECORD onClipEvent(load).as:2-7`, `src/as/DefineSprite_2175_CastleColoredBG/frame_1/PlaceObject2_2174_GrassandHillsBG_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-18` |
| 833 | Peach's Castle on the horizon of `8-E1-2-2CloseBG` (844), at (191.5, −228.5) | `src/as/DefineSprite_833/frame_1/DoAction.as:1-26` |

844 is the CloseBackground of 8-E1-2-2 and 8-E3-2 (`src/as/frame_3/DoAction_2.as`). The Intro cutscene
9773 also places it, on frames 546 and 697 (display list). So the distant castle, like the
grounds, looks grey until stars are collected.

### 1.3 Scripted backgrounds

* **`K-1FarBG` (3276), altitude sky.** It is 300 frames long and goes from a blue sky (f1) to a
  red sunset (f300). Every frame it shows frame `round(−(Char._y − BackGFX._y)/4)`, clamped to
  1..300. One frame of sky equals 4 px of height above the BackGFX origin, so the sky reddens as
  Mario climbs (`src/as/DefineSprite_3276_K-1FarBG/frame_1/DoAction.as:1-8`).
* **`C-13FarBG` (3236) and `C-13BG` (3247), the endless-staircase exit.**
  * Both stop on frame 1 (`src/as/DefineSprite_3236_C-13FarBG/frame_1/DoAction.as:1`,
    `src/as/DefineSprite_3247_C-13BG/frame_1/DoAction.as:1`).
  * The C-13 SlingStar track 3251 plays `BGCourse.BG` (3247)
    ([worlds-1-7-castle-mini.md, 3251](../levels/notes/worlds-1-7-castle-mini.md)). 3247 is a
    volcano-fortress silhouette. On f160 it erupts: it plays the far sky 3236
    (`src/as/DefineSprite_3247_C-13BG/frame_160/DoAction.as:1`), where pillars sink over 105 frames and then stop
    (`src/as/DefineSprite_3236_C-13FarBG/frame_105/DoAction.as:1`).
  * At the same time it starts `"VolcanoErupting"` (9 loops) at volume 0 and raises it by 1 per
    frame up to 75 (`src/as/DefineSprite_3247_C-13BG/frame_160/DoAction_2.as:1-13`).
  * f261 lowers the volume by 5 per frame. That takes 15 frames, exactly the gap to f276
    (`src/as/DefineSprite_3247_C-13BG/frame_261/DoAction.as:1-5`).
  * f266 attaches the `downtransition` wipe (`src/as/DefineSprite_3247_C-13BG/frame_266/DoAction.as:1`).
  * f276 stops the sound and loads 8-1. That script is already documented
    ([input-flow-audio.md §5](input-flow-audio.md)).
  * 3247 also places Mario's SlingStar pose 1498 (display list), so Mario is shown flying across
    the background.
* **`4-11BG` (4546), the library sky.** This is the FarBackground of 4-11. On HIGH/MEDIUM
  (frame 1) two flying-book clips `m1`/`m2` (sprite 4545: five book covers and a Boo) cross the
  screen.
  * `m1` moves +3 px/f and `m2` −3 px/f. Each wraps at ±320 to ∓330 and picks a random
    frame 1–6 (`src/as/DefineSprite_4546_4-11BG/frame_1/DoAction.as:1-27`).
  * Both instances also carry `onClipEvent(enterFrame){ _rotation += 2; }`
    (`src/as/DefineSprite_4546_4-11BG/frame_1/PlaceObject2_4545_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`, `src/as/DefineSprite_4546_4-11BG/frame_1/PlaceObject2_4545_7/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`).
  * The script adds 3° to `m1` on line 9 and subtracts 3° from `m1` again on line 16.
    Line 16 should clearly be `m2` (bug B2). The net effect is that both books spin +2°/f in the
    same direction.
  * On LOW it shows frame 2: a static picture.
* **`5-3MidBG` (4733).** A 1-frame MidBackground. A small wheel (4708, at 21 % scale) turns
  +0.7°/f while neither `PauseGame` nor `playpause` is set
  (`src/as/DefineSprite_4733_5-3MidBG/frame_1/PlaceObject2_4708_6/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5`).
* **`8-E1-2-2CloseBG` (844).** It holds the distant castle 833 and a `WaterSurface` (#827,
  [level-objects.md §7](level-objects.md)) with `WaterLength = 210`, `polygons = 13` and
  `graphics = true` (Mario makes no splashes)
  (`src/as/DefineSprite_844_8-E1-2-2CloseBG/frame_1/PlaceObject2_827_1/CLIPACTIONRECORD onClipEvent(load).as:2-4`).
  This is a decorative water strip in the half-speed parallax layer.

---

## 2. Decorations, ambient effects and particles

### 2.1 Loops, random phases and stubs

| Sprite | What it is (art from renders) | Script | Placed by |
|---|---|---|---|
| 3628 | cloud, 3 shapes | `gotoAndStop(random(3)+1)`, a random cloud shape (`src/as/DefineSprite_3628/frame_1/DoAction.as:1`; the same code as HUD bubble 141) | 3629 (9 copies), the `DecoLoop*`/`DecoRandomScale*` sprites 4959/5002/5083/5084, 9-04 FrontGFX (11 copies), 6604 |
| 3629 `DecoLoopPaused` | a 120-frame tween of 3628 clouds drifting | pause-aware loop (`src/as/DefineSprite_3629/frame_1/DoAction.as:1-11`) | 1-3 FrontGFX. This answers the "art is not known" in [worlds-1-7 F10](../levels/notes/worlds-1-7-castle-mini.md): it is a cloud drift |
| 3742 `KingBobombIdleAnim` | King Bob-omb sub-clip | pause-aware loop (`src/as/DefineSprite_3742/frame_1/DoAction.as:1-11`) | 3912 ([worlds-1-7 F10](../levels/notes/worlds-1-7-castle-mini.md)) |
| 3723 `KingBobombAntiMirror` | counter-mirror inside every King Bob-omb pose | `_xscale = −_parent._parent._parent._xscale` (`src/as/DefineSprite_3723/frame_1/DoAction.as:1`) | King Bob-omb anims ([worlds-1-7](../levels/notes/worlds-1-7-castle-mini.md)) |
| 4184 `DecoIntroLoop` | 271-frame track carrying the rolling ball 3707 (3-2) | pause+playpause-aware loop (`src/as/DefineSprite_4184/frame_1/DoAction.as:1-11`); f271 jumps to label `repeat` (22) and plays (`src/as/DefineSprite_4184/frame_271/DoAction.as:1-2`) | 3-2 BackGFX |
| 2417 | Gold/Bullet Bill mouth chomp, 16 frames | f16: `gotoAndStop("repeat"); play();` gives a 2–16 loop. Label `repeat` = f2 (`data/frame_labels.csv`) | `GoldBill` (2418) and LD copy 8763, as `clip` ([level-objects.md §5.3](level-objects.md)) |
| 2203 | pair of sparkles 2201 | `onClipEvent(load){ gotoAndPlay(random(8)+1); }` on both (`src/as/DefineSprite_2203/frame_1/PlaceObject2_2201_17/CLIPACTIONRECORD onClipEvent(load).as:2`, `src/as/DefineSprite_2203/frame_1/PlaceObject2_2201_19/CLIPACTIONRECORD onClipEvent(load).as:2`) | `CastleTwinkleGroup` 2223; title backdrop 9303 |
| 2226 `CastleTwinkleField` | f1: twinkle group 2223; f2: five sparkles | f1 `gotoAndStop(1)` (`src/as/DefineSprite_2226/frame_1/DoAction.as:1`); the five f2 sparkles have the same random-phase load event (`src/as/DefineSprite_2226/frame_2/PlaceObject2_2201_2/CLIPACTIONRECORD onClipEvent(load).as:2`, likewise `_4`, `_6`, `_8`, `_10`) | Castle BackGFX, depth 12, **unnamed and without clip events** (display list). Nothing can move it to f2, so the five sparkles never appear. This answers open question 2 of the worlds note: f2 is dead |
| 2222 `CastleStarGlow` | star glow, 3 quality frames | [worlds-1-7](../levels/notes/worlds-1-7-castle-mini.md) | see open question 1 of that note, answered here: `s` (sprite 275) is placed only on **f2** at depth 10, and stays on the display list on f3. So the f1 `s.swapDepths(0); s.removeMovieClip()` (`src/as/DefineSprite_2222/frame_1/DoAction.as:28-29`) runs while `s` does not exist yet and does nothing. On MEDIUM the glow `s` grows and spins as described. On HIGH `s` is still shown, at its authored size and not animated. `st` exists only on f3, so its scaling only takes effect on HIGH |
| 277 | Shine Sprite icon with two glints (275) | both glints `_rotation += 1` per frame (`src/as/DefineSprite_277/frame_1/PlaceObject2_275_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`, `src/as/DefineSprite_277/frame_1/PlaceObject2_275_3/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`) | `PictureClip` pages (f3, 7, 10, 12, 14) at 50 %; `HeldItemIcon` 1646 f9 |
| 573 `HeatShimmer` | vertical "breathing" | already in [hud-ui.md §7.3](hud-ui.md) (`src/as/DefineSprite_573/frame_1/DoAction.as:1-9`) | lava/desert FrontGFX layers, PictureClip `metal` page |
| 3651 | `SilverStar` art (star 234 plus a light ray `light`) | HIGH → f1 and `light._rotation += 3`; MEDIUM → f2; LOW → f3 (`src/as/DefineSprite_3651/frame_1/DoAction.as:1-17`). `light` also has its own `+2°/f` event (`src/as/DefineSprite_3651/frame_1/PlaceObject3_275_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`), so it turns 5°/f on HIGH. Frame 2 removes `light` (display list), so the MEDIUM branch's `light._rotation += 3` (line 10) acts on nothing | `SilverStar` 3669 ([level-objects.md §2.4](level-objects.md)) |
| 2886 | glow behind the Shine Orb in C-4 (named `s`), children `b`, `c` (275) | `b._rotation −= 3; c._rotation += 1.1` per frame (`src/as/DefineSprite_2886/frame_1/DoAction.as:1-5`) | C-4 BackGFX (`s`); Intro2 cutscenes 9773/10014 |
| 2901 | front glow of the Orb (named `s`) | `c += 0.8°`, `d −= 0.8°` per frame (`src/as/DefineSprite_2901/frame_1/DoAction.as:1-5`) | C-4 FrontGFX f2 (`s`), 10014 |
| 4200 | small rock piles (3-2 BackGFX art) | f1 `stop()`, and `nextFrame()` (f2 is empty) when `_root.Starnum >= 3` (`src/as/DefineSprite_4200/frame_1/DoAction.as:1-5`) | 3-2 BackGFX at (716, 2124); title child 9334. It is the art twin of `StarnumTerrainSwitch` 4208 ([worlds-1-7](../levels/notes/worlds-1-7-castle-mini.md)): for stars 3–5 the rocks and their collision are gone |
| 3948 | snowman | see §1.1 | 3950 |

The 2886/2901 glows are faded by the C-4 layer scripts and by Mario's `returnstar` animation
(§3.4, [npc-dialogue.md](../levels/notes/npc-dialogue.md)).

### 2.2 `AmbientSoundEmitter` (2281)

* **Setup.** An invisible marker (art 2280). Frame 1 sets `_visible = false` and the defaults
  `sound = "waterfall"`, `range = 0.15`, `maxvolume = 100`
  (`src/as/DefineSprite_2281/frame_1/DoAction.as:1-14`).
* **Loop.** Frame 3 does nothing during the credits (`CreditsQuiet`). Otherwise it installs a
  per-frame loop (`src/as/DefineSprite_2281/frame_3/DoAction.as:1-49`):
  * `d = dist(camera, emitter) · range`, clamped to `[100 − maxvolume, 100]`; the volume is
    `100 − d`, i.e. `max(0, 100 − dist·range)` capped at `maxvolume`, then multiplied by
    `MarioVolume/100`.
  * When the volume reaches 1 or more, it starts the sound once with an `onSoundComplete` that
    restarts it (a gapless loop of a one-shot sample).
  * Pan is `−(camX − x)/2`, clamped to ±100, so the sound pans toward the emitter's side.
  * Below 1 it stops the sound and clears the loop hook.
* **Defaults in practice.** With the default range the sound fades out about 667 px from the
  camera.
* **Leftover.** `createEmptyMovieClip("soundclip", …)` is immediately shadowed by
  `soundclip = new Sound(this)`, so the empty clip is never used.

| Placement (display list) | Parameters (`onClipEvent(load)`) |
|---|---|
| Castle BackGFX d112; 6-1 BackGFX d164; 6-1-2 BackGFX d378; 6-4 BackGFX d156 | none → `"waterfall"` |
| 5-4 FrontGFX f4 d52 | `sound = "VolcanoErupting"` |
| 6-1 BackGFX d140; 6-3 BackGFX d473/475/477/844 | `sound = "Wind Repeat"` |
| 8-7 BackGFX d3/d35 | `"Wind Repeat"`, `maxvolume = 50`, `range = 0.04` |
| 8-11 BackGFX d6 | `"Wind Repeat"`, `maxvolume = 80`, `range = 0.02` |

The load scripts are cited as
`src/as/DefineSprite_<layer>/frame_1/PlaceObject2_2281_<depth>/CLIPACTIONRECORD onClipEvent(load).as`.

### 2.3 Particles and splashes

| Sprite | Linkage | Spawned by | Behaviour | Evidence |
|---|---|---|---|---|
| 2615 | `WaterBubble` | engine, each breath tick under water, into FrontGFX (`src/as/frame_4/DoAction.as:851`) | rises 3 px/f; removes itself on f40 | `src/as/DefineSprite_2615_WaterBubble/frame_1/DoAction.as:1-4`, `src/as/DefineSprite_2615_WaterBubble/frame_40/DoAction.as:1` |
| 2605 / 2613 | `Run-Splash1` / `Run-Splash2` | engine, `Run-Splash(random(2)+1)` while running on water, `\|xspeed\|/7 + random(2)` per frame (`src/as/frame_4/DoAction.as:802-806`); 2613 is also placed inside both water bottles | droplet bursts, 18 / 8 frames; `stop(); removeMovieClip(this)` on the last frame | `src/as/DefineSprite_2605_Run-Splash1/frame_18/DoAction.as:1-2`, `src/as/DefineSprite_2613_Run-Splash2/frame_8/DoAction.as:1-2` |
| 2635 | `Med-Splash` | engine on water entry with `yspeed > 7` and on a water bounce (`src/as/frame_4/DoAction.as:284`, `src/as/frame_4/DoAction.as:1017`); also placed on `WaterBottle` f4 | 21 frames, in two parts: f1–9 a small ring of droplets, f11–20 a tall splash column. f10 does `removeMovieClip(this); stop()`, so f11–21 and the second identical f21 script never run (bug B4). Its f1 script is empty | `src/as/DefineSprite_2635_Med-Splash/frame_1/DoAction.as` (empty), `src/as/DefineSprite_2635_Med-Splash/frame_10/DoAction.as:1-2`, `src/as/DefineSprite_2635_Med-Splash/frame_21/DoAction.as:1-2` |
| 4689 | `LavaBubble` | `LavaBubbleEmitter` 4690 ([worlds-1-7](../levels/notes/worlds-1-7-castle-mini.md)), passing `speed` and `Yheight` | rises `speed` px/f with an x wobble `sin(wave)·10`, fading `aspeed = 50/(Yheight/speed+5)` per frame. `Yheight` is then randomised ×0.85–1.15 (line 5, after `aspeed` was computed from the unrandomised value). At the top it grows ×1.1 and fades 6 per frame, and removes itself below alpha 10. The second script on f1 is `stop()`, so the solid-red f2 art is never shown | `src/as/DefineSprite_4689_LavaBubble/frame_1/DoAction.as:1-27`, `src/as/DefineSprite_4689_LavaBubble/frame_1/DoAction_2.as:1` |
| 4803 / 4807 | `5-4VolFire1` / `5-4VolFire2` | `VolcanoEruptionCutscene` 4786 into FrontGFX: `"5-4VolFire" + (random(4)+1)` on line 9 and `random(2)+1` on line 14 (`src/as/DefineSprite_4786/frame_2/DoAction.as:9,14`); siblings 4813/4821 (`5-4VolFire3/4`) are outside this list | red / orange glow blobs, 88 frames. Launched with `yspeed = −(9..21)` and `xspeed ∈ {−7.5, −4.5, −1.5, 1.5, 4.5, 7.5}`; gravity +0.5, drag ×0.98; f88 sets `end = true`, and the next tick removes the clip | `src/as/DefineSprite_4803_5-4VolFire1/frame_1/DoAction.as:1-17`, `src/as/DefineSprite_4803_5-4VolFire1/frame_88/DoAction.as:1`; 4807 identical |
| 3879 | — | `KingBobombHurtAnim`, `RobotDefeatSequence`, castle-collapse anims 6972/6993, BC-1..3 backgrounds, `LifeLost`, cutscenes | large fire puff: starts at 50 % scale, alpha 0, random spin `±(2..7)`; grows +12.5 %/f for 4 frames, then shrinks 3 %/f and fades; removes itself on f17; pause-aware | `src/as/DefineSprite_3879/frame_1/DoAction.as:1-20`, `src/as/DefineSprite_3879/frame_5/DoAction.as:1-15`, `src/as/DefineSprite_3879/frame_17/DoAction.as:1-3` |
| 3886 | — | same family (FrontGFX of 8-13…8-16, BC-1…3, `LifeLost`) | small puff: the same pattern, twice as fast (+25 %/f, then −6 %/f), removed on f9 | `src/as/DefineSprite_3886/frame_1/DoAction.as:1-20`, `src/as/DefineSprite_3886/frame_3/DoAction.as:1-15`, `src/as/DefineSprite_3886/frame_9/DoAction.as:1-3` |
| 3893 | — | `KingBobombHurtAnim`, `RobotHurtAnim`, `RobotDefeatSequence`, 10249 | star-shaped spark: alpha +50 and +25 %/f in frames 1–2, then −25 alpha and −3 %/f; removed on f7 | `src/as/DefineSprite_3893/frame_1/DoAction.as:1-18`, `src/as/DefineSprite_3893/frame_3/DoAction.as:1-15`, `src/as/DefineSprite_3893/frame_7/DoAction.as:1-3` |
| 3910 | — | `BowserFire1`, `ExplosionHazard` 5781, `KamekTriangleAttack`, `LifeLost`, `KingBobombHurtAnim`, `RobotDefeatSequence` | white explosion flash and shockwave ring (17 frames, child `body` 921); pause-aware; stops and clears its handler on f17 | `src/as/DefineSprite_3910/frame_1/DoAction.as:1-11`, `src/as/DefineSprite_3910/frame_17/DoAction.as:1-2` |
| 2691 | — | `BreakableBoxArt` 2832 (many), Kamek exit traps 6707/6775, `KamekTriangleAttack`, 10249 | grey smoke puff, 6 frames: fades `alpha/10` and shrinks ×0.98 per tick, turns a random −2..2°/tick, advances one frame every `speed` ticks (default 2); pause-aware; removes itself on f6 | `src/as/DefineSprite_2691/frame_1/DoAction.as:1-28`, `src/as/DefineSprite_2691/frame_6/DoAction.as:1-4` |
| 3288 | — | Bob-omb fuse clip 3291, f2 ([enemies-objects.md](enemies-objects.md)) | 3-frame fuse spark; pause+playpause-aware loop | `src/as/DefineSprite_3288/frame_1/DoAction.as:1-11` |

`removeMovieClip` only works on clips at a non-negative depth. Copies placed on a timeline (2613
inside the bottles, 2635 inside `WaterBottle`) cannot remove themselves. They simply stop on
their last, empty frame, which is harmless.

### 2.4 Library books (4-9, 4-11): 3056, 4490, 4496

These are three book-art sprites with random cover colours:

| Sprite | Frames | Art (renders) |
|---|---|---|
| 3056 | 6 | upright book face, f1–5 red/blue/green/brown/yellow, f6 a thinner yellow "small" variant |
| 4490 | 7 | book lying flat, f1–6 colours, f7 purple |
| 4496 | 5 | thin book spine, f1–4 colours, f5 orange |

* **Script.** All three run `if(small == true) gotoAndStop(<last>); gotoAndStop(random(N)+1);`
  (`src/as/DefineSprite_3056/frame_1/DoAction.as:1-5`, `src/as/DefineSprite_4490/frame_1/DoAction.as:1-5`,
  `src/as/DefineSprite_4496/frame_1/DoAction.as:1-5`).
* **Placements.**
  * 4-9 BackGFX places them, eight with `onClipEvent(load){ small = true; }`
    ([docs/levels/4-9.md](../levels/4-9.md)).
  * 4-11 BackGFX places 47 more.
  * `RotatingBlockPlat` 3089 places 3056 on its frame 9 (block type 9), and so do the LD item
    previews 7714/8849.
  * 4545 (the 4-11 flying books) places 4490/3056/4496 on its frames 1–3.
* **Bug B3.** The second `gotoAndStop` is unconditional, so the `small` frame is overwritten at
  once. The small variants (3056 f6, 4490 f7, 4496 f5) never appear, and every "small" book in
  4-9 shows a random full-size cover, scaled only by its placement matrix. This does not depend
  on the load-versus-frame-1 order (an open question in enemies-objects.md): either `small` is
  not set yet, or the override wins.

---

## 3. Children of documented objects

### 3.1 Player state sprites (Mario 1732 / Luigi 2085)

The player's animation clip `charClip` shows one child sprite per state label
([player.md §8](player.md); the Mario↔Luigi pairing is in [luigi.md §3](luigi.md)).

**Shared patterns:**

* **Freeze handler.** Most state sprites install `onEnterFrame = function(){ _root.PauseGame = false; _root.Course.Char.yspeed = Math.max(0, _root.Course.Char.yspeed); }`.
  This keeps the world running and stops Mario from rising, for example
  `src/as/DefineSprite_1567/frame_1/DoAction.as:1-5`.
* **FLUDD skip.** `if(_root.Fluddpow !== "") gotoAndPlay(_currentframe + 3)` (doors) or `+ 2`
  (painting) jumps past the no-FLUDD turn-around frames to the frames that carry the nozzle
  selector 780. Examples: `src/as/DefineSprite_1547/frame_2/DoAction.as:1-4` (display list: f3–4 show
  1531, f5 shows 1511 + 780) and `src/as/DefineSprite_1579/frame_3/DoAction.as:1-4`.

**Star dance (state `Star` and its nozzle variants):**

| Mario | Luigi | Label | Scripts |
|---|---|---|---|
| 1155 | 1826 | `Star` | f1 `stop()`, `GetStarMusic1()` ("Star Swish" on `bgsong`), wait until grounded. f2 `GetStarMusic2()` ("GetStar" jingle), wait until the song is past 2.2 s or 96 frames have passed. f3 `ZoomoutCam()` every frame until the song is within 0.5 s of its end or 276 frames have passed, then `Blackout()`. f15 `ReturnToCastle()`, stop (`src/as/DefineSprite_1155/frame_1/DoAction.as:1-9`, `src/as/DefineSprite_1155/frame_2/DoAction.as:1-13`, `src/as/DefineSprite_1155/frame_3/DoAction.as:1-20`, `src/as/DefineSprite_1155/frame_15/DoAction.as:1-3`). Two glints: one spins with a decaying speed (`count = 5`, ×0.97 per frame; `src/as/DefineSprite_1155/frame_3/PlaceObject2_275_2/CLIPACTIONRECORD onClipEvent(load).as:2`, `src/as/DefineSprite_1155/frame_3/PlaceObject2_275_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-3`), the other +1°/f (`src/as/DefineSprite_1155/frame_3/PlaceObject2_275_4/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`) |
| 1268 / 1338 / 1424 | 1826 | `HStar` / `TStar` / `RStar` | the same four scripts; one glint at +3°/f (`src/as/DefineSprite_1268/frame_3/PlaceObject2_275_3/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`; 1826: `src/as/DefineSprite_1826/frame_3/PlaceObject2_275_6/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`) |
| 1199 | — | `SStar` | the unused "S" nozzle ([player.md §10 Q9](player.md)). Timed by frames, not by the song: f1 as `Star`; f2 `GetStarMusic2()` without a stop; f43 `ZoomoutCam()`; f80 `Blackout()`; f92 `ReturnToCastle()` (`src/as/DefineSprite_1199/frame_2/DoAction.as:1-5`, `src/as/DefineSprite_1199/frame_43/DoAction.as:1-5`, `src/as/DefineSprite_1199/frame_80/DoAction.as:1`, `src/as/DefineSprite_1199/frame_92/DoAction.as:1-3`) |

The root helpers are `GetStarMusic1/2` (`src/as/frame_3/DoAction_3.as:132-147`) and `ZoomoutCam`
(`src/as/frame_3/DoAction_3.as:1-7`: `nullCam = true`, `coursescale2` shrinks).

**`NewStar` (1157 Mario, 1830 Luigi): unused.** This is a 65/66-frame "star collected without
leaving" sequence:

* f1: wait until grounded;
* f15: `GetStarMusic1()`;
* f40: `newstar = false`, `CalculateStars()`;
* f52: if `StarMessage<TotalStars>` exists, play "mario-goodnews" and show it, else jump to `end`;
  then `SaveFile()` and hold `playpause`;
* f57: wait for **Space** (`KeySPACE`), then `StopMessage()`;
* f62: release `playpause`;
* f65: `attack = false`.

Citations: `src/as/DefineSprite_1157/frame_1/DoAction.as:1-9`, `src/as/DefineSprite_1157/frame_15/DoAction.as:1`,
`src/as/DefineSprite_1157/frame_40/DoAction.as:1-2`, `src/as/DefineSprite_1157/frame_52/DoAction.as:1-18`,
`src/as/DefineSprite_1157/frame_57/DoAction.as:1-11`, `src/as/DefineSprite_1157/frame_62/DoAction.as:1-2`,
`src/as/DefineSprite_1157/frame_65/DoAction.as:1`; frames 2 and 63 only clear
`onEnterFrame`. 1830 is the same, shifted +1 from f15. **No script sets
`attackFrame = "NewStar"`** (`grep -rn NewStar src/as` finds only the engine's state list, which
does not include it), so both sprites are dead content.

**Talk (1528 Mario, 1979 Luigi; identical).** Used by Toad NPC hooks
([npc-dialogue.md](../levels/notes/npc-dialogue.md)).

* f1 installs a pause-aware play loop, and f3 `prevFrame()` makes frames 2–3 an idle toggle.
* Each reaction ends by jumping back to the start of its own label, so it repeats until the NPC
  changes it: `talk` (4–20), `no` (21–37), `yes` (38–52), `noo` (53–59)
  (`src/as/DefineSprite_1528/frame_20/DoAction.as:1-2`, and the same on frames 37, 52 and 59).
* `returnstar` (60–123) hands the tutorial star to Eddie: f60 faces Mario right, f97 fades in
  the Orb clips and sets `Star[39]`, f117 saves, and f123 resets everything and loops to f1.
  This is already explained in [npc-dialogue.md](../levels/notes/npc-dialogue.md).

**Doors, pipes and paintings (Mario / Luigi):**

| State | Mario | Luigi | Frames | Script points |
|---|---|---|---|---|
| `Door` | 1547 | 1998 | 42 | f1 freeze; Mario only: `Skipturn` → f5 (`src/as/DefineSprite_1547/frame_1/DoAction.as:6-10`, [luigi.md §4.9](luigi.md)); f2 FLUDD skip; f30 `Blackout()`; f42 `DoorTrasition(_root.door)`, stop |
| `FrontDoor` | 1567 | 2018 | 42 | f1 freeze; f2 FLUDD skip; f30 `Blackout()`; f42 `DoorTrasition` |
| `FarDoor` | 1568 | 2020 | 36 | the same with `Blackout` on f24 and `DoorTrasition` on f36 |
| `WarpPipe` | 1571 | 2021 | 47 | f1 freeze; f2 FLUDD skip; f15 "WarpPipe" sound (Mario: local `Sound` at `MarioVolume`, `src/as/DefineSprite_1571/frame_15/DoAction.as:1-4`; Luigi differs, luigi.md §4.9); f35 `Blackout`; f47 `DoorTrasition` |
| `BigDoor` | 1572 | 2022 | 100 | f1 freeze; f2 FLUDD skip; f88 `Blackout`; f100 `DoorTrasition` |
| `Painting` | 1579 | 2026 | 68 | f1 freeze, `Maxzoomin = 200`, `CameraZoom = 100`; f3 FLUDD skip (+2); f24 `PaintingSound()` ("enter-painting"); f30 zoom-in that accelerates by 0.5 per frame up to +7 per frame; f55 the same decelerating; f68 `Whiteout()`, stop (`src/as/DefineSprite_1579/frame_1/DoAction.as:1-7`, `src/as/DefineSprite_1579/frame_24/DoAction.as:1`, `src/as/DefineSprite_1579/frame_30/DoAction.as:1-10`, `src/as/DefineSprite_1579/frame_55/DoAction.as:1-9`, `src/as/DefineSprite_1579/frame_68/DoAction.as:1-2`) |

The `Blackout` and `DoorTrasition` lines are shared by all ten sprites
(`src/as/DefineSprite_1547/frame_30/DoAction.as:1`, `src/as/DefineSprite_1547/frame_42/DoAction.as:1-2`). `DoorTrasition` is
defined at `src/as/frame_3/DoAction_3.as:580`.

**Item, key, unlock and held icon:**

* **`Item` (1647 Mario; Luigi 2046 in luigi.md).** 31 frames. f16 `PlayMessage(heldItemMessage)`
  and holds `playpause`; f21 waits for Z, then `StopMessage()`; f26 releases `playpause`; f31
  `_parent._parent.attack = false` (`src/as/DefineSprite_1647/frame_16/DoAction.as:1-5`,
  `src/as/DefineSprite_1647/frame_21/DoAction.as:1-11`, `src/as/DefineSprite_1647/frame_26/DoAction.as:1`,
  `src/as/DefineSprite_1647/frame_31/DoAction.as:1`). Key pickups 4426/5377 enter it
  ([level-objects.md §2.7](level-objects.md)).
* **`Key` (1648).** Waits for the "mario-gotkey" jingle, zooms out, `Blackout`, then
  `newstar = true` and `ReturnToCastle()`
  (`src/as/DefineSprite_1648/frame_1/DoAction.as:1-17`, `src/as/DefineSprite_1648/frame_2/DoAction.as:1-21`,
  `src/as/DefineSprite_1648/frame_14/DoAction.as:1-4`). The frame-count fallback (92/276) is compared with Luigi's
  version in [luigi.md §4.9](luigi.md). Only the Bowser key 2938 enters `Key`.
* **`UnlockDoor` (1657, shared by both players).** 84 frames.
  * f1 keeps the game running and sets `_parent.Skipturn = true` (`src/as/DefineSprite_1657/frame_1/DoAction.as:1-5`).
  * f3 jumps to label `Item` (33) when `_root.unlockdooritem == "Item"` (`src/as/DefineSprite_1657/frame_3/DoAction.as:1-5`).
  * f5 plays "Star Swish" on `bgsoundFX` (`src/as/DefineSprite_1657/frame_5/DoAction.as:1-4`).
  * f32 and f84 set `done = true`, which the door polls through `charClip.frame.done`
    (`src/as/DefineSprite_966_MainDoorClip/frame_3/DoAction.as:70`).
  * f64 plays "TimerEnd" (`src/as/DefineSprite_1657/frame_64/DoAction.as:1-4`).
  * Frames 1–32 are the plain unlock; 33–84 first hold up the `unlockitem` icon (1646).
* **`HeldItemIcon` (1646).** `gotoAndStop(_root.heldItemObtained)`
  (`src/as/DefineSprite_1646/frame_1/DoAction.as:1`). Its labels are `BowserKeyA`, `BowserKeyB`,
  `lvl4keyA/B`, `lvl8keyA..D`, `GreenStar`, `RedStar` and `BlueStar` (f1–11). The star frames
  use the Shine icon 277. Two glints turn +2°/f and −1.5°/f (`src/as/DefineSprite_1646/frame_1/PlaceObject2_275_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`,
  `src/as/DefineSprite_1646/frame_1/PlaceObject2_275_4/CLIPACTIONRECORD onClipEvent(enterFrame).as:2`). It is placed in 1647, 1648, 1657, 2046 and 2047.

**Other player children:**

| Sprite | Role | Script | Evidence |
|---|---|---|---|
| 1585 | `grabbed` pose, also used inside `KingBobombGrabAnim` 3811 and by Luigi | `stop()`; `nextFrame()` (Luigi art) when `_root.CurrentPlayer == "Luigi"` | `src/as/DefineSprite_1585/frame_1/DoAction.as:1-5` |
| 1529 / 1980 | `bosscinema` (Mario 385 frames, Luigi 25) | pause-aware loop | `src/as/DefineSprite_1529/frame_1/DoAction.as:1-11` |
| 1498, 1499, 1500 / 1966, 1967, 1968 | poses inside `SlingStar` 1501 / 1969 (16, 8, 15 frames); 1498 is also in `C-13BG` | pause-aware loop | `src/as/DefineSprite_1498/frame_1/DoAction.as:1-11` |
| 1509 / 1970 | `Flying` turn-around (frame 4 of 1510/1971, which the glider selects when reversing) | f7 `_parent.frame = 1` returns the glider to its normal pose selection | `src/as/DefineSprite_1509/frame_7/DoAction.as:1`; `src/as/DefineSprite_1510/frame_1/DoAction.as:39-72` |
| 1465 / 1894 | `animation` inside `land` 1466 / 1895 | pause-aware loop; f5 `stop(); onEnterFrame = null`. f6–8 (label `jump`) end with the same stop. 1466's re-jump shortcut calls `animation.gotoAndPlay("land")`, a label 1465 does not have, through the undefined `_root.KeyUp` (bug B6) | `src/as/DefineSprite_1465/frame_1/DoAction.as:1-11`, `src/as/DefineSprite_1465/frame_5/DoAction.as:1-2`, `src/as/DefineSprite_1465/frame_8/DoAction.as:1-2`; `src/as/DefineSprite_1466/frame_1/DoAction.as:12-15` |
| 358 | FLUDD tank on Mario's back (pack 352 + nozzle selector 357) | `nextFrame()` (empty frame) when `Fluddpow == ""`, else `stop()` | `src/as/DefineSprite_358/frame_1/DoAction.as:1-8`; nozzle selectors in [player.md §7.5](player.md) |
| 1028 | WingCap wing holder, placed in almost every pose sprite | f1 shows wing 1027, f2 is empty. It switches between them as `_root.WingCap` changes | `src/as/DefineSprite_1028/frame_1/DoAction.as:1-29` |
| 1027 | the wing itself (f1–3 flap, f4–6 folded) | see below | `src/as/DefineSprite_1027/frame_1/DoAction.as:1-41` |
| 1700 | white warp flash, an oval that grows over 20 frames | f20 `stop()` | `src/as/DefineSprite_1700/frame_20/DoAction.as:1`; placed in 1707 f225 / 2072 f222 |

The wing 1027 picks one of two handlers when it is created:

* **Already flapping.** If Mario is in `Flying` with `attack`, or falls (`yspeed > 3`) while Up
  is held, the wing flaps (plays) whenever the game is not paused.
* **Folded.** Otherwise it stops on f1 and starts flapping the first time that condition
  becomes true.

Neither handler ever stops the flap again, so the wing keeps flapping until the pose sprite is
recreated. Both handlers blink the wing with the power-up timer formula
`PowerTimer > 160 || round(PowerTimer / round(PowerTimer/32)) % 2 == 0`, the same rule as the
`Char` power-up frames ([player.md §8](player.md)).

### 3.2 `ExitPainting` (1707 Mario, 2072 Luigi)

This is Mario's state when he arrives in the hub with `newstar == true` (engine:
`src/as/frame_4/DoAction.as:69-73`; `ReturnToCastle` in
[input-flow-audio.md §5.4](input-flow-audio.md)).

**Mario vs Luigi.** All 39 scripts are byte-identical between the two sprites. 1707 has 255
frames and 2072 has 252. The scripts from 1707 f167 on sit 3 frames later than in 2072 (2072
f164…252). All labels are at or before frame 143 in both sprites, so the shift changes no
`gotoAndStop` target.

**Frame 1 (`src/as/DefineSprite_1707/frame_1/DoAction.as:1-52`).** It holds Mario in place for 33 frames: `xspeed = 0`
and `yspeed = −gravity`, which cancels the gravity applied that tick. Then it:

* plays the "exit-painting" jingle (`PaintingSound2()`, `src/as/frame_3/DoAction_3.as:165`) unless
  `changemusic === false` (set by C-13 trigger O2 in
  [triggers.md](../levels/notes/triggers.md));
* jumps by `_root.LastItemGot`. Line 3 is a leftover `trace(LastItemGot)`.

| Label (frame) | `LastItemGot` | Script frames (1707) | What happens |
|---|---|---|---|
| `oldstar` (2) | `"oldStar"` | 10, 15, 18 | wait to land → `StartNewMusicAndIntroNoVar("InsidetheCastleWalls")`; f15 attach `HighscoresScreen`, wait for `DoneWithHighScores`; f18 `newstar = false`, `attack = false` |
| `gotstar` (19) | `"gotStar"` | 29, 30, 41, 48, 58, 63, 67, 72 | land → castle music; f41 `CalculateStars()` and a glint at +2°/f; f48 high scores; f58 if `StarMessage<TotalStars>` exists: `StopBGsong`, "mario-goodnews", `PlayMessage`, else jump to `end` (70); f63 wait for **Z** then `StopMessage`; f67 `PlayMusicAndIntro()`; f72 clear `newstar`/`attack` |
| `gotitem` (73) | `"Key"` | (none until 101) | plays into the `exit` tail. **No script sets `LastItemGot = "Key"`** (`grep -rn 'LastItemGot *=' src/as`), so this label is unreachable |
| `exit` (93) | `"Exit"` (pause-menu exit, `src/as/DefineSprite_818/frame_1/DoAction.as:28`) | 101, 108 | land → castle music unless `changemusic === false`; f108 clear |
| `GameOver` (109) | `"GameOver"` (`LifeLost` with no lives left, `src/as/frame_3/DoAction_3.as:1317`) | 112, 126, 130 | land; f126 castle music unless `changemusic === false`; f130 clear |
| `bowserkey1` (131) | `"BowserKey1"` | 131, 132, 133, 142 | f131 `_xscale = 100`, `yspeed = −14.5`, `xspeed = 6` (a hop to the right in C-5); f132 waits for `yspeed > −2`; f133 waits to land → `bowserkey1land`; f142 `stop()` in case he is still airborne |
| `bowserkey1land` (143) | — | 143 … 255 | see the list below |

`bowserkey1land`, in 1707 frame numbers:

* f143: castle music and a forced `play()` every frame.
* f151: a glint.
* f154: "CONGRATULATIONS! You have obtained the Bowser Key that unlocks the Basement…".
* f159: wait for Z.
* f167: attach `SaveMessage`, wait for `DoneWithHighScores`.
* f171: `StopBGsong()`.
* f178 and f182: two Bowser cinema lines ("…the key you have is cursed! It will warp you far
  away…"), each waiting for a Z rising edge with `CinemaMessageFinished`
  (`src/as/DefineSprite_1707/frame_178/DoAction.as:1-18`).
* f188–220: a "Tick" sound every 5–6 frames. `T()` is defined on f188 and called on f193…220.
* f225: "WarpEnterSFX", and the warp flash 1700.
* f255: `newstar = false`; `changecourse("StarIn","8-E3-1",0,0,0,0,true)`
  (`src/as/DefineSprite_1707/frame_255/DoAction.as:1-2`).

The 8-E3-1 arrival drop is trigger O10 in [triggers.md](../levels/notes/triggers.md).

Other `LastItemGot` values match no branch. `ReturnToCastle` sends `"BowserKey2"` to C-7, but
the frame-1 handler has no branch for it, so the clip would stay on frame 1 with Mario frozen in
`ExitPainting`. That path cannot happen in play: the only `BowserKeyB` pickup (8-E5-4) is never
reached, and the cutscene sets `BowserKey2` instead
([bosses-cutscenes.md §3.1](bosses-cutscenes.md)). It is a latent hang (open question 3).

### 3.3 Toad NPC parts (`ToadNPC` 2543) and the background Toads

The Toad's dialogue logic is in [level-objects.md §8.2](level-objects.md) and
[npc-dialogue.md](../levels/notes/npc-dialogue.md). Its child sprites are:

| Sprite | Role | Script |
|---|---|---|
| 2527 | `body` (120 frames, the pose changes on f60) with the head 2524 as `head` | f1 and f60: `gotoAndPlay(random(40) + _currentframe)`, which desynchronises Toads (`src/as/DefineSprite_2527/frame_1/DoAction.as:1`, `src/as/DefineSprite_2527/frame_60/DoAction.as:1`). Also placed 3× in the Intro cutscene 9773 |
| 2524 | `head`, 508 frames of faces | below |
| 2531 | `bz`, the "press Z" bubble (Z key 2530 on a speech tail 2528) | `aa = 0; _alpha = 0`; eases `_alpha` toward `aa` by 1/4 per frame. 2543 sets `aa`. f51 `gotoAndPlay(2)` loops the Z wobble (`src/as/DefineSprite_2531/frame_1/DoAction.as:1-6`, `src/as/DefineSprite_2531/frame_51/DoAction.as:1`) |
| 2530 | the Z key | `_xscale = _parent._parent._xscale` every frame (`src/as/DefineSprite_2530/frame_1/DoAction.as:1-4`). When the Toad faces left (−100) this mirrors the key a second time, so the Z stays readable |
| 2497 | talking Toad face (mouth open), placed in the head's `Talk` face (f85) and in 2544 | f1: 50 % chance `gotoAndPlay(6)`; f5 and f8 `stop()`, i.e. one of two mouth shapes at random (`src/as/DefineSprite_2497/frame_1/DoAction.as:1-4`, `src/as/DefineSprite_2497/frame_5/DoAction.as:1`, `src/as/DefineSprite_2497/frame_8/DoAction.as:1`) |

**Head 2524.** Frame 1 defines `ChangeFrame()` = `gotoAndPlay(_parent._parent.Mood)` and
`Skip(a)` = `gotoAndPlay(random(a) + _currentframe)`. It then calls `ChangeFrame()`, and with
`Mood` undefined it does `gotoAndStop(2)` (whose script starts the `Smile` loop)
(`src/as/DefineSprite_2524/frame_1/DoAction.as:1-13`). Each face runs to its last frame and calls
`ChangeFrame()` again, so a face loops until `Mood` changes. Random `Skip`s at the face starts
vary the phase.

| Face (label frame) | Skip at start | End script |
|---|---|---|
| `Smile` (2) | `Skip(35)` (`frame_2`) | f69 `ChangeFrame()` |
| `Talk` (70) | — | f99 |
| `Sad` (100) | `Skip(20)` (`frame_100`) | f160 |
| `Mad` (161) | — | f185 |
| `Shocked` (186) | `Skip(15)` at f186 and again at f254 | f270 |
| `Happy` (271) | — | f299 |
| `Confused` (300) | `Skip(20)` | f360 |
| `Crazy` (361) | `Skip(8)` | f398 |
| `Sleep` (399) | — | f410 |
| `WakeUp` (411) | — | f431: if `Mood == "WakeUp"`, set `Mood = "Sad"`, then `ChangeFrame()`. A Toad that is woken up stays sad (`src/as/DefineSprite_2524/frame_431/DoAction.as:1-5`) |
| `ShadowBall` (432) | — | f477 installs a watcher that calls `ChangeFrame()` once when `Mood` changes; f508 `gotoAndPlay(_currentframe − 30)` loops 478–508 (`src/as/DefineSprite_2524/frame_477/DoAction.as:1-10`, `src/as/DefineSprite_2524/frame_508/DoAction.as:1`) |

The end scripts are `src/as/DefineSprite_2524/frame_69/DoAction.as:1` and the same one-liner on frames 99, 160, 185, 270, 299, 360, 398 and 410. The
mood-name mismatches (`"Talking"`, `"Wake-up"`) are covered in
[npc-dialogue.md §4](../levels/notes/npc-dialogue.md).

**Background Toads 2544, 2547, 2553, 2556.** These are standing Toads with built-in faces:

| Sprite | Look (renders) | Frames | Random-phase frames |
|---|---|---|---|
| 2544 | happy; it also places the talking face 2497 four times | 119 | f1, f60 |
| 2547 | smiling | 119 | f1, f60 |
| 2553 | goofy, tongue out | 188 | f1, f95 |
| 2556 | worried | 119 | f1, f60 |

Each of the eight scripts is `gotoAndPlay(random(40) + _currentframe)`
(`src/as/DefineSprite_2544/frame_1/DoAction.as:1`, `src/as/DefineSprite_2544/frame_60/DoAction.as:1`, and so on). They decorate
the C-1 main hall (C-1 BackGFX d370–382) and the cutscenes: root frame 19 (`Intro2`, depths
116–128), its Stuff clips 9938/10065, BowserBattle2's 10249, credits 10626 and 10229/10236
([bosses-cutscenes.md §2](bosses-cutscenes.md)).

### 3.4 `BreakableBoxArt` (2832) children

2832 shows frame `_parent._currentframe + (blocknum−1)·25`: six 25-frame box styles
([level-objects.md §3.1](level-objects.md)). The break animations use these children:

| Style (frames) | Child | Art | Script |
|---|---|---|---|
| 1 (f4) | 2682 | orange debris, 23 frames | pause-aware loop; f23 `onEnterFrame = null; stop()` (`src/as/DefineSprite_2682/frame_1/DoAction.as:1-11`, `src/as/DefineSprite_2682/frame_23/DoAction.as:1-2`) |
| 2 (f29) | 2713 | glass shards, 23 frames | same as 2682 |
| 3 (f51–75) | 2718 | purple glow ring (f1) / solid purple block (f2); f1 `stop()` | in 2832: f51 glow pulses (`sind += 0.1`, `alpha = |sin|·50`, scale 90–140 %; `src/as/DefineSprite_2832/frame_51/PlaceObject3_2718_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-5`); f54 re-placed with an empty `load` (`src/as/DefineSprite_2832/frame_54/PlaceObject2_2718_1/CLIPACTIONRECORD onClipEvent(load).as`), shrinking; f74 a 25 % remnant flickers (`sind++`, `src/as/DefineSprite_2832/frame_74/PlaceObject2_2718_1/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-3`) |
| 4 (f79) | 2757 | stone debris, 30 frames | f30 `stop()` only |
| 5 (f104) | 2794 | grey debris | f30 `stop()` |
| 6 (f129) | 2831 | blue debris | f30 `stop()` |
| all | 2691 | smoke puffs | §2.3 |

2718 is also used by the level designer (8419, `LDSBTile` 8517, `LDTile` 9133), where it shows the
purple tile. Debris 2757/2794/2831 has no pause handler, so it keeps flying while the game is
paused, unlike 2682/2713 (cosmetic inconsistency).

### 3.5 Other object children and props

* **Cannon lid (2273, on `CannonClip` 2276 f2).** `CannonClip` stops on f2 (closed) when
  `cannonsetup == false` ([level-objects.md §5.1](level-objects.md)). 2273 is the closed lid.
  * f1: `stop()`; it waits for `_parent.cannonsetup == true` (set by level scripts, for example
    8-2 and 9-03-2).
  * It then plays a 132-frame opening scene: each frame it sets `Camcenter = _parent`,
    `playpause = true`, `PauseGame = false`; "cannon2" on f42, "cannon1" on f77; f118 the same
    hold.
  * f132: `stop()`, release `playpause`/`PauseGame` and `_parent.play()`, so the cannon goes
    on to its ready frame 3.
  * Citations: `src/as/DefineSprite_2273/frame_1/DoAction.as:1-8`, `src/as/DefineSprite_2273/frame_2/DoAction.as:1-6`,
    `src/as/DefineSprite_2273/frame_42/DoAction.as:1-4`, `src/as/DefineSprite_2273/frame_77/DoAction.as:1-4`,
    `src/as/DefineSprite_2273/frame_118/DoAction.as:1-5`, `src/as/DefineSprite_2273/frame_132/DoAction.as:1-5`.
* **Rolling balls (1-4).** 3707/3708/3709 are documented in
  [instance-scripts.md §10.2](../levels/notes/instance-scripts.md).
  * 3710 is a third, 180-frame path tween carrying 3707. Its frame 1 has the same
    pause+playpause-aware loop (`src/as/DefineSprite_3710/frame_1/DoAction.as:1-11`).
  * The `box` child of 3707 hides itself (`src/as/DefineSprite_3707/frame_2/PlaceObject2_3706_2/CLIPACTIONRECORD onClipEvent(load).as:2`).
  * **Correction.** The display list of 1-4 BackGFX (3711) has **six** ball paths, not three.
    3708 at d831 (unscripted) and d833 (`gotoAndPlay(200)`); 3709 at d835 (unscripted), d837
    and d841; and 3710 at d839, at (1882.3, −32.05). The note above lists only the scripted
    placements. The title backdrop 9318 also places one of each.
* **`SlideBrakeBlock` (4044, 2-3).** Its `box` tweens left 4.15 px/f over 150 frames.
  * While not paused, a placement without `ground = true` (the BackGFX art copy) pushes a
    belly-sliding Mario (`attackFrame == "Dive"`, grounded, `box` touching `feet`): `_x −= 3`,
    `xspeed = xspeed·0.6 − 0.8` (`src/as/DefineSprite_4044/frame_1/DoAction.as:1-20`).
  * The Platforms copies set `ground = true` and only animate.
  * Placements: [instance-scripts.md §7.4](../levels/notes/instance-scripts.md).
* **`RainbowCarpet` driver (4249).** This is the template of the F3 drivers in
  [worlds-1-7 F3](../levels/notes/worlds-1-7-castle-mini.md). It is byte-identical to 5182
  except that it attaches and tests `RainbowCarpetPL` in `Course.BPlatforms`. 5182 uses
  `CustomMovingPL` in `Platforms` (`diff`: `src/as/DefineSprite_4249/frame_2/DoAction.as:10,12-13,36`).
  It therefore has 5182's riding rules: carry by `diffx+accelx`/`diffy`,
  `groundFriction(xspeed,0.3,1.1)`, `−diffx` on landing, `+diffx`/`+diffy/2` on leaving
  (`:16-80`). It is placed in the 3-5, 7-1, 7-3 and 7-4 carpet tracks and in 6790.
* **`WaterPLclip` raft (3104) art.** Child `clip` (3101) has 2 frames: a short and a long plank.
  Its f1 is `stop()`. 3104 chooses `clip.gotoAndStop(Scale)` (`src/as/DefineSprite_3104_WaterPLclip/frame_2/DoAction.as:9`).
  3104's frame-3 script is a plain `stop()` (`src/as/DefineSprite_3104_WaterPLclip/frame_3/DoAction.as:1`) that ends the timeline;
  the physics is in frame 2 ([level-objects.md §6.8](level-objects.md)).
* **`BookGround` (74).** This is the 326-frame collision proxy of `FlippingBookPlatform` 4570
  ([worlds-1-7](../levels/notes/worlds-1-7-castle-mini.md)). Its f1 is `stop()`
  (`src/as/DefineSprite_74_BookGround/frame_1/DoAction.as:1`); 4570 steps it with `gotoAndStop` from
  inside a `tellTarget` (`src/as/DefineSprite_4570/frame_1/DoAction.as:47-53`).
* **`ShineAppearAnim` (1001).** Its f1 `stop()` (`src/as/DefineSprite_1001/frame_1/DoAction.as:1`)
  holds the hidden-shine reveal until `ShineSpriteClip` plays it
  ([level-objects.md §2.6](level-objects.md)).

---

## 4. UI leftovers

| Sprite | Script(s) | Purpose / link |
|---|---|---|
| 135 `HUDFluddTankWave` | f1 `gotoAndPlay(random(399)+1)`; f400 `gotoAndPlay(2)` | FLUDD tank surface wave loop ([hud-ui.md §5](hud-ui.md)); `src/as/DefineSprite_135/frame_1/DoAction.as:1`, `src/as/DefineSprite_135/frame_400/DoAction.as:1` |
| 141 `HUDFluddBubbleShape` | `gotoAndStop(random(3)+1)` | bubble shape ([hud-ui.md §5](hud-ui.md)); `src/as/DefineSprite_141/frame_1/DoAction.as:1` |
| 263 `ContinuePrompt` | f135 `gotoAndPlay(80)` | blinking prompt loop 80–135 ([hud-ui.md §7.2](hud-ui.md)); `src/as/DefineSprite_263/frame_135/DoAction.as:1` |
| 638 `PictureClip` | f1 `stop()`; f24 `stomp` load `gotoAndPlay(50)`; f25 `mini` → `nextFrame()`; f33/f34 `percentnum = "0"`; f34 two swaying bottles 596 (random starts 1–40 and 41–80; ±0.3 acceleration, turning at ±1) | tutorial picture book, every script already explained in [hud-ui.md §7.3](hud-ui.md) |
| 639 `HUDPictureBox` | f1 `stop()`; f2 `picture.gotoAndStop(picturenum)` every frame; f6 `stop()`; f11 `onEnterFrame = null` | picture zoom box ([hud-ui.md §7.3](hud-ui.md)); `src/as/DefineSprite_639/frame_2/DoAction.as:1-5`, `src/as/DefineSprite_639/frame_11/DoAction.as:1` |
| 646 `CinemaMessageBox` | the typing box | [bosses-cutscenes.md §1.2](bosses-cutscenes.md). Details not stated there: it fades toward alpha 100/0 by 1/4 per frame depending on whether `CinemaMessage` is empty; a new message resets typing only when it differs from the last one shown (`lasttm`); lines shorter than 40 characters get a leading blank line in the second text field `txt2` (vertical centring); a Z press shows the whole text; the Z prompt `bz` (184) fades in at 1/2 per frame once the text is complete (`src/as/DefineSprite_646/frame_1/DoAction.as:1-77`) |
| 787 / 791 | shared OFF / ON buttons | see below and bug B1 |
| 2152 `MenuRedTrans` | f10, f30, f51 `stop()` | delete-file confirmation ([boot-save-menus.md §8](boot-save-menus.md)). The stops end the intro (1–10), the "Yes" outro (`YesF` → `play()`, 11–30) and the "No" outro (`NoF` → `gotoAndPlay(40)`, 40–51). The fade handlers then remove the clip (`src/as/DefineSprite_2152_MenuRedTrans/frame_1/DoAction.as:21-60`) |
| 31 `trail` | f6 `this.removeMovieClip(this)` | Wii-pointer trail ([hud-ui.md §13](hud-ui.md)) |
| 47 `redX` | f2 `this.removeMovieClip(this)` | orphan export, a red X ([hud-ui.md §13](hud-ui.md)) |

**OFF/ON buttons 787 and 791.** Both are placed as `OFF` and `ON` in four option panels: 794
(auto quality), 798 (music) and, on the main menu's cheat page, 9532 (`CheatCastleUnlock`) and
9535 (`CheatStarToggle`) (display list).

* Each button grows to 120 % while hovered (frame 3) and greys out on frame 4 when its value is
  already selected (`_parent.Mode == "Off"` for 787, `"On"` for 791).
* On a mouse-down while hovered, it **always** changes the music:
  * 787 (OFF): `MuteBGMusic = false`, `PlayMusicAndIntro()`, `_parent.Mode = "Off"`;
  * 791 (ON): `MuteBGMusic = true`, `StopBGsong()`, `_parent.Mode = "On"`.
* Citations: `src/as/DefineSprite_787/frame_1/DoAction.as:1-30`, `src/as/DefineSprite_791/frame_1/DoAction.as:1-30`.
* The panels' own click handlers toggle their setting only when neither button is hovered
  (`ON.sc == 100 && OFF.sc == 100`; `src/as/DefineSprite_9532/frame_1/DoAction.as:28-47`). The
  consequences are bug B1.

---

## 5. Stub tables

Trivial scripts not discussed above, by owner. "stop" = `stop();`.

| Script(s) | Code | Owner / purpose |
|---|---|---|
| `DefineSprite_74_BookGround/frame_1`, `DefineSprite_638_PictureClip/frame_1`, `DefineSprite_639/frame_1`, `frame_6`, `DefineSprite_1001/frame_1`, `DefineSprite_1700/frame_20`, `DefineSprite_2152_MenuRedTrans/frame_10/30/51`, `DefineSprite_2497/frame_5/8`, `DefineSprite_2718/frame_1`, `DefineSprite_2757/frame_30`, `DefineSprite_2794/frame_30`, `DefineSprite_2831/frame_30`, `DefineSprite_3101/frame_1`, `DefineSprite_3104_WaterPLclip/frame_3`, `DefineSprite_3236_C-13FarBG/frame_1`, `frame_105`, `DefineSprite_3247_C-13BG/frame_1`, `DefineSprite_4689_LavaBubble/frame_1/DoAction_2`, `DefineSprite_1707/frame_142`, `DefineSprite_2072/frame_142` | stop | 23 files, all described in their sections above |
| `DefineSprite_31_trail/frame_6`, `DefineSprite_47_redX/frame_2`, `DefineSprite_2615_WaterBubble/frame_40` | `this.removeMovieClip(this)` | self-removal at the end of the animation |
| `DefineSprite_2605_Run-Splash1/frame_18`, `DefineSprite_2613_Run-Splash2/frame_8` | `stop(); removeMovieClip(this)` | §2.3 |
| `DefineSprite_2635_Med-Splash/frame_10`, `frame_21` | `this.removeMovieClip(this); stop()` | §2.3 (B4) |
| `DefineSprite_2635_Med-Splash/frame_1`, `DefineSprite_3586_SmallWaterBottle/frame_1`, `DefineSprite_4021_WaterBottle/frame_1` | empty script (one blank line) | no effect. The bottles' real scripts are in [level-objects.md §2.8](level-objects.md) |
| `DefineSprite_639/frame_11`, `DefineSprite_1157/frame_2`, `frame_63`, `DefineSprite_1830/frame_2`, `frame_64` | `onEnterFrame = null` | end of a handler |
| `DefineSprite_1465/frame_5`, `frame_8`, `DefineSprite_1894/frame_5`, `frame_8`, `DefineSprite_3910/frame_17` | `stop(); onEnterFrame = null` | end of a pause-aware loop |
| `DefineSprite_2682/frame_23`, `DefineSprite_2713/frame_23` | `onEnterFrame = null; stop()` | end of debris |
| `DefineSprite_3879/frame_17`, `DefineSprite_3886/frame_9`, `DefineSprite_3893/frame_7` | `stop(); onEnterFrame = null; this.removeMovieClip(this)` | end of explosion particles |
| `DefineSprite_1465/frame_1`, `1498`, `1499`, `1500`, `1528`, `1529`, `1894`, `1966`, `1967`, `1968`, `1979`, `1980`, `2682`, `2713`, `3629`, `3742`, `3910` (all `frame_1`) | pause-aware loop | 17 identical files |
| `DefineSprite_3288/frame_1`, `3708`, `3709`, `3710`, `4184` (all `frame_1`) | pause+playpause-aware loop | 5 identical files |
| `DefineSprite_2527/frame_1`, `frame_60`, `2544`, `2547`, `2556` (`frame_1`, `frame_60`), `2553` (`frame_1`, `frame_95`) | `gotoAndPlay(random(40) + _currentframe)` | §3.3 |
| `DefineSprite_135/frame_400`, `DefineSprite_2531/frame_51` | `gotoAndPlay(2)` | loop back to f2 |
| `DefineSprite_141/frame_1`, `DefineSprite_3628/frame_1` | `gotoAndStop(random(3)+1)` | random shape |
| `DefineSprite_2417/frame_16`, `DefineSprite_4184/frame_271` | `gotoAndStop("repeat"); play()` | loop to label `repeat` |
| `DefineSprite_1509/frame_7`, `DefineSprite_1970/frame_7` | `_parent.frame = 1` | §3.1 |
| `DefineSprite_1528/frame_3`, `DefineSprite_1979/frame_3` | `prevFrame()` | §3.1 Talk idle |
| `DefineSprite_1199/frame_80` and the ten door/pipe `Blackout` frames (`1547/30`, `1567/30`, `1568/24`, `1571/35`, `1572/88`, `1998/30`, `2018/30`, `2020/24`, `2021/35`, `2022/88`) | `_root.Blackout()` | §3.1 |
| `DefineSprite_1155/frame_15`, `1199/frame_92`, `1268/frame_15`, `1338/frame_15`, `1424/frame_15`, `1826/frame_15` | `ReturnToCastle(); onEnterFrame = null; stop()` | §3.1 |
| `frame_2` of `DefineSprite_1547`, `1567`, `1568`, `1571`, `1572`, `1998`, `2018`, `2020`, `2021`, `2022` | `if(_root.Fluddpow !== "") gotoAndPlay(_currentframe + 3)` | FLUDD skip, §3.1 |
| `DefineSprite_1547/frame_42`, `1567/frame_42`, `1568/frame_36`, `1571/frame_47`, `1572/frame_100` and Luigi's `1998/42`, `2018/42`, `2020/36`, `2021/47`, `2022/100` | `_root.DoorTrasition(_root.door); stop()` | §3.1 |
| `DefineSprite_1707/frame_193`, `199`, `205`, `210`, `215`, `220`; `DefineSprite_2072/frame_190`, `196`, `202`, `207`, `212`, `217` | `T()` | "Tick" countdown before the Bowser-key warp, §3.2 |
| `DefineSprite_1157/frame_65`, `DefineSprite_1830/frame_66` | `Char.attack = false` | §3.1 |
| clip events `_rotation += 1` (`277/…275_1`, `277/…275_3`, `1155/frame_3/…275_4`), `+= 2` (`1646/…275_2`, `3651/…275_1`, `4546/…4545_2`, `4546/…4545_7`, `1707/frame_41`, `1707/frame_151`, `2072/frame_41`, `2072/frame_151`), `+= 3` (`1268`, `1338`, `1424` `frame_3/…275_3`, `1826/frame_3/…275_6`), `−= 1.5` (`1646/…275_4`) | glint spin | decorative glints |
| `DefineSprite_2203/frame_1/…2201_17`, `…_19`, `DefineSprite_2226/frame_2/…2201_{2,4,6,8,10}` | `gotoAndPlay(random(8)+1)` in `load` | random-phase sparkles (§2.1) |

---

## 6. Bugs

* **B1. Option ON/OFF buttons change the music on every panel, and the cheat toggles
  desynchronise.** 787/791 always write `MuteBGMusic` and call `PlayMusicAndIntro()` or
  `StopBGsong()` (`src/as/DefineSprite_787/frame_1/DoAction.as:21-28`,
  `src/as/DefineSprite_791/frame_1/DoAction.as:21-28`). They are also the buttons of the auto-quality
  panel 794 and the cheat panels 9532/9535.
  * **Auto quality (794).** Clicking ON turns auto quality on **and mutes the music**. Clicking
    OFF un-mutes and restarts the song. 794 applies `AutoQuality` from `Mode` every frame
    (`src/as/DefineSprite_794/frame_1/DoAction.as:26-33`), so the quality part still works.
  * **Cheat panels (9532/9535).** The panels write `CheatCastleUnlock`/`CheatStarToggle` only
    in their own click branch, which is skipped while a live button is hovered
    (`src/as/DefineSprite_9532/frame_1/DoAction.as:28-47`). Clicking the ON/OFF button therefore flips
    the displayed `Mode` and the music, but **not** the cheat. Only clicking the label area (or
    the greyed button) toggles the cheat. When the menu page is rebuilt, `Mode` is re-read from
    the real flag (`:1-9`), so the display then snaps back.
* **B2. 4-11 sky books.** `m1._rotation -= 3` should be `m2`
  (`src/as/DefineSprite_4546_4-11BG/frame_1/DoAction.as:9,16`). `m1`'s ±3 cancel out, and `m2` never
  gets its counter-rotation. Cosmetic.
* **B3. "small" books never show.** The `if(small == true) gotoAndStop(k)` in 3056/4490/4496 is
  overridden by the unconditional `gotoAndStop(random(N)+1)` on the next line (missing `else`).
  This affects the eight `small = true` placements in 4-9 (§2.4).
* **B4. `Med-Splash` column never plays.** f10 removes (or, for timeline copies, stops) the clip,
  so f11–21 (the tall splash) and the f21 script are unreachable
  (`src/as/DefineSprite_2635_Med-Splash/frame_10/DoAction.as:1-2`). Water entry only ever shows the
  small droplet ring. Whether the column was meant for water entry is a hypothesis.
* **B5. 2-3 mid background depends on quality.** The 2-3 mirroring and snowman removal are in
  3950's frame-2 script, which runs only on HIGH (§1.1). On MEDIUM, 2-3 shows the 2-1 hills
  unmirrored and with the snowman.
* **B6. `land` animation shortcut is doubly dead.** 1466 calls `animation.gotoAndPlay("land")`
  (`src/as/DefineSprite_1466/frame_1/DoAction.as:12-15`), but its child 1465 (and Luigi's 1894) has
  only the label `jump` (f6) (`data/frame_labels.csv`). This adds to
  [player.md §10 Q7](player.md), where the call is already unreachable because `_root.KeyUp` is
  undefined (only `KeyUP` exists, `src/as/frame_2/DoAction_2.as:102`). Frames 6–8 of 1465/1894 are
  never shown.

Dead content found on the way, not bugs: `NewStar` 1157/1830; `SStar` 1199; the `gotitem` label
of 1707/2072; 2226 f2; 3572 f4; `LavaBubble` f2; the `light` line on MEDIUM in 3651; the empty
`createEmptyMovieClip("soundclip")` in 2281 and `C-13BG` f160; `trace(LastItemGot)` in 1707/2072
f1.

---

## 7. Open questions

1. **2281 pan sign.** Is `currentCamX` in the same coordinate space as `_X + _parent._x`
   (BackGFX-local)? If the layer is offset, the pan and distance would be wrong. The
   0.15/0.04/0.02 ranges suggest it was tuned in game, so it is probably the same space
   (hypothesis).
2. **2175/2457 load tint.** Is the dark-red load-time tint visible for one frame before the
   enterFrame formula replaces it? This needs an emulator capture.
3. **`ExitPainting` with `LastItemGot = "BowserKey2"`** (or any value other than the six handled
   ones) would leave Mario frozen in the hub. Is there any path (save-file edits, the level
   designer) that reaches it?
4. **Med-Splash intent.** Was f10's removal meant only for the bottle copy (`WaterBottle` f4)?
   The engine's attached copies would then have been meant to show the column.
5. **5-3 wheel 4708 and the 570 instances in 4733.** The art was not identified beyond "a small
   wheel"; 570 is placed 8× at 50 %.
6. **1027 wing latch.** Is the never-stopping flap visible in play? Most pose changes recreate
   the wing, so it may not matter.

---

## 8. Proposed names

`char_id | name | evidence`

* `358 | FluddPackOnBack | pack 352 + nozzle selector 357; DefineSprite_358/frame_1/DoAction.as:1-8 hides it when Fluddpow == ""`
* `277 | ShineSpriteIcon | Shine art 276 + two glints 275 (+1°/f); PictureClip pages and HeldItemIcon f9`
* `1027 | WingCapWingFlap | 6-frame wing; flaps in Flying or when falling with Up; PowerTimer blink (DefineSprite_1027/frame_1/DoAction.as:1-41)`
* `1028 | WingCapWing | shows 1027 only while _root.WingCap (DefineSprite_1028/frame_1/DoAction.as:1-29); placed in nearly every pose sprite`
* `1155 | MarioStarDance | charClip label Star; GetStarMusic1/2, ZoomoutCam, Blackout, ReturnToCastle`
* `1268 | MarioStarDanceHover | label HStar; scripts = 1155 except the glint`
* `1338 | MarioStarDanceTurbo | label TStar; identical to 1268`
* `1424 | MarioStarDanceRocket | label RStar; identical to 1268`
* `1199 | MarioStarDanceS | label SStar (unused S nozzle); frame-timed variant`
* `1826 | LuigiStarDance | Luigi Star/HStar/TStar/RStar; identical to 1268`
* `1157 | MarioNewStarUnused | label NewStar, never set by any script; CalculateStars/StarMessage/SaveFile`
* `1830 | LuigiNewStarUnused | Luigi copy of 1157, frames shifted +1`
* `1465 | MarioLandAnim | animation child of land 1466; label jump (f6) unreachable`
* `1894 | LuigiLandAnim | animation child of 1895; identical to 1465`
* `1498 | MarioSlingStarPoseA | 16-frame pose in SlingStar 1501 and C-13BG; pause-aware loop`
* `1499 | MarioSlingStarPoseB | 8-frame pose in SlingStar 1501`
* `1500 | MarioSlingStarPoseC | 15-frame pose in SlingStar 1501`
* `1966 | LuigiSlingStarPoseA | Luigi copy of 1498 in 1969`
* `1967 | LuigiSlingStarPoseB | Luigi copy of 1499 in 1969`
* `1968 | LuigiSlingStarPoseC | Luigi copy of 1500 in 1969`
* `1509 | MarioFlyingTurn | Flying 1510 frame 4; f7 _parent.frame = 1`
* `1970 | LuigiFlyingTurn | Flying 1971 frame 4; f7 _parent.frame = 1`
* `1528 | MarioTalk | labels talk/no/yes/noo/returnstar; Star[39] on returnstar`
* `1979 | LuigiTalk | identical to 1528`
* `1529 | MarioBossCinema | label bosscinema, 385-frame pause-aware loop`
* `1980 | LuigiBossCinema | label bosscinema, 25 frames`
* `1547 | MarioDoor | label Door; Skipturn, Blackout f30, DoorTrasition f42`
* `1567 | MarioFrontDoor | label FrontDoor; Blackout f30, DoorTrasition f42`
* `1568 | MarioFarDoor | label FarDoor; Blackout f24, DoorTrasition f36`
* `1571 | MarioWarpPipe | label WarpPipe; "WarpPipe" sound f15, DoorTrasition f47`
* `1572 | MarioBigDoor | label BigDoor; Blackout f88, DoorTrasition f100`
* `1579 | MarioPaintingEnter | label Painting; PaintingSound f24, zoom-in, Whiteout f68`
* `1998 | LuigiDoor | Luigi Door (no Skipturn)`
* `2018 | LuigiFrontDoor | identical to 1567`
* `2020 | LuigiFarDoor | identical to 1568`
* `2021 | LuigiWarpPipe | WarpPipe with the sound on bgsong`
* `2022 | LuigiBigDoor | identical to 1572`
* `2026 | LuigiPaintingEnter | identical to 1579`
* `1585 | PlayerGrabbedPose | label grabbed and KingBobombGrabAnim; nextFrame for Luigi`
* `1646 | HeldItemIcon | gotoAndStop(_root.heldItemObtained); labels BowserKeyA..BlueStar`
* `1647 | MarioItemGet | label Item; PlayMessage(heldItemMessage), wait Z, attack=false`
* `1648 | MarioKeyGet | label Key; mario-gotkey, Blackout, newstar, ReturnToCastle`
* `1657 | PlayerUnlockDoor | label UnlockDoor; Skipturn, done flag f32/f84, Item branch f33`
* `1700 | WarpFlash | 20-frame expanding white oval, placed at the warp frame of 1707/2072`
* `1707 | MarioExitPainting | label ExitPainting; branches oldstar/gotstar/exit/GameOver/bowserkey1 by LastItemGot`
* `2072 | LuigiExitPainting | byte-identical scripts to 1707, frames 164+ three earlier`
* `2203 | CastleTwinklePair | two 2201 sparkles with random start; in 2223 and 9303`
* `2273 | CannonLidOpenSequence | CannonClip f2; waits cannonsetup, camera on cannon, cannon2/cannon1, _parent.play()`
* `2417 | BulletBillChompAnim | GoldBill/8763 child clip; loops 2-16 via label repeat`
* `2497 | ToadTalkFace | open-mouth Toad face, random one of two; in 2524 Talk and 2544`
* `2524 | ToadHead | head; faces Smile..ShadowBall = labels; ChangeFrame()=gotoAndPlay(Mood)`
* `2527 | ToadBody | ToadNPC body with head 2524; random phase f1/f60`
* `2530 | ToadZPromptKey | Z key; _xscale = grandparent _xscale keeps it readable`
* `2531 | ToadZPrompt | ToadNPC bz; alpha eases to aa; Z wobble loop 2-51`
* `2544 | BackgroundToadTalking | standing Toad with talking face 2497; C-1 and cutscenes`
* `2547 | BackgroundToadSmiling | standing Toad, smiling; C-1 and cutscenes`
* `2553 | BackgroundToadGoofy | standing Toad, tongue out, 188 frames`
* `2556 | BackgroundToadWorried | standing Toad, worried face`
* `2682 | BreakBoxDebrisOrange | BreakableBoxArt style 1 f4; 23-frame debris`
* `2713 | BreakBoxDebrisGlass | BreakableBoxArt style 2 f29; glass shards`
* `2718 | PurpleBoxGlow | style 3 glow ring/block in 2832 and LD tiles`
* `2757 | BreakBoxDebrisStone | style 4 f79`
* `2794 | BreakBoxDebrisGrey | style 5 f104`
* `2831 | BreakBoxDebrisBlue | style 6 f129`
* `2691 | SmokePuff | 6-frame fading puff; BreakableBoxArt, Kamek traps, 10249`
* `2886 | ShineOrbGlowBack | C-4 BackGFX s; b/c glows rotate -3/+1.1 deg/f`
* `2901 | ShineOrbGlowFront | C-4 FrontGFX s; c/d rotate ±0.8 deg/f`
* `3056 | LibraryBookUpright | random cover colour 1-5, unreachable small f6; 4-9/4-11, RotatingBlockPlat f9`
* `4490 | LibraryBookFlat | random cover 1-6, unreachable small f7`
* `4496 | LibraryBookSpine | random cover 1-4, unreachable small f5`
* `3101 | WaterRaftArt | WaterPLclip child clip; frame = Scale (1 short, 2 long)`
* `3288 | BobombFuseSpark | 3-frame spark on fuse clip 3291 f2`
* `3628 | CloudRandom | gotoAndStop(random(3)+1); clouds in 3629, 9-04, Deco* sprites`
* `3651 | SilverStarArt | SilverStar 3669 art; light ray by BGquality`
* `3710 | RollingBallPathC | 180-frame tween carrying 3707; 1-4 BackGFX d839`
* `3879 | ExplosionPuffLarge | grow +12.5%/f then fade, self-remove f17; KB/robot/castle explosions`
* `3886 | ExplosionPuffSmall | twice as fast as 3879, self-remove f9`
* `3893 | ExplosionSparkStar | star spark, self-remove f7`
* `3910 | ExplosionShockwave | flash + ring with body 921; BowserFire1, ExplosionHazard, LifeLost`
* `3948 | SnowmanDeco | 2-1MidBG snowman; hides when bg mirrored (2-3)`
* `3950 | SnowyHillsMidBG | 2-1MidBG child bg; BGquality frames; 2-3 mirror on f2`
* `4200 | StarnumRocksArt | 3-2 BackGFX art twin of 4208; gone when Starnum >= 3`
* `4249 | RainbowCarpetDriver | attaches RainbowCarpetPL on BPlatforms; template of 5182/7190`
* `4451 | LatticeGirderQuality | _root._quality HIGH/BEST f1 else f2; 4-7, 8-1, 8-E2-1, M3-1`
* `787 | OptionOffButton | OFF child of 794/798/9532/9535; unmutes music on click`
* `791 | OptionOnButton | ON child of 794/798/9532/9535; mutes music on click`
* `833 | DistantCastleStarTint | Peach's Castle in 8-E1-2-2CloseBG tinted by TotalStars`
