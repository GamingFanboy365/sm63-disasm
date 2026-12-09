# In-game HUD, pause menu, overlays and screen transitions

Scope: the `Stats Clip` HUD (sprite 825, attached as `_root.Stats`) and every child sprite it
places, including the pause menu (820/819) and its star map; the course-clear high-score screen
(`HighscoresScreen` 7536) and the two save prompts (`StarcoinMessage` 7555, `SaveMessage` 7556)
with their shared buttons; the area-name banner's fader (7543); the 1-Up popup (`1upAnimation`
6503); the eight directional wipe transitions (`righttransition` … `downtransition2`, 7467–7491);
the `InvertWave` effect (7494); the mouse-pointer trail (31) and `redX` (47); and leftover
unnamed children of the title/file-select menus (MenuRedTrans buttons 2144/2147, file-slot
widgets, quality buttons, credits scroller, clouds).

This note links to the following documents and does not repeat them:

* `StartChar` (which attaches `Stats`, `Transition` and `pointer`), `CharCode` (coin → life, HP
  coins → HP), `PlayMessage`/`PlayPicture`/`StopMessage`/`StopPicture`, `AreaTextClipF`,
  `Blackout`/`Blackin`/`Whiteout`, `LifeLost`/`ReviveMario`, the `StarIn`/`Fromwhite`/`Blackout`/
  `Whiteout`/`LifeLost` clips and the P-key pause toggle: [input-flow-audio.md](input-flow-audio.md)
  (§2.2, §4, §7.2).
* The save file, `RecordCoin1..11`, `SaveFile`/`SaveHighScores`, the options sub-buttons
  787/791/794/798/808/809 and the main-menu sprites (9536, 9415, 9422, 9517, MenuRedTrans 2152):
  [boot-save-menus.md](boot-save-menus.md) (§4, §8.3).
* The star-get / exit-painting sequences 1707 and 2072 (labels `oldstar`, `gotstar`, `exit`,
  `GameOver` …) that open the high-score and save screens: [input-flow-audio.md §5.4](input-flow-audio.md)
  and [luigi.md](luigi.md).
* The Toad dialogue model, the `CodedSign` sign/picture flow, StarCoin pickup and the
  StarcoinMessage milestone texts: [level-objects.md](level-objects.md) (§2.5, §8.1, §8.2).
* The cinema message box 646 (placed inside `Stats`): [bosses-cutscenes.md §1.1](bosses-cutscenes.md).
* Nozzle-on-back selector 780 (also placed on the pause menu's FLUDD page): [player.md](player.md).

All paths are relative to `src/as/`. Display-list facts (depth, position, instance name, which
child is on which frame, fill colours) were read from the SWF tag stream with the
`tools/swfindex.py` parser and are marked "(display list)". Positions are stage pixels; the stage
is 450×300 and runs at 32 fps (`frame_3/DoAction_2.as:444-446`), so all timers count frames.

---------------------------------------------------------------------------

## 1. Overview

```
StartChar()  ──attach "Stats Clip" as _root.Stats at (0,0)          frame_3/DoAction.as:141
   Stats (825, 2 frames, stops on f2)
   ├─ screenfilter (85)        black full-screen overlay, alpha driven by levels
   ├─ 114  HP pie (111) / breath pie (113) with slide-in/slide-out timeline
   ├─ 160  FLUDD meter (tank 149, pressure gauge 153, nozzle icon 127, % text 159)
   ├─ 180  graphics-quality widget (mm 169 + chooser 179)
   ├─ tm (186) Toad/NPC text box             646  cinema text box (bosses doc)
   ├─ text fields: Coins, TotalStars, TotalStarCoins, TextHint; 243 red/silver; 250 lives
   ├─ Message (266) sign text box            Picture (639) picture box → PictureClip (638)
   ├─ 820  pause slider → 819 pause menu (pages default/starmap/fludd/options/exit)
   └─ 822  fps counter + automatic quality control
RemoveCourse()  ── _root.Stats.removeMovieClip()                     frame_3/DoAction_3.as:418
```

* **Lifetime.** `Stats` exists only while a course runs: `StartChar` attaches it
  (`frame_3/DoAction.as:141`) and `RemoveCourse` removes it (`frame_3/DoAction_3.as:418`). Every
  course change therefore re-creates the HUD, which re-runs every frame-1 script below
  (for example the pause clip resets `_root.PauseGame = false`, `DefineSprite_820/frame_1/DoAction.as:2`).
* **Root frame 2 instances.** Root frame 2 also places `Stats Clip` (depth 6536), the eight
  directional transitions, `InvertWave`, `HighscoresScreen`, `AreaTextClip`, `StarcoinMessage`
  and `SaveMessage` off-stage, and root frame 3 removes them (display list; same mechanism as the
  menu clips in [boot-save-menus.md §2](boot-save-menus.md)).
  Their frame-1 scripts run once during that frame. Unlike the menu clips, none of these
  has a `trans` guard (hypothesis: harmless, because the globals they read, such as
  `QualityArray`, `Qualitynum` and `AutoQuality`, are only initialised on root frame 3,
  `frame_3/DoAction_2.as:433-436`).
* **Who drives the HUD.** No engine function updates the HUD directly. Every widget polls
  `_root` variables in its own `onEnterFrame`, and the counters are `DefineEditText` fields bound
  to `_root.*` variables. The engine only writes the variables (`CharCode`, `MarioHit`, pickups) and
  calls four entry points: `PlayMessage`, `StopMessage`, `PlayPicture` and `StopPicture`
  (`frame_3/DoAction_3.as:1251-1268`), plus `AreaTextClipF` (`:1350-1353`).
* **Mouse-only menus.** The pause menu and the quality widget take mouse input only. The
  save/high-score prompts accept both mouse and arrow keys with Z/X/Space.
* **No camera HUD.** Camera zoom (`KeyPlus`/`KeyMinus` → `CameraZoom ±2`,
  `frame_3/DoAction.as:236-243`) has no on-screen indicator. No sprite reads `CameraZoom` for
  display.

## 2. `Stats Clip` (825): layout and static counters

Display list of sprite 825, frame 1 (frame 2 only swaps shape 823 → 824 at depth 122 and runs
`stop()`, `DefineSprite_825_Stats Clip/frame_2/DoAction.as:1`):

| Depth | Child | Instance | Position | What it shows |
|---|---|---|---|---|
| 1 | 85 | `screenfilter` | (225,150) | black overlay (§3) |
| 3 | 114 | – | (225,25) | HP / breath pies (§4) |
| 9 | 160 | – | (431,267) | FLUDD meter (§5) |
| 45 | 180 | – | (32,271) | quality widget (§6) |
| 65 | 186 | `tm` | (246,259) | Toad/NPC text box (§7.1) |
| 70–75 | EditText 187/191 | – | (364–366, 3–5) | `_root.Coins`. Each counter is two stacked fields (shadow + face) plus a `"="` field, which is probably drawn as "×" by the HUD font (hypothesis) |
| 76 | 17 | – | (343,10) | coin icon |
| 72/78 | EditText 189/193 | – | (45–47, 13–15) | `_root.TotalStars` |
| 81 | shape 197 | – | (225,150) | static HUD art (star / star-coin icons) |
| 82/84 | EditText 198/200 | – | (137–139, 11–13) | `_root.TotalStarCoins` |
| 86 | 243 | – | (422,27) | red-coin / silver-star counter (§2.1) |
| 98 | 250 | – | (306,15) | lives counter (§2.1) |
| 104 | 266 | `Message` | (0,0) | sign text box (§7.2) |
| 110 | 639 | `Picture` | (0,0) | picture box (§7.3) |
| 112 | EditText 640 | – | (6,40) | `_root.TextHint` (HTML, white Arial 11) |
| 113 | 646 | – | (246,259) | cinema text box (bosses-cutscenes.md) |
| 118 | 820 | – | (225,150) | pause menu (§8) |
| 120 | 822 | – | (23,290) | fps text + auto quality (§9) |
| 122 | shape 823→824 | – | (0,0) | on frame 2, a 25%-alpha black shape (fill `00000040`). Possibly a stage border (hypothesis) |

The pause clip 820 has **no instance name** (display list: its PlaceObject2 has no name flag).
`StarcoinMessage` and `SaveMessage` call `_root.Stats.Pause.gotoAndStop(1)` every frame
(`DefineSprite_7555_StarcoinMessage/frame_1/DoAction.as:129`, `DefineSprite_7556_SaveMessage/frame_1/DoAction.as:62`),
so those calls address nothing. The pause menu stays shut anyway because those prompts hold
`PauseGame = true` (§8.1). [level-objects.md §2.5](level-objects.md)
describes this call as moving the "HUD pause clip"; read it as "intends to".

`TextHint` is written by 24 scripts, mostly hint trigger boxes
([level-objects.md §9.1](level-objects.md)). `StartChar` clears it.

### 2.1 Small counters

* **243 red coins / silver stars**: 4 frames. Frame 1 shows both `_root.RedCoins` and
  `_root.SilverStars` with icons 214 and 234. Frame 2 shows silver stars only, in the top slot.
  Frame 3 shows red coins only. Frame 4 is empty. The frame is chosen every frame from
  `RedCoins <= 0` and `SilverStars <= 0` (`DefineSprite_243/frame_1/DoAction.as:1-17`), so each line
  appears only after the first coin or star of its kind.
* **250 lives**: shows `_root.CharLives` and an icon on frame 1, and nothing on frame 2. On load it
  goes to frame 2 when `_root.TotalStars == 0` (`DefineSprite_250/frame_1/DoAction.as:1-8`). This
  matches `LifeLost`, which adds the life back while `TotalStars == 0`
  (`frame_3/DoAction_3.as:1308-1312`). Before the first star, lives are neither shown nor spent.
* The same 243 and 250 sprites and copies of the three counters are also placed on the pause
  menu's default page (§8.2).

## 3. `screenfilter` (85)

Two frames: frame 1 is empty and frame 2 holds shape 84 (solid black, `000000`) stretched over the
stage (display list). The script sets `_alpha = 0` and then shows frame 2 only while
`_alpha > 0` (`DefineSprite_85/frame_1/DoAction.as:1-13`). Levels dim the screen by writing
`_root.Stats.screenfilter._alpha`:

| Writer | Value |
|---|---|
| Castle grounds C-1 | `(64 - TotalStars) * 0.25`, so 16% darker with no stars and none at 64 (`DefineSprite_2565_C-1BackGFX/frame_1/DoAction.as:25`) |
| 4-10 switches | `-= 17.5` per switch (`DefineSprite_4531_4-10BackGFX/frame_3/PlaceObject2_3114_SwitchClip_137/CLIPACTIONRECORD onClipEvent(load).as:4`, `…_140/…:4`) |
| 4-10 FrontGFX sprites 903/908 | ramps by `+4`/`+5` per frame; fixed at 24 or 50 (`DefineSprite_903/frame_96/DoAction.as:4`, `frame_101:1`, `frame_151:1`; `DefineSprite_908/frame_45/DoAction.as:11`, `frame_55:13`) |

Because the HUD is re-created on every area change, the filter returns to 0 on each `StartChar`.

## 4. HP and breath meter (114, 111, 113, 94)

**111 HP pie** (9 frames = HP 0…8) and **113 breath pie** (9 frames = `WaterHP` 0…8; the
pie art, shape 87…110, is shared and 113 adds a background 112). Each pie keeps a fractional
`frame` and moves it 0.3 toward the target value every frame, so a change of one segment takes about 3–4
frames (`DefineSprite_111/frame_1/DoAction.as:1-13`, `DefineSprite_113/frame_1/DoAction.as:1-13`).

**94 HP-coin ring** (child of 111 at (0.5,-16)): shows frame `hpcoincount + 1` (0–5 coins
toward the next HP), or frame 6 when `CharHP == 8` (`DefineSprite_94/frame_1/DoAction.as:3-8`).
`CharCode` turns 5 HP coins into +1 HP and sets `hpcoinplay = true` (`frame_3/DoAction.as:250-255`).
94 then calls `animation.play()` and clears the flag (`:9-13`). However, 94's only child (sprite 89, depth 1) has no
instance name (display list), so the flash animation never plays. Only the flag reset has an
effect (hypothesis: a renamed or deleted child).

**114 meter timeline** (96 frames) slides the pies in and out at the top centre. Labels:
`slower` 21, `water` 36, `hurtwater` 56, `both` 65, `waterhurt` 66, `hpaway` 76, `wateraway` 86
(`data/frame_labels.csv`). Tweens from the display list: frames 2–15 slide the HP pie up by 50 px (out of view),
16–20 bring it back down, 21–35 bring it down more slowly, 36–45 bring in the breath pie, 46–55
hide it, 56–65 split into two pies at x ±30, and 66–75 / 76–95 bring in or hide one of the pair.

| Stop frame | Shows | Leaves when | Script |
|---|---|---|---|
| 1 | HP pie | HP stayed 8 for more than 160 frames, then play to 15 (hide). `WaterHP <= 7` → `hurtwater` | `DefineSprite_114/frame_1/DoAction.as:4-26` |
| 15 | nothing | HP changed or `< 8`: damage (or HP < 7) plays 16–20, healing plays `slower`. `WaterHP != 8` → `water` | `frame_15/DoAction.as:3-25` |
| 45 | breath pie | `CharHP < 7` → `hurtwater`; `WaterHP >= 8` → play 46–55 (hide) → frame 15 | `frame_45/DoAction.as:3-17`, `frame_55:1` |
| 65 | both | `CharHP >= 8` → `hpaway` (→ 45); `WaterHP >= 8` → `wateraway` (→ 1) | `frame_65/DoAction.as:3-18`, `frame_85:1`, `frame_96:1` |

The ends of the tweens jump back to a stop frame: 20 and 35 → 1, 75 → `both`
(`frame_20`, `frame_35`, `frame_75`). At load, frame 1 jumps to 45 if only the breath is low, or to `both` if both are low
(`frame_1/DoAction.as:27-34`). The pies are hidden while HP is full and the player is
dry for 5 s (160 f).

## 5. FLUDD meter (160 and children)

Bottom-right, at (431,267). Frame 1 holds the meter; frame 2 is empty. The script
(`DefineSprite_160/frame_1/DoAction.as:2-21`) does the following every frame:

* `cl.gotoAndStop(clamp(round(Waterpercent*5), 2, 500))`: the tank `cl` (149) has 500
  frames of water level. `Waterpercent = WaterAmount / TotalWater * 100` comes from `CharCode`
  (`frame_3/DoAction.as:234`; `TotalWater = 10000`, `frame_3/DoAction_2.as:3`).
* `percentnum = round(Waterpercent)` is shown by 159. `powernum = round(Power/TotalPower*100) + 1`
  (1…101) is shown by the pressure gauge 153 (101 frames, `DefineSprite_153/frame_1/DoAction.as:1-4`).
* When `_root.Fluddpow == ""` (no FLUDD) it goes to the empty frame 2 and installs a watcher that
  returns to frame 1 once a nozzle is set. Re-entering frame 1 re-runs the script, which restores the
  original handler.

Children:

| Sprite | Role | Evidence |
|---|---|---|
| 127 | Nozzle icon: labels `H`/`R`/`T` (frames 2–4) selected by `gotoAndStop(_root.Fluddpow)`, 50% alpha, bobs ±5 px (`cos`, 0.05 rad/f ≈ 126-frame period) | `DefineSprite_127/frame_1/DoAction.as:1-17` |
| 149 `cl` | Tank water (500 frames), with two wave clips 135, five bubbles 142 and 148 (300-frame loop, no script) | display list |
| 135 | Surface wave loop (frames 2–400), starts at a random frame | `DefineSprite_135/frame_1/DoAction.as:1`, `frame_400:1` |
| 142 / 141 | Rising bubble: waits 10–109 frames, then fades in, rises and grows; it fades when above `-WaterPercent*1.1`. 141 picks one of 3 bubble shapes | `DefineSprite_142/frame_1/DoAction.as:1-11`, `frame_2/DoAction.as:1-27`; `DefineSprite_141/frame_1/DoAction.as:1` |
| 153 | Pressure gauge (morph shape, frame `powernum`) | `DefineSprite_153/frame_1/DoAction.as:3` |
| 159 | Percentage text `_parent.percentnum`. Frame 1 is a single white field; frame 2 adds a black shadow copy and is used when `_root.BGquality == "LOW"` | `DefineSprite_159/frame_1/DoAction.as:1-11`; display list |

**Bug: the bubbles never rise.** 142 tests `_root.WaterPercent` (capital P), but the engine only writes
`_root.Waterpercent`. SWF 8 identifiers are case-sensitive, so the test reads `undefined >= 10`, which is
false, and the bubbles stay invisible on frame 2 (hypothesis: not checked in a player;
`grep WaterPercent` matches only this sprite).

## 6. Graphics-quality widget (180, 169, 164, 179)

Bottom-left, at (32,271). It is a fold-out chooser for Flash's `_quality`:

* **169 `mm`**: frames 1–4 show the current quality icon (`qnum + 1`). It maps
  `_root._quality` LOW/MEDIUM/HIGH/BEST to `_parent.qnum` 0–3 every frame
  (`DefineSprite_169/frame_1/DoAction.as:1-20`). Its child `clip` (164, 22 frames) is the
  fold-out tab. A clip event parks it on frame 22, which is closed
  (`DefineSprite_169/frame_1/PlaceObject2_164_1/CLIPACTIONRECORD onClipEvent(load).as:2`).
  164 grows to 130% while the mouse is over it (`DefineSprite_164/frame_1/DoAction.as:2-13`;
  `frame_22:1` is `stop()`).
* **179 chooser**: holds four options `q0`…`q3` (LOW…BEST; display list). While the tab is open
  (`mm.clip._currentframe < 5`), the hovered option and the current option grow to 130%.
  Clicking an option sets `_root._quality = _root.QualityArray[i]` and `qnum = i`
  (`DefineSprite_179/frame_1/DoAction.as:2-53`; `QualityArray = ["LOW","MEDIUM","HIGH","BEST"]`,
  `frame_3/DoAction_2.as:435`). Clicking the tab installs `CloseFunction`. When the tab is open, this
  function steps `clip` forward to 22 and moves the chooser down 1 px per frame. When the tab is closed, it steps
  `clip` back to 1 and moves the chooser up (`:54-82`).
* The widget does not change `_root.Qualitynum`. The automatic controller (§9) maps `_quality`
  back to `Qualitynum` within 5 frames, and if `AutoQuality` is on it can override the choice.

## 7. Text and picture boxes

### 7.1 `tm` (186): NPC/Toad text box

The box fades its `_alpha` toward 100 while `_root.ToadMessage != ""` and toward 0 otherwise (÷4 per
frame). Once it is above 98% alpha it types `ToadMessage` 2 characters per frame into `txt` and `txt2`.
Messages shorter than 40 characters get a leading `" \r "` so that they sit on the second line. Pressing
Z completes the text at once. The prompt `bz` (184) fades in (÷2) when the text is complete
(`DefineSprite_186/frame_1/DoAction.as:1-73`). The field on screen is `txt2` (yellow `#ffffb3`
Arial 15). Toad's script compares `Stats.tm.txt == ToadMessage` and `Stats.tm.bz._alpha >= 98` to
end a line (`DefineSprite_2543/frame_1/DoAction.as:166`); see
[level-objects.md §8.2](level-objects.md). Sprite 646 at the same position is the
cinema box for cutscenes ([bosses-cutscenes.md](bosses-cutscenes.md)). It reuses `bz` 184.

### 7.2 `Message` (266): sign text box

Answers input-flow-audio.md §8 Q9. The timeline (display list) has 11 frames:

| Frames | Content |
|---|---|
| 1 | `stop()` (`DefineSprite_266/frame_1/DoAction.as:1`); holds only a static `DefineText` 251 at (-69,-87), which lies off-stage. This is probably an authoring label (hypothesis) |
| 2–6 | morph 252→253: the box opens |
| 6 | `stop()` (`frame_6/DoAction.as:1`); text field `mtext` (white Arial 17, centred) and the blinking prompt 263 at (229,263) |
| 7–11 | box closes (frame 11 shows the gradient shape 265). The clip then wraps to frame 1 and stops |

`PlayMessage(text)` = `gotoAndPlay(1)` + `mtext = text`; `StopMessage()` = `gotoAndPlay(7)`
(`frame_3/DoAction_3.as:1251-1264`). The box has no input handling of its own. The caller, usually a
`CodedSign`, waits for Z and calls `StopMessage`
([level-objects.md §8.1](level-objects.md)).

**263 prompt** (135 frames, no logic except `gotoAndPlay(80)` at frame 135, `DefineSprite_263/frame_135/DoAction.as:1`):
it plays an intro over frames 1–79 and then loops 80–135. It is also placed on most `PictureClip` pages. It is
read as the "press Z to continue" indicator (hypothesis from placement only).

### 7.3 `Picture` (639) and `PictureClip` (638)

639 (11 frames): frame 1 `stop()`. Frame 2 places `picture` (`PictureClip` 638) at the stage
centre at 10% scale and shows `picture.gotoAndStop(picturenum)` every frame
(`DefineSprite_639/frame_2/DoAction.as:1-5`). The picture zooms 10→16→32→61→100% over frames 2–6, and frame 6 stops
(`frame_6:1`). Frames 7–10 shrink it back to 10%. Frame 11 removes it and clears the handler
(`frame_11:1`) (display list). The entry points are `PlayPicture(n)`, which sets `picturenum`, and `StopPicture()`
(`frame_3/DoAction_3.as:1256-1268`).

`PictureClip` 638 (40 frames, labels in `data/sprites.csv`) is a book of tutorial and map pages:
`Start`; red-coin maps `1m`/`1mrc` … `7m` (`… Red Coin Map` text, red coins drawn with 214); `ttt`,
`zoom`, `controls`, `goomba`, `bomb`, `stomp`, `squish`, `invis`, `wing`, `metal`, `hover`, `refill`,
`turbo`, `rocket`, `breakbox`, `silverstar`. It is also attached at 9% scale with `mini:true` as the
thumbnail on a `CodedSign` that has `picture` set. That copy is resized to 25 px wide after 4 frames
(`DefineSprite_1009/frame_1/DoAction.as:1-21`). Scripts inside 638:

| Where | What | Evidence |
|---|---|---|
| f1 | `stop()` | `DefineSprite_638_PictureClip/frame_1/DoAction.as:1` |
| f24 `stomp` | second Goomba-stomp clip 441 starts at its frame 50, out of phase with the first | `frame_24/PlaceObject2_441_12/CLIPACTIONRECORD onClipEvent(load).as:2` |
| f25 `squish` | `mini` copies skip to frame 26, which has a larger "BEWARE OF FALLING OBJECTS" text | `frame_25/DoAction.as:1-4` |
| f33 `hover`, f34 `refill` | `percentnum = "0"` (text variable of the embedded meter art; hypothesis) | `frame_33/DoAction.as:1`, `frame_34/DoAction.as:1` |
| f34 `refill` | two water-bottle clips 596 sway left and right (acceleration ±0.3, turning at ±1) from random start frames | `frame_34/PlaceObject2_596_9/…onClipEvent(load|enterFrame).as`, `…596_11/…` |
| 418 (`goomba` page) | frame 1 Mario, frame 2 Luigi (`_root.CurrentPlayer`) | `DefineSprite_418/frame_1/DoAction.as:1-8` |
| 614 (`breakbox` page) | frame 1 full size, frame 2 when `_parent.mini` | `DefineSprite_614/frame_1/DoAction.as:1-8` |
| 637 (`silverstar` page) | frame `6 - SilverStars` (full) or `12 - SilverStars` (mini): the page shows how many silver stars remain. Sparkles 275 spin at +1/+2° per frame | `DefineSprite_637/frame_1/DoAction.as:1-11`; `frame_1…7/Place*_275_*/…onClipEvent(enterFrame).as` |
| 573 (inside 574 on the `metal` page) | vertical "breathing": `_yscale = startscale + sin(wave)*flux`, `wave += 0.05`. The same sprite is placed on many lava/desert `*FrontGFX` layers (`data/sprite_graph.csv`), so it is a generic heat/lava shimmer | `DefineSprite_573/frame_1/DoAction.as:1-9` |

### 7.4 Area-name banner fader (7543, inside `AreaTextClip` 7544)

`AreaTextClipF(txt, frame)` attaches 7544 into `Stats` at (225,75). It has 51 call sites, for example
`AreaTextClipF("Snowman's Land\r<i>(Course #2)</i>",1)`. 7544's own frame-1 guard is described in
[input-flow-audio.md §4](input-flow-audio.md). 7544 has 60 frames, but frames
2–60 contain no display-list changes, so the `frame` argument has no visible effect (display list;
hypothesis: an unused per-course style index). Its child 7543 runs the fade:

| Frame | Action | Evidence |
|---|---|---|
| 1 | wait 9 frames | `DefineSprite_7543/frame_1/DoAction.as:1-10` |
| 2–10 | text `_parent.txt` (white Arial 20, centred) appears; `bg._alpha += 10` per frame | `frame_2/DoAction.as:1-4` |
| 11–84 | `bg._alpha = 100`; hold 74 frames (≈2.3 s) | `frame_11/DoAction.as:1-2` |
| 85–94 | `bg._alpha -= 10` per frame | `frame_85/DoAction.as:1-4` |
| 95 | `bg._alpha = 0`; remove the whole banner | `frame_95/DoAction.as:1-3` |

## 8. Pause menu (820 → 819)

### 8.1 Slider 820

P (`_root.KeyHome`, `frame_2/DoAction_2.as:236`) toggles the menu. The edge logic is in
[input-flow-audio.md §2.2](input-flow-audio.md) (`DefineSprite_820/frame_1/DoAction.as:1-34`).
Frames 2–15 place the menu 819 and slide it from y = 20 to 0. Frame 15 `stop()`s
(`DefineSprite_820/frame_15/DoAction.as:1`). Frame 1 holds only an off-stage static text 647
(authoring label; hypothesis). Consequences of the timeline:

* **Unpause happens on frame 1, not on the key press.** Closing sets `rewind`, and the clip
  `prevFrame()`s back through 14 frames. Re-entering frame 1 re-runs its script, which sets
  `PauseGame = false` (`:2`). The game therefore stays frozen for the 14-frame (0.44 s) slide-out.
* **819 is re-created on every open.** Frame 1 replaces depth 1 with the static text, so each open
  re-runs 819's initialisation and the star map's star and coin evaluation (§8.3).
* **Another pause owner blocks the menu.** Any code that holds `PauseGame = true` (StarCoin prompt, save
  prompt) makes a P press take the "close" branch, and the `_currentframe > 1 && PauseGame !== true`
  test cannot open the menu either (`:9-29`).

### 8.2 Menu 819 and its pages

819 (7 frames; labels `default` 2, `starmap` 3, `fludd` 4, `options` 5, `exit` 6, `refresh` 7).
Its frame-1 script (`DefineSprite_819/frame_1/DoAction.as`) does the following:

* defines `Trans(a){ fr = a; trans.play(); }` and `clicked = false` (`:1-6`);
* sets `level` from `_root.Playinglevel` 1…11: "Bob-omb Battle Field" … "Tick Tock Clock". Otherwise it uses
  "Castle Grounds" when `Starnamenum == 0`, else "Secret Course" (`:7-58`). Course 7 is
  misspelt **"Raindbow Ride"** here (`:41`), while the high-score screen spells it correctly
  (`DefineSprite_7536_HighscoresScreen/frame_1/DoAction.as:30`);
* sets `star = "<b>" + StarNameArray[Starnamenum]` and `desc = StarDescArray[Starnamenum]` (`:59-60`)
  (the arrays are in [boot-save-menus.md §2](boot-save-menus.md)) and then calls `gotoAndStop("default")` (`:61`).

**Page fader `trans` (686)**, 13 frames: frames 1–6 fade from transparent to black (morph 683,
`ffffff00` → `000000ff`). Frame 7 is solid black and calls `_parent.gotoAndStop("refresh")`, an empty page. Frame 8
calls `_parent.gotoAndStop(_parent.fr)`. Frames 8–12 fade back in. Frame 13 sets `_parent.clicked = false` and
returns to frame 1 (`DefineSprite_686/frame_1/DoAction.as:1`, `frame_7:1`, `frame_8:1`,
`frame_13:1-2`; display list).

**Navigation buttons.** 652, 656, 660, 666 and 691 share the same script. On hover the button eases to 120% (÷2) unless
`_parent.clicked`. A mouse press on a hovered button sets the scale to 140%, `clicked = true` and
`_parent.Trans(<page>)` (`DefineSprite_652/frame_1/DoAction.as:1-23`; same in 656, 660, 666, 691):

| Sprite | Target page | Slot (display list) |
|---|---|---|
| 660 | `starmap` | left (-120,76) |
| 652 | `fludd` | lower-left (-120,122) |
| 656 | `options` | right (120,76) |
| 666 | `exit` | lower-right (120,124) |
| 691 | `default` ("back") | takes the slot of the page that is open |

Each sub-page removes its own button and moves 691 into that slot, so the other three
buttons stay usable as shortcuts (display list, frames 3–6).

| Page | Content | Evidence |
|---|---|---|
| `default` (2) | title art 662; `level`, `star`, `desc` text; Coins / TotalStars / TotalStarCoins fields; 243; 250 | display list |
| `starmap` (3) | page icon 659 (×1.4); star map `sm` (762, §8.3); tabs 699/703; scroll arrows 694 ×2 (the second set to `_rotation = 180` by a clip event) | `DefineSprite_819/frame_3/PlaceObject3_694_29/CLIPACTIONRECORD onClipEvent(load).as:2` |
| `fludd` (4) | nozzle buttons 774 H (40,-55), 772 R (40,10), 769 T (-40,10), 782 none (-40,-55); Mario-with-nozzle art 780, frame chosen from `Fluddpow` (`""`→4, T→3, R→2, H→1) | `DefineSprite_819/frame_4/PlaceObject2_780_34/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-17` |
| `options` (5) | 794 auto quality, 798 music, 809 background quality: the same sprites as the main-menu Options page ([boot-save-menus.md §8.3](boot-save-menus.md)) | display list |
| `exit` (6) | 813 "exit to title", 818 "exit course" | below |

**Nozzle buttons (769/772/774/782).** The button shows frame 1 when the nozzle is unlocked in this course
(`FluddArray[Playinglevel][3|2|1]`) and frame 2 (locked) otherwise. It is held at 115% while it is the
active nozzle or is hovered. A click sets `_root.Fluddpow` to `"T"`/`"R"`/`"H"` if the nozzle is unlocked
**or** `_root.SaveFluddT/R/H` is true, and `CanSwitchFludd !== false` (`DefineSprite_769/frame_1/DoAction.as:1-32`,
`DefineSprite_772/…`, `DefineSprite_774/…`). 782 sets `Fluddpow = ""` (no FLUDD), with only the
`CanSwitchFludd` check (`DefineSprite_782/frame_1/DoAction.as:18-24`). This is the mouse alternative to
`ChangeFludd` (Shift); it applies the same unlock rule as `frame_2/DoAction_2.as:301,314`.

**Exit buttons.** Both run `starwarpframe = false; Blackout()` and wait for `Blackout`'s frame 11
to set `starwarpframe` ([input-flow-audio.md §4](input-flow-audio.md)):

* 813 → `_root.ReturnToTitle()` (`DefineSprite_813/frame_1/DoAction.as:14-30`). Nothing is saved.
* 818 → `newstar = true; LastItemGot = "Exit"; ReturnToCastle()`, which plays the exit-painting `exit`
  label (`DefineSprite_818/frame_1/DoAction.as:14-33`). It is greyed out (frame 3, 90%, alpha 75, handlers
  removed) when `TotalStars == 0` or when `Star[41] == false && BowserKey1 == true` (`:34-47`).
  `Star[41]` is "Mushroom Kingdom 2" (`frame_2/DoAction.as:524`). The second condition is read as
  "after the first Bowser key, the player may not leave until Mushroom Kingdom 2 is cleared"
  (hypothesis).

### 8.3 Star map `sm` (762)

Frames: 1 is init, 2 shows stars, 3 shows star coins, 4 is `blank`. The two tabs swap pages through `blank` so
that every icon is re-created and re-evaluated: 699 goes to frame 3 (coins) and 703 goes to frame 2 (stars). Each tab
is drawn active (100%) only on its own page and dimmed (75%, alpha 50) otherwise
(`DefineSprite_699/frame_1/DoAction.as:1-36`, `DefineSprite_703/frame_1/DoAction.as:1-36`). The
arrows 694 scroll `sm._y` by ±4 px per step: one step on press, then one step every frame
after 6 frames of hold. Each arrow fades out at its end stop (`sm._y >= 0`, or
`sm._y <= -sm._height + 100`) (`DefineSprite_694/frame_1/DoAction.as:1-71`).

**Stars page** (display list positions; icons 711 named by star index):

| Rows | Stars | Row header (left) | Evidence |
|---|---|---|---|
| y −73 … 47, 7 rows × 5 | 1–35 (courses 1–7) | 714, 717, 720, 723, 726, 729, 732 (`st` = 1, 6, …, 31) | `DefineSprite_714/frame_1/DoAction.as:1` … `DefineSprite_732/frame_1/DoAction.as:1` |
| y 67 … 107, 3 rows × 3 | 55–63 (mini courses 1–3) | 735, 738, 741 (`st` = 55, 58, 61) | `DefineSprite_735/…:1`, `DefineSprite_741/frame_1/DoAction.as:1-31` |
| below divider 742, y 127 … 227 | 39 41 50 51 36 / 40 42 37 / 44 45 46 / 47 48 49 / 52 53 54 / 43 38 64 | none | display list |
| right column x 158 | `hs1`…`hs10` = `RecordCoin1..7, 9, 10, 11`, with a coin icon 17 | `DefineSprite_762/frame_1/DoAction.as:1-10` |

* 711 star: frame 2 is unknown, 3 is collected (`_root.Star[_name]`), 4 is "shine" (part of a completed
  set). With `CheatStarToggle` a click within 10 px toggles the star and calls `CalculateStars()`
  (`DefineSprite_711/frame_1/DoAction.as:1-31`).
* A row header stays on frame 1 ("?") until any star of its row is collected. When all stars of
  the row are collected it marks them `shine` (`DefineSprite_714/frame_1/DoAction.as:1-31`).
* The castle groups below the divider are marked `shine` by 762's own script when the whole group is
  collected: {39,41,50,51,36}, {40,42,37}, {44,45,46}, {47,48,49}, {52,53,54}, {38,43,64}
  (`DefineSprite_762/frame_1/DoAction.as:11-68`).

**Star-coin page.** 64 icons 760 named 1–64, laid out as 7 rows × 6 (coins 1–42, courses 1–7), three
rows × 3 (43–45, 46–48, 49–51, beside the mini-course rows), and then the secret coins 52–64. Each icon
shows frame 2 if `_root.StarCoin[_name]`. With `CheatStarToggle` a click toggles the coin and calls
`CalculateStarCoins()` (`DefineSprite_760/frame_1/DoAction.as:1-27`). The level data agrees with this
layout: M1-1…M3-3 place StarCoinNum 43–51 (`data/level_objects.csv`). That differs from
`MiniCourseSelect`, which counts `StarCoin[3N-3+i+49]` = 50–58 (`frame_12/DoAction.as:9`); see Open questions.

## 9. fps counter and automatic quality (822)

822 is placed at (23,290) and holds a text field `frtxt` ("fps: unknown"); it `stop()`s on frame 1, so the
field stays visible (`DefineSprite_822/frame_1/DoAction.as:1-11`; display list).

* **On load** (every `Stats` attach): if `_quality` is BEST or HIGH and `AutoQuality` is on, it
  lowers `Qualitynum` by 1 and applies `_quality = QualityArray[Qualitynum]` (`:1-7`). Each new area
  therefore starts one step lower and must earn its quality back (hypothesis about intent).
* **Every 5 frames while unpaused** (`count++ >= 4`, so the window is 5 frames): it re-reads `_quality` into
  `Qualitynum` and computes `diff = round(10000 / Δms * 5) / 10`, the frames per second over the window to 0.1.
  It shows `"fps: " + diff` (zero-padded below 10, with `.0` appended to whole numbers). If
  `diff/32 < 0.7` (below 22.4 fps) it does `qn2--`; if `> 0.9` (above 28.8 fps) it does `qn2++`. When `qn2 > 30`
  (31 good windows ≈ 155 frames) it raises the quality one step, and when `qn2 < -15` (16 bad windows ≈ 80 frames)
  it lowers it, clamped to 0…3. The result is applied only when `_root.AutoQuality` is true (`:12-76`).
* **While paused** it only updates the fps text (`:78-95`).

`AutoQuality` (default `true`, `frame_3/DoAction_2.as:433`) is toggled by the Options pages (794)
and by the context menu ([boot-save-menus.md §3](boot-save-menus.md)).

## 10. Course-clear and save overlays

### 10.1 `HighscoresScreen` (7536)

Attached at the stage centre by the exit-painting sequences 1707 and 2072 at frames 15 (`oldstar`) and 48
(`gotstar`). The sequence stops, sets `DoneWithHighScores = false`, holds `PauseGame = false`
every frame, and continues when the screen sets `DoneWithHighScores` (`DefineSprite_1707/frame_15/DoAction.as:1-15`,
`frame_48/DoAction.as:1-15`; same in `DefineSprite_2072`).

Timeline (40 frames, display list): the course name `cou` appears at frame 1, the star name `sta` at 3, the coin tally 7514
at 5, and second-line variants of the texts at 12 and 14. Frame 17 `stop()`s with `stopnum = 17`. Then come the buttons
7529 (19), 7532 (21) and 7535 (23), and frame 40 `stop()`s with `clicked = false`
(`DefineSprite_7536_HighscoresScreen/frame_17/DoAction.as:1-2`, `frame_40/DoAction.as:1-3`).

* **Setup** (`frame_1/DoAction.as:1-50`): `level` from `_root.lastPlayinglevel` (1–11, else
  "Secret Course"), `star = StarNameArray[lastStarnamenum]`. `lastPlayinglevel` and `lastStarnamenum`
  are set when a shine is collected (`DefineSprite_1002_ShineSpriteClip/frame_1/DoAction.as:56-57`).
* **Coin tally 7514** (75 frames; label `nohighscore` 75): `hi = "Highscore:  " + RecordCoin[lastPlayinglevel]`,
  `maxnum = _root.TotalCoins` (which `ReturnToCastle` copies from `Coins`, `frame_3/DoAction_3.as:453`).
  While the parent sits on its stop frame, it counts up 1 coin per frame and plays "Coin (Small)" on every
  second count. At the end it plays "CoinJingle". If `TotalCoins > RecordCoin` (and not "Secret Course") it plays its own
  "New Highscore!" animation (frames 2–74, `hi` rewritten to the new score at frame 68). Frame 74
  then calls `_parent.play()`. Otherwise it calls `_parent.play()` directly. For "Secret Course" it jumps to `nohighscore`, where only
  the count is shown (`DefineSprite_7514/frame_1/DoAction.as:1-43`, `frame_68:1`, `frame_74:1-2`).
* **Choices** (frame 40). The cursor `hl` "1"…"3" moves with Right/Down (+1) and Left/Up (−1), once per
  key press, and wraps around. Mouse movement over a button also sets `hl` (`frame_1/DoAction.as:102-158`). The buttons are:

| Button | Function | Effect | Evidence |
|---|---|---|---|
| 7529 (`_name="1"`) | `SAVE()` | `SaveFile()`. If `TotalCoins > RecordCoin`: update the record and `SaveHighScores()`. Then fade out (alpha −5, y −3 per frame for 20 frames), `DoneWithHighScores = true`, remove | `frame_1/DoAction.as:51-71` |
| 7532 (`"2"`) | `NOSAVE()` | same fade, `DoneWithHighScores = true`. The coin record is **not** updated, not even in memory | `:72-86` |
| 7535 (`"3"`) | `SAVEXIT()` | `newstar = false; SaveFile(); Blackout()`; on `starwarpframe` → `ReturnToTitle()`. The coin record is **not** updated | `:87-101` |

The coin record therefore survives only through "Save", because `SaveFile` does not write `RecordCoin`
([boot-save-menus.md §4.4](boot-save-menus.md)).

### 10.2 Shared prompt buttons (7529, 7532, 7535) and their background 7524

The three button scripts are identical except for `_name` and the parent function they call
(`SAVE`/`NOSAVE`/`SAVEXIT`) (`DefineSprite_7529/frame_1/DoAction.as:1-63`, `DefineSprite_7532/…`,
`DefineSprite_7535/frame_1/DoAction.as:1-62`). They are active only while `_parent._currentframe == _parent.stopnum`:

* Highlight: the button scales to 125% (÷5) and its `txt` to 115% (÷8), and shows frame 2.
* Confirm: Z, X or Space while highlighted, or a click while `_parent.clicked == false`. A click also sets
  `clicked = true`; a key confirm does not.
* Exit animation: the button spins (`rotspeed` 5, then −1 per frame), squashes (`scaly` 14, then −1.2 per frame, floor −50,
  `_xscale >= 20`) and fades out (alpha −3 per frame).
* `_parent.clicked` is undefined until the parent's stop frame sets it to `false`, so neither the keyboard
  handler (`if(clicked == false)`) nor clicks work before the prompt has finished appearing.

7524 is the button background: an animated morph loop over frames 2–159 that starts at a random frame and contains a
script-less `DefineButton2` 7517 (`DefineSprite_7524/frame_1/DoAction.as:1`, `frame_159:1`).

### 10.3 `StarcoinMessage` (7555) and `SaveMessage` (7556)

Both reuse 7529 (`SAVE`) and 7532 (`NOSAVE`) and the same two-choice `hl` logic (`ChangeHL` wraps
1↔2), and both force `PauseGame = true` every frame. `StarcoinMessage` is described in
[level-objects.md §2.5](level-objects.md): `mess` milestone
texts at `DefineSprite_7555_StarcoinMessage/frame_1/DoAction.as:1-61`, `SAVE`/`NOSAVE` at `:62-98`
(each fades alpha −10 per frame for 10 frames, plays `ItemAppears`, sets `PauseGame = false` and removes
the box), and the stop at frame 20 (`frame_20/DoAction.as:1-3`). The box opens over frames 1–5 (morph 7545 → shape 7553), shows the
`mess` field (yellow Arial 18) at frame 2, and the buttons at frames 7 and 8 (display list).

`SaveMessage` (15 frames) is the "save?" prompt opened by 1707/2072 (frames 167/164), 5687 (frame 156), the
ending sprite 10249 (frame 734) and the C-4 castle area (`DefineSprite_2894_C-4BackGFX/frame_1/DoAction.as:17`). Its `SAVE`/`NOSAVE` set `DoneWithHighScores = true` and `PauseGame = false`
(`DefineSprite_7556_SaveMessage/frame_1/DoAction.as:1-31`); see [bosses-cutscenes.md](bosses-cutscenes.md).
The buttons appear at frames 2 and 3, and frame 15 stops with `stopnum = 15; clicked = false`
(`DefineSprite_7556_SaveMessage/frame_15/DoAction.as:1-3`).

### 10.4 Death, game over, star get

These need no new sprite: `LifeLost` (7502), the `GameOver` label of 1707/2072, and the star-get / exit
sequences are covered in [input-flow-audio.md §7.2](input-flow-audio.md) and
[bosses-cutscenes.md](bosses-cutscenes.md). The HUD adds nothing to them, apart from the lives counter (§2.1).

## 11. 1-Up popup (`1upAnimation` 6503) and `1UpBG` (6485)

`CharCode` subtracts 100 coins, adds a life and attaches `1upAnimation` into `Course.FrontGFX` at
Mario's position (`frame_3/DoAction.as:244-249`). The popup is therefore a world object, not part of the
HUD, and it scrolls with the level. It is 40 frames long: art 2229 and `light` 2231 at y −40, plus a small shape. Frame 13 plays
the "1up" sound through `_root.bgsoundFX` at `BgVolume` (`DefineSprite_6503_1upAnimation/frame_13/DoAction.as:1-4`),
and frame 40 removes the clip (`frame_40/DoAction.as:1-2`).

`1UpBG` (6485) is not UI: it is the far background of course 9-01 (`_root["9-01FarBackground"] = "1UpBG"`,
`frame_3/DoAction_2.as:335`). At BGquality HIGH/MEDIUM it scrolls two 1-Up-mushroom clips `m1`/`m2` (sprite
2232) at ±3 px per frame and wraps them at ±320/330. At LOW it shows a static frame 2
(`DefineSprite_6485_1UpBG/frame_1/DoAction.as:1-21`).

## 12. Screen transitions

### 12.1 Directional wipes (7467–7491)

Each direction has two clips: an "out" wipe (`righttransition`, `lefttransition`, `uptransition`,
`downtransition`) that covers the screen and signals, and an "in" wipe (`…2`) that uncovers it. They are attached
at the stage centre: the "out" clip directly by level scripts, and the "in" clip as the `StartChar` transition linkage `i`
(`changecourse("downtransition2", …)`).

| Clip | Frames | Script | Visual (display list) |
|---|---|---|---|
| `righttransition` 7470 | 17 | f16 `_root.warpframe = true`; f17 remove | black morph 7468→7469 (frames 1–14), full black (shape 84) at 15–16 |
| `lefttransition` 7487 | 17 | f16 `warpframe = true`; f17 remove | same pattern |
| `uptransition` 7477 | 17 | f16 `warpframe = true`; f17 remove | same pattern |
| `downtransition` 7484 | 16 | f15 `warpframe = true`; f16 remove | same pattern, one frame shorter |
| `righttransition2` 7467 | 18 | f18 remove | full black at 1–2, morph 7464→7465 (3–16), last sliver 7466 at 17 |
| `lefttransition2` 7491, `uptransition2` 7481, `downtransition2` 7474 | 17 | f17 remove | same pattern |

Evidence: `DefineSprite_7470_righttransition/frame_16/DoAction.as:1`, `frame_17/DoAction.as:1`;
`DefineSprite_7487_lefttransition/frame_16/DoAction.as:1`, `frame_17:1`;
`DefineSprite_7477_uptransition/frame_16/DoAction.as:1`, `frame_17:1`;
`DefineSprite_7484_downtransition/frame_15/DoAction.as:1`, `frame_16:1`;
`DefineSprite_7467_righttransition2/frame_18/DoAction.as:1`; `DefineSprite_7491_lefttransition2/frame_17/DoAction.as:1`;
`DefineSprite_7481_uptransition2/frame_17/DoAction.as:1`; `DefineSprite_7474_downtransition2/frame_17/DoAction.as:1`.

**Handshake.** A level's BackGFX script resets `_root.warpframe = false` on load (82 scripts, e.g.
`DefineSprite_4414_4-4BackGFX/frame_3/DoAction.as:19`). When Mario reaches a warp it freezes him, attaches the
"out" wipe, and when `warpframe` becomes true it calls `changecourse("<dir>transition2", …)`
(`DefineSprite_4414_4-4BackGFX/frame_3/DoAction.as:31-45`). The Level Designer uses the same
handshake for its horizontal level splits (`frame_5/DoAction.as:1544-1566`). Reference counts
(`grep '"<name>"'`): `righttransition` 109 in 43 files, `lefttransition` 120/45, `uptransition` 59/29,
`downtransition` 44/21, `righttransition2` 57/44, `lefttransition2` 58/43, `uptransition2` 26/24,
`downtransition2` 20/19.

The fades `Blackout`, `StarIn` (iris), `Fromwhite` and `Whiteout`, and the use of `StarIn` by
`DoorTrasition`, are documented in [input-flow-audio.md](input-flow-audio.md) (§4, §5.3).

### 12.2 `InvertWave` (7494)

This is a 100-frame shock-ring effect, not a screen transition. Each tick it advances `speed` frames (default 3, so the effect
lasts about 33 ticks), and it removes itself on frame 100 (`DefineSprite_7494_InvertWave/frame_1/DoAction.as:1-14`,
`frame_100/DoAction.as:1-3`). It is attached into `Course.FrontGFX` by glass `BreakableBox`es
(`DefineSprite_2834_BreakableBox/frame_4/DoAction.as:21`) and, with `speed:1`, by the C-12 Toad
(`DefineSprite_3221_C-12BackGFX/frame_1/PlaceObject2_2543_84/CLIPACTIONRECORD onClipEvent(load).as:129,136`).

## 13. Pointer trail, `redX` and root holder 7447

* `trail` (31): a 6-frame streak that the Wii-mode `Pointer` attaches; it removes itself at frame 6
  (`DefineSprite_31_trail/frame_6/DoAction.as:1`; attach at `DefineSprite_33_Pointer/frame_1/DoAction.as:31`).
  It can only be reached in Wii mode ([input-flow-audio.md §2.1](input-flow-audio.md)).
* `redX` (47): a 2-frame export that removes itself at frame 2 (`DefineSprite_47_redX/frame_2/DoAction.as:1`).
  No script refers to `redX` (`grep -rn redX src/as`), so it is an orphan.
* 7447: placed on root frame 2 at depth 6534 and removed on frame 3. Frame 1 is `stop()`
  (`DefineSprite_7447/frame_1/DoAction.as:1`). Frame 2 holds 161 `StartSound` tags (sounds 7288–7446 and
  2099) that never play. It is a sound holder that forces those sounds into the export (hypothesis).

## 14. Menu leftovers (title / file select / options / credits)

These are unnamed children of the frame-9 menu sprite 9536 whose scripts no other note covers. The menu itself is in
[boot-save-menus.md §8](boot-save-menus.md).

| Sprite | Parent | Behaviour | Evidence |
|---|---|---|---|
| 2144 `yes` | MenuRedTrans 2152 ("delete file?") | **Runs away from the cursor**: each frame it is pushed by `200/dist` away from the mouse (distance at least 15) and away from `no` (distance at least 3). The push is halved while hovered. It is clamped to the stage and scales to 125% on hover. A click on frame 10 calls `_parent.YesF()` | `DefineSprite_2144/frame_1/DoAction.as:1-71` |
| 2147 `no` | 2152 | drifts **toward** the cursor at `dist/350` px per frame; a click on frame 10 calls `_parent.NoF()` | `DefineSprite_2147/frame_1/DoAction.as:1-49` |
| 9396 | slot overlay `em` 9404 | two-digit star count of slot `file`: tens digit in `t` (frame 11 = blank), ones digit in `o` | `DefineSprite_9396/frame_1/DoAction.as:1-11` |
| 9397 | 9404 | same for the slot's star coins | `DefineSprite_9397/frame_1/DoAction.as:1-11` |
| 9402 | 9404 | Bowser-key icon: frame `2 + number of BowserKey1..3` | `DefineSprite_9402/frame_1/DoAction.as:1-11` |
| 9421 | Play button 9422 | frame 1 if the highlighted slot has 0 stars, frame 2 if it has any (read as "new game" vs "continue"; hypothesis) | `DefineSprite_9421/frame_1/DoAction.as:1-11` |
| 9506 / 9509 / 9512 / 9515 | quality chooser 9516 (Options) | buttons for LOW / MEDIUM / HIGH / BEST. Hover publishes `_parent.qual` (the preview) and scales to `scaly + 25`; the committed `_parent.realqual` grows to 125% and shows frame 2; a click pops the button to 175% | `DefineSprite_9506/frame_1/DoAction.as:1-48` (others differ only in `qual`, line 2) |
| 9525 ×2 | credits text panel 9526 (in the Credits page 9527) | scroll arrows like 694, ±8 px per step on `_parent.num`. 9526 eases `txt._y` toward `num` (÷2) | `DefineSprite_9525/frame_1/DoAction.as:1-71`, `DefineSprite_9526/frame_1/DoAction.as` |
| 9542, 9544 | course-select star counter 9546 (root frame 11) | drifting clouds: random size and speed, move left, and re-enter at x 500–900 | `DefineSprite_9542/frame_1/DoAction.as:1-22`, `DefineSprite_9544/frame_1/DoAction.as:1-17` |

---------------------------------------------------------------------------

## 15. Open questions

1. **Bubble bug (§5).** Does sprite 142 really never show bubbles? This depends on SWF 8 case
   sensitivity of `_root.WaterPercent` versus `Waterpercent`; it has not been checked in a player.
2. **`Stats.Pause` (§2).** Was the pause clip once named `Pause`? The two prompts still try to reset it.
   The same applies to `animation` in sprite 94.
3. **Mini-course star coins.** The pause star map and the level data use StarCoin 43–51 for M1–M3, but
   `MiniCourseSelect` counts 50–58 (`frame_12/DoAction.as:9`). That looks like an off-by-seven bug in the course-select
   count. [boot-save-menus.md §4.2](boot-save-menus.md) records the 50–58 range without flagging it.
4. **822 placement.** Is the "fps: …" text visible in the shipped game, and was it meant to be? The
   field sits at the bottom-left corner. Its font size and colour were not decoded.
5. **`AreaTextClip` `frame` argument.** It selects one of 60 identical frames. Did the frames once hold
   per-course banner styles?
6. **Static `DefineText` labels** (251 in 266, 267 in 639, 647 in 820) sit off-stage on the stop frame. The text
   was not decoded; reading them as authoring labels is a guess.
7. **818 lock condition** `Star[41] == false && BowserKey1 == true`: which story state does it
   guard? The guess in §8.2 needs checking against the Bowser-1 / Mushroom Kingdom 2 scripts.
8. **Root-frame-2 instances.** `StarcoinMessage` placed on root frame 2 installs an `onEnterFrame` that
   writes `PauseGame = true`. It is removed on frame 3. Does that handler fire once before removal? If so, it is harmless,
   because frame 7 resets `PauseGame` ([boot-save-menus.md §6](boot-save-menus.md)).

## 16. Proposed names

`char_id | name | evidence`

* `85 | HUDScreenFilter | instance screenfilter in 825; DefineSprite_85/frame_1/DoAction.as shows black shape 84 only while _alpha > 0; levels write Stats.screenfilter._alpha`
* `114 | HUDHealthBreathMeter | labels water/hurtwater/both/hpaway/wateraway; DefineSprite_114/frame_1/DoAction.as polls CharHP/WaterHP`
* `111 | HUDHealthPie | 9 frames = CharHP 0..8; DefineSprite_111/frame_1/DoAction.as:1-13`
* `113 | HUDBreathPie | 9 frames = WaterHP 0..8; DefineSprite_113/frame_1/DoAction.as:1-13`
* `94 | HUDHPCoinRing | frame hpcoincount+1, 6 at full HP; DefineSprite_94/frame_1/DoAction.as:3-8`
* `160 | HUDFluddMeter | DefineSprite_160/frame_1/DoAction.as: tank cl from Waterpercent, powernum, hides when Fluddpow == ""`
* `127 | HUDNozzleIcon | labels H/R/T; gotoAndStop(_root.Fluddpow), DefineSprite_127/frame_1/DoAction.as:8-15`
* `149 | HUDFluddTankWater | instance cl in 160, 500 frames indexed by Waterpercent*5`
* `135 | HUDFluddTankWave | 400-frame loop with a random start, two copies in 149`
* `142 | HUDFluddTankBubble | rising/fading bubble keyed to WaterPercent; DefineSprite_142/frame_2/DoAction.as`
* `141 | HUDFluddBubbleShape | gotoAndStop(random(3)+1) inside 142`
* `153 | HUDPressureGauge | 101 frames = powernum; DefineSprite_153/frame_1/DoAction.as:3`
* `159 | HUDWaterPercentText | text _parent.percentnum, shadowed variant at BGquality LOW`
* `180 | HUDQualityWidget | holds mm (169) and chooser 179 at the bottom-left of 825`
* `169 | HUDQualityIndicator | instance mm; frames = qnum+1 from _root._quality`
* `164 | HUDQualityTab | instance clip in 169; 22-frame fold-out stepped by 179 CloseFunction`
* `179 | HUDQualityChooser | q0..q3 set _root._quality = QualityArray[i]; DefineSprite_179/frame_1/DoAction.as:40-53`
* `186 | ToadMessageBox | instance tm; types _root.ToadMessage (also proposed in level-objects.md)`
* `184 | TextBoxZPrompt | instance bz in 186 and 646; alpha raised when the text is complete`
* `243 | HUDRedSilverCounter | frames from RedCoins/SilverStars (also proposed in level-objects.md)`
* `250 | HUDLivesCounter | _root.CharLives fields; hidden when TotalStars == 0`
* `266 | HUDMessageBox | instance Message; field mtext; PlayMessage/StopMessage go to frames 1/7`
* `263 | ContinuePrompt | blinking loop 80-135 at the bottom of Message and PictureClip pages`
* `639 | HUDPictureBox | instance Picture; zooms PictureClip 10%→100%; picturenum`
* `418 | PicturePlayerVariant | goomba page: frame 1 Mario / 2 Luigi by CurrentPlayer`
* `614 | PictureBreakBoxArt | breakbox page; frame 2 when _parent.mini`
* `637 | PictureSilverStarsLeft | frame 6-SilverStars (12- when mini)`
* `573 | HeatShimmer | sin-scaled _yscale; on the PictureClip metal page and many lava FrontGFX`
* `646 | CinemaMessageBox | "cinema message box" in bosses-cutscenes.md; inside Stats at (246,259)`
* `820 | PauseMenuSlider | P toggles; slides 819 in over frames 2-15; DefineSprite_820/frame_1/DoAction.as`
* `819 | PauseMenu | labels default/starmap/fludd/options/exit/refresh; Trans()`
* `686 | PausePageFader | instance trans; frame 7 → refresh, frame 8 → _parent.fr`
* `660 | PauseStarMapButton | Trans("starmap")`
* `652 | PauseFluddButton | Trans("fludd")`
* `656 | PauseOptionsButton | Trans("options")`
* `666 | PauseExitButton | Trans("exit")`
* `691 | PauseBackButton | Trans("default")`
* `694 | PauseScrollArrow | scrolls sm._y ±4; second copy rotated 180`
* `699 | StarMapStarsTabButton | active on sm frame 2, click → sm frame 3`
* `703 | StarMapCoinsTabButton | active on sm frame 3, click → sm frame 2`
* `762 | PauseStarMap | instance sm; stars page, star-coin page, RecordCoin column`
* `711 | StarMapStarIcon | frame from Star[_name], shine; CheatStarToggle click`
* `760 | StarMapStarCoinIcon | frame from StarCoin[_name]; CheatStarToggle click`
* `714 | StarMapRowCourse1 | st = 1, 5 stars`
* `717 | StarMapRowCourse2 | st = 6`
* `720 | StarMapRowCourse3 | st = 11`
* `723 | StarMapRowCourse4 | st = 16`
* `726 | StarMapRowCourse5 | st = 21`
* `729 | StarMapRowCourse6 | st = 26`
* `732 | StarMapRowCourse7 | st = 31`
* `735 | StarMapRowMini1 | st = 55, 3 stars`
* `738 | StarMapRowMini2 | st = 58`
* `741 | StarMapRowMini3 | st = 61`
* `769 | PauseNozzleTurboButton | sets Fluddpow "T"`
* `772 | PauseNozzleRocketButton | sets Fluddpow "R"`
* `774 | PauseNozzleHoverButton | sets Fluddpow "H"`
* `782 | PauseNozzleNoneButton | sets Fluddpow ""`
* `813 | PauseExitToTitleButton | Blackout → ReturnToTitle`
* `818 | PauseExitCourseButton | Blackout → LastItemGot "Exit", ReturnToCastle`
* `822 | FPSCounterAutoQuality | frtxt "fps: …"; adjusts _quality when AutoQuality`
* `7514 | HighscoreCoinTally | counts TotalCoins, "New Highscore!", label nohighscore`
* `7524 | PromptButtonBG | random-start morph loop under each prompt button`
* `7529 | PromptSaveButton | _name "1", calls _parent.SAVE()`
* `7532 | PromptNoSaveButton | _name "2", calls _parent.NOSAVE()`
* `7535 | PromptSaveQuitButton | _name "3", calls _parent.SAVEXIT()`
* `7543 | AreaTextFader | fades AreaTextClip bg in/out and removes the banner at frame 95`
* `2144 | DeleteYesButton | instance yes in MenuRedTrans; flees the cursor; YesF()`
* `2147 | DeleteNoButton | instance no in MenuRedTrans; follows the cursor; NoF()`
* `9396 | FileSlotStarDigits | t/o digits of File<X>TotalStars`
* `9397 | FileSlotStarCoinDigits | t/o digits of File<X>TotalStarCoins`
* `9402 | FileSlotBowserKeys | frame 2 + number of BowserKey1..3`
* `9421 | FilePlayNewOrContinue | frame 1 at 0 stars, 2 otherwise (hypothesis)`
* `9506 | QualityButtonLow | qual "LOW" in 9516`
* `9509 | QualityButtonMedium | qual "MEDIUM"`
* `9512 | QualityButtonHigh | qual "HIGH"`
* `9515 | QualityButtonBest | qual "BEST"`
* `9525 | CreditsScrollArrow | scrolls _parent.num ±8`
* `9526 | CreditsScrollText | eases txt._y toward num`
* `9542 | MenuCloudLarge | drifting cloud in 9546`
* `9544 | MenuCloudSmall | drifting cloud in 9546`
* `7447 | SoundExportHolder | root frame 2; stop() before 161 StartSound tags`
