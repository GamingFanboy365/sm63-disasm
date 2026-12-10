# Level objects and collectibles

Scope: the non-enemy object sprites that hand-made courses place on their `*BackGFX` /
`*FrontGFX` timelines: coins and other collectibles, boxes, switches, doors and warps,
launchers, moving/tilting platforms, water surfaces, signs, the Toad NPC and the invisible
trigger boxes. Enemies, caps, Thwomp, Flame Tower and Pendulum are in
[enemies-objects.md](enemies-objects.md). This note links to, and does not repeat:

* coordinate conventions, the `*Code` frame layout, `MarioHit`, `EnemyHurtBox`, coin slots of
  enemies: [enemies-objects.md §1](enemies-objects.md#1-common-object-pattern)
* Mario's states (`attackFrame` values such as `Door`, `Sign`, `Talk`, `SlingStar`, `Star`),
  hitbox children, FLUDD resources and nozzle boxes: [player.md](player.md) (§6.15, §7.1, §8)
* course ids, `DoorTrasition` door table, `StartClip` respawn marker, camera, `PlayMessage`:
  [input-flow-audio.md](input-flow-audio.md) (§3.1, §3.3, §4, §5.3)
* Level Designer item ids that spawn these sprites: [level-designer.md §3.1](level-designer.md#31-table)
* save arrays `Star`, `StarCoin`, `DoorOpenedArray`, `FluddArray`, `coindata*`, `Restartcoins`:
  [boot-save-menus.md §4](boot-save-menus.md#4-save-system-framе_2doactionas)

All paths are relative to `src/as/` unless they start with `src/`, `data/` or `docs/`. "Display
list" facts (which child sits at which depth/frame, instance names) come from the SWF tag
stream (parsed with the `tools/levelobjects.py` / `tools/swfindex.py` readers), not from `.as`
files. Parameter statistics come from `data/level_objects.csv` (5 271 scripted placements);
"timeline placements" counts include unscripted instances and were counted from the SWF tag
stream. The game runs at 32 fps; every timer below counts frames.

---------------------------------------------------------------------------

## 1. Shared patterns

### 1.1 Parameters and frame layout

* **Defaults.** An object's first script frame assigns a default to each parameter only when
  it is `undefined` (`if(x == undefined) x = …`). Levels override them in the placement's
  `onClipEvent(load)`; the Level Designer passes them in the `attachMovie` init object
  (`frame_5/DoAction.as:1585-2001`). Many level handlers also contain code, not just
  assignments (lock conditions, `Switchfunction`, `doorlockfunction`, Toad dialogue functions).
* **Delayed start.** Most objects put the defaults on frame 1 and the per-frame loop on frame 2
  or 3 (`stop(); onEnterFrame = …`), like the enemies (enemies-objects §1.1). Platform objects
  do everything on the frame that holds their `stop()`.
* **Hook functions.** Objects call a function that only the placement defines:
  `Switchfunction` (SwitchClip), `doorlockfunction` (locked doors), `readingfunction` /
  `completefunction` (CodedSign), `enterframe` (MovingGreenPlatform), `M<n>Sta/End/F`, `OEF`,
  `OEF2` (ToadNPC). Calling an undefined function is a no-op in AVM1.

### 1.2 Hit boxes and what is tested on Mario

The `box`, `box2`… children of almost every object in this note are instances of the invisible
1-frame sprite **#864 TriggerBox** (display list; e.g. `MainDoorClip` frame 2 depth 8 `box`,
`BreakableBox` frame 3 `box`..`box4`, `CannonClip` frame 3, `SlingStarBackGFX` frame 3,
`SwitchClip` frame 3, `StarCoin` frame 1, `ShineSpriteClip` frame 1). The object hides it with a
child `onClipEvent(load){ _visible = false; }` (for example
`DefineSprite_1011_CodedSign/frame_1/PlaceObject2_864_1/CLIPACTIONRECORD onClipEvent(load).as:2`).
Mario-side targets used:

| Target | Used by |
|---|---|
| `Char.charClip.body` | coins, BlueCoin, Red/Silver (`box` child), bottles, ToadNPC, TriggerBox zones, CameraOffsetTrigger, SlingStar, BreakableBox side/dash boxes, key pickups |
| `Char.charClip.feet` | SwitchClip (stomp), CannonClip, BreakableBox ground-pound box, GoldBill stomp |
| `Char.charClip.feet2` | doors, CodedSign (Mario standing in front) |
| point `(Char._x, Char._y-15)` (stage coords) | GoldCoin/BlueCoin, bottles, ToadNPC, key pickups (OR'd with `body`) |
| point `(Char._x, Char._y-20)` | StarCoin, ShineSpriteClip (only this point) |
| point `(Char._x, Char._y [+ platform dy + 3/4])` | every platform proxy (shape-flag `hitTest` for RotatingBlockPlat, RotatingTriangle, TippingLog, FlippingPL, WaterPLclip, #5190, #2427; bounding-box, shape-flag `false`, for the three green platforms, FallingLog and #5405; #4622 uses both) |
| `Char.charClip.water`, `.frame.water` | GoldBill and BreakableBox (FLUDD / spin) |

Level coordinates are converted to stage coordinates with `x*coursescale/100 + Course._x` (same
as the enemies, enemies-objects §1.3).

### 1.3 Collision proxies ("ground" clips)

Solid or jump-through objects do not collide by themselves. On init they attach an invisible
"ground" symbol into a collision layer (`Course.Platforms` = solid, `Course.BPlatforms` =
jump-through, `Course.Ice` = slippery; layer table in input-flow-audio §3.1) and copy their own
position/rotation into it every frame. Mario's normal terrain probes then find the proxy. To
carry Mario, the object itself tests the proxy against a point just under Mario's feet and adds
its own per-frame displacement to `Char._x/_y`:

* `landedon` (on the proxy) is set while carried. On the first carried frame the object's
  velocity is subtracted from Mario's `xspeed` (`-v/2` or `-v`); when Mario leaves, the
  platform velocity is added to his speed (momentum hand-off). Example:
  `DefineSprite_977_MovingGreenPlatform/frame_2/DoAction.as:145-169`.
* `tellTarget(proxy){…}` blocks read the object's own variables through `this.` and the
  proxy's properties unqualified (`_X`, `_rotation`, `hitTest`).

| Object | Proxy symbol | Layer |
|---|---|---|
| GreenCirclePlatform, MovingGreenPlatform, TouchMovingGreenPlatform | `GreenPLcode` (2128; `_xscale` 100/150/200 for scale 1/2/3, `DefineSprite_2128_GreenPLcode/frame_1/DoAction.as:1-12`) | BPlatforms |
| RotatingBlockPlat | `Rotating Block Plat Code` (7558) | Platforms |
| RotatingTriangle | `Rotating Triangle Code` (83) + `Rotating Triangle Ice` (81) | Platforms + Ice |
| TippingLog | `LogPL` | BPlatforms |
| FlippingPL | `FlippingPLGround` | Platforms |
| WaterPLclip | `WaterPLGround` (3103) | BPlatforms |
| FallingLog | `FallinglogCode` (57) | BPlatforms |
| FallingBlockSpawner (#5190) | `FallingblockCode` (79) | Platforms |
| #4622 (sinking lava platform) | `SinkingLavaGround` (4621) | Platforms |
| #5405 (dipping triangle) | `TriangleDippingPLGround` (5404) | Platforms |
| #2427 (swinging ship) | `SwingingShipGround` | BPlatforms |
| BreakableBox | `OrangeBlockPL` (2833) | Platforms |

### 1.4 The shared "moving platform" motion block

MovingGreenPlatform, TouchMovingGreenPlatform, RotatingBlockPlat and RotatingTriangle share one
motion model (`DefineSprite_977_MovingGreenPlatform/frame_2/DoAction.as:79-142`):

```
distancecountX = speedX + Xoffstart            (same for Y)
each frame:  if (++distancecountX >= distanceX) { distancecountX = 0; flip DirectionX }
             currentspeedX += accelX (Right) / -= accelX (Left), clamped to ±speedX
             _X += currentspeedX                (same for Y with Up/Down; Up = negative)
```

So the platform accelerates toward its current direction and turns around every `distanceX`
frames (a time, not a distance). `Xoffstart`/`Yoffstart` shift the phase. With `accel = 0` or
`speed = 0` that axis does not move. All four sprites also pre-offset the start position by
`speed` with a typo'd test, `if(DirectionY == "Right") _X -= speedX; else _X += speedX`
(`…977_MovingGreenPlatform/frame_2/DoAction.as:54-61`, `…3089_RotatingBlockPlat/frame_1/DoAction.as:50-57`,
`…5156_RotatingTriangle/frame_1/DoAction.as:50-57`), so X is always shifted by `+speedX`.

### 1.5 Coin slots and persistence

GoldCoin, BlueCoin, RedCoin, SilverStar and BreakableBox (and some level handlers) use the same
slot scheme as coin-dropping enemies (enemies-objects §1.6): on init
`_root.Course.coincountnum` is set to 0 (first object) or incremented, the object stores it as
`coinnum`, and if `_root["coindata"+playingcourse][coinnum] == 1` the object starts collected
(`DefineSprite_988_GoldCoin/frame_1/DoAction.as:14-30`). `Course` is rebuilt by every
`StartChar`, so numbering restarts for each area; the arrays are cleared by `Restartcoins()`
(`frame_2/DoAction.as:572-700`), which also zeroes `coincount`, `Coins`, `RedCoins`,
`SilverStars` (`:685-689`). Because the first object gets index 0, the `""` pad in
`coindata[0]` is overwritten when that object is collected (harmless).

Summary of what each object writes:

| Object | `_root` state written |
|---|---|
| GoldCoin | `coincount`, `Coins`, `hpcoincount` +1; `WaterHP` +1 (max 8); `coindata[coinnum]=1` |
| BlueCoin | `coincount`, `Coins` +5; `hpcoincount` +15; `WaterHP = 8`; `Power` +50 (max 100); `coindata` |
| RedCoin | `RedCoins` +1; `coincount`, `Coins` +2; `hpcoincount` +5; `WaterHP` +2; `coindata` |
| SilverStar | `SilverStars` +1; `WaterHP` +3; `coindata` |
| StarCoin | `StarCoin[StarCoinNum] = true`, `CalculateStarCoins()`, optional `SaveFile()` |
| ShineSpriteClip | `Star[starnum] = true`, `LastItemGot`, `newstar`, `lastPlayinglevel`, `lastStarnamenum`; clears power-ups |
| Key pickups | `_root[key] = true` (`lvl4key*`, `lvl8key*`), `BowserKey1/2` |
| Nozzle boxes | `FluddArray[Playinglevel][1..3] = true`, `SaveFluddH/R/T = true` |
| Water bottles | `WaterAmount` +5000 / +1500 |
| Locked doors | `DoorOpenedArray[dooropenarray] = true` |
| BreakableBox | `coindata[coinnum] = 1`; spawns bouncing GoldCoins |
| Level switch handlers | level flags such as `lvl4GreenSwitch`, `lvl4YellowSwitch`, `C8Switch`, `M2-1WaterLevel` |

`hpcoincount` turns into HP (every 5 → +1 HP) and `coincount` into lives (every 100) in
`CharCode` (input-flow-audio §4, `frame_3/DoAction.as:244-256`). `WaterHP` is the breath meter
(player.md §3.2). Only StarCoin (via its message box) and `SaveFile` callers write the
SharedObject; `Star[]` is saved later by the star-get flow (boot-save-menus §4.4).

### 1.6 Pause and activation

Loops test `_root.PauseGame == false` (menu pause, StarCoin message) and usually
`_root.playpause == false` (cutscenes, signs, dialogue). Most collectibles and boxes only run
or show while within 600 px of the camera (`|currentCamX - x| < 600 && |currentCamY - y| < 600`,
e.g. `DefineSprite_988_GoldCoin/frame_3/DoAction.as:7`); BulletBillLauncher uses 1000,
GreenCirclePlatform `600 + 2*distance`, FallingLog 600 then 200 for the trigger.

---------------------------------------------------------------------------

## 2. Collectibles

### 2.1 GoldCoin (988)

Scripts: `DefineSprite_988_GoldCoin/frame_1/DoAction.as` (init, slot),
`frame_1/DoAction_2.as` (`bouncefunction`), `frame_3/DoAction.as` (loop),
`frame_4/DoAction.as` (collect), `frame_18/DoAction.as` (label `end`). 4 624 timeline
placements in 98 sprites, none with scripts; also spawned by BreakableBox, enemies
(enemies-objects §1.6) and the Level Designer (item 2).

* **Parameters.** `bounce` (default `false`; `true` for spawned coins), `xspeed` (default
  `random*4-2`), `yspeed` (default `-7`) (`frame_1/DoAction.as:1-42`). A placed coin takes a
  slot (§1.5); a bouncing coin does not and is never saved.
* **Bouncing coin** (`frame_1/DoAction_2.as:4-75`): gravity `_root.gravity`, ×0.97 when
  falling; in water gravity/3 and ×0.95 damping; speeds clamped to ±8 (y) / ±7 (x); bounces off
  Platforms/BPlatforms at feet (`y+8`) with `groundFriction(-yspeed,0.5,1.2)`, off walls at
  `x±7` with `-0.6×xspeed`; push-out loops. It cannot be collected for the first 12 frames
  (`hitcoin`), flickers (`_alpha = random(100)`) after 288 frames and removes itself after 384
  (12 s) (`:58-74`).
* **Collect** (`frame_3/DoAction.as:17-37`): `hitTest(charClip.body)` or the point
  `(Char._x, Char._y-15)`, and `hitcoin`. Effects in §1.5; also `Char.fallcount = 0`. Frame 4
  plays `CoinJingle` only if `_root.lastcoinsound <= 0` and then sets it to 4 (throttle,
  decremented in `CharCode`), and writes `coindata` for non-bouncing coins
  (`frame_4/DoAction.as:1-12`). Frame 18 stops and removes bouncing coins (`frame_18/DoAction.as:1-6`).

### 2.2 BlueCoin (3521)

Same five scripts as GoldCoin (`DefineSprite_3521_BlueCoin/…`); `frame_1/*` and `frame_18`
are byte-identical. Differences: the visibility window has no `|| bounce` exception
(`frame_3/DoAction.as:7`), so a bouncing blue coin freezes when off-screen; reward is 5 coins,
15 HP-coins, full breath and +50 `Power` (`frame_3/DoAction.as:19-24`); and the jingle is not
throttled (`frame_4/DoAction.as:1-4`). Like GoldCoin, frame 4 writes `coindata[coinnum] = 1`
for non-bouncing coins (`frame_4/DoAction.as:5-8`), so placed blue coins stay collected.
103 timeline placements; bosses spawn `bounce:true` blue coins
(`DefineSprite_5643/frame_21/DoAction.as:16`, `DefineSprite_6708/frame_14/DoAction.as:85`,
`DefineSprite_6732/frame_22/DoAction.as:1`, `DefineSprite_6776/frame_143/DoAction.as:62`).

### 2.3 RedCoin (3607)

Scripts: `DefineSprite_3607_RedCoin/frame_1/DoAction.as` (slot), `frame_3` (loop),
`frame_4` (jingle + `coindata`), `frame_5` (second jingle), `frame_49` (`end`), and
`frame_1/PlaceObject2_275_4/CLIPACTIONRECORD onClipEvent(enterFrame).as` (sparkle child,
`_rotation += 2`). 128 timeline placements in 36 sprites; LD item 3.

* Collect: `box.hitTest(charClip.body)` inside the 600 window; writes `coindata` at once, then
  `RedCoins++`, `WaterHP += 2`, `hpcoincount += 5`, `coincount += 2`, `Coins += 2`, and shows
  `cointext = RedCoins` (`frame_3/DoAction.as:7-29`).
* Reward hook: 13 level ShineSpriteClip handlers reveal the shine when `_root.RedCoins >= 8`
  (e.g. `DefineSprite_3609_1-1BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_595/CLIPACTIONRECORD onClipEvent(enterFrame).as:3`),
  see §2.6. In the LD the target is `LDRedCoin`, the number of red coins placed.
* HUD: sprite 243 in `Stats Clip` picks frame 1–4 from whether `RedCoins` / `SilverStars` are
  above 0 (`DefineSprite_243/frame_1/DoAction.as:1-17`).

### 2.4 SilverStar (3669)

Scripts: `DefineSprite_3669_SilverStar/frame_1/DoAction.as` (slot), `frame_3` (loop),
`frame_4` (sound `ItemAppears` + `coindata`), `frame_49` (`end`). Same as RedCoin except the
reward: `SilverStars++`, `WaterHP += 3`, no coins (`frame_3/DoAction.as:7-14`). 40 timeline
placements in 9 sprites; the five scripted ones (course 5-2) ride a rotating wheel: their level
handler re-computes `_X/_Y` from `Course.Platforms.Wheel._rotation` every frame
(`DefineSprite_4717_5-2BackGFX/frame_1/PlaceObject2_3669_SilverStar_46/CLIPACTIONRECORD onClipEvent(enterFrame).as:2-8`).
Shines gated on silver stars use `_root.SilverStars >= 5` (§2.6).

### 2.5 StarCoin (#2841) and StarcoinMessage (7555)

Scripts: `DefineSprite_2841/frame_1/DoAction.as`, `frame_47/DoAction.as` (label `End`),
`frame_1/PlaceObject2_864_3/… onClipEvent(enterFrame).as` (`box` hidden every frame),
`frame_1/PlaceObject2_275_5/… onClipEvent(enterFrame).as` (sparkle, `_rotation += 2`).

* **Parameter** `StarCoinNum` (no default). Levels place exactly 64 star coins with
  `StarCoinNum` = 1..64, each value once (`data/level_objects.csv`).
* **Init.** If `_root.StarCoin[StarCoinNum] == false` the coin waits on frame 1; otherwise it
  shows frame 2 (collected look) (`frame_1/DoAction.as:1-38`). Note the test is `== false`: an
  `undefined` entry also shows as collected.
* **Collect** (`:7-30`), after 3 frames and unless `_root.CreditsQuiet`: `box` hit-tests the
  point `(Char._x, Char._y-20)`, `CharHP >= 0`, and Mario is not in `Faint`/`Respawn`/`Drown`.
  Then `StarCoin[StarCoinNum] = true`, `_root.CalculateStarCoins()`, attach
  `StarcoinMessage` at (225,150) on `_root`, `PauseGame = true`, play the collect animation;
  frame 47 returns to frame 2.
* **StarcoinMessage** (`DefineSprite_7555_StarcoinMessage/frame_1/DoAction.as`, `frame_20/DoAction.as`):
  the text `mess` depends on `_root.TotalStarCoins` (`:1-61`). Milestones announced: 1 (first),
  5 (Level Designer unlocked), 10 (Grass tileset), 13 (Cave), 16 (prize), 21 (Snow), 25
  (Volcano), 28 (Desert), 32 (prize), 38 (Castle tileset), 43 (Other tileset), 48 (third prize),
  55, 63, 64 (final prize); otherwise "You have collected N Star Coins.". The box keeps
  `PauseGame = true` and the HUD pause clip on frame 1 (`:126-158`), stops at frame 20 and
  offers two buttons, sprites 7529 (`SAVE`) and 7532 (`NOSAVE`) (shared with SaveMessage and
  HighscoresScreen; highlighted by arrows/mouse, confirmed with Z/X/Space or a click,
  `DefineSprite_7529/frame_1/DoAction.as:37-60`). `SAVE` calls `_root.SaveFile()`; both fade
  out over 10 frames, play `ItemAppears`, set `PauseGame = false` and remove the box
  (`:62-98`). Choosing "no" leaves the star coin only in the live `_root.StarCoin` array.
  The unlock thresholds themselves are checked elsewhere (`MaxStarCoins`, boot-save-menus §4.5;
  locked doors §4.5 below).

### 2.6 ShineSpriteClip (1002) and its appear animation (#1001)

Scripts: `DefineSprite_1002_ShineSpriteClip/frame_1/DoAction.as`, `frame_3/DoAction.as`
(label `Invis`), `frame_4/DoAction.as` (label `Gone`), three sparkle children
(`frame_1/PlaceObject2_275_1`, `frame_1/PlaceObject2_275_3`: `_rotation += 1`;
`frame_2/PlaceObject2_275_1`: `+= 1.5`). Child `star` on frame 3 is sprite 1001.

* **Parameters**: `starnum` (index into `_root.Star`; levels use 1..64, all except 36, with 1
  and 2 also used by the test course `Level1`), `invis` (default `false`; 31 placements set
  `true`), `alternateoldframe` (2 placements), `LevelDesigner` (LD only), `timecount` (counter
  used by level handlers).
* **Visible shine** (`frame_1/DoAction.as:22-71`): every frame it shows frame 1 (new) or frame
  2 (already collected; or frame 1 at 50 % alpha with `alternateoldframe`). Collected when
  `box` hit-tests `(Char._x, Char._y-20)`. Outside the LD: if `Star[starnum]` was false it
  becomes true and `LastItemGot = "gotStar"`, else `"oldStar"`; `newstar = true`,
  `lastPlayinglevel = Playinglevel`, `lastStarnamenum = starnum`. Always: `Invincible`,
  `Metal`, `Invisible` cleared, `PowerTimer = 0`, Mario put into `attackFrame = "Star"`, his
  `xspeed = 0`, `yspeed /= 2`, and he is moved onto the shine (`y + 20*coursescale/100`); the
  clip goes to `Gone`. What follows (star dance, `ReturnToCastle`) is the player's `Star`
  state (player.md §6.15, input-flow-audio §5.4).
* **Hidden shine** (`invis == true` → frame 3 `Invis`): frame 3's loop plays `star` (sprite
  1001) once `invis` becomes false and Mario is not in a locked state
  (`frame_3/DoAction.as:4-7`). Sprite 1001 is the "a shine appears" cutscene: frame 2 stops
  the BGM, saves Mario's speed and sets `playpause = true` with the camera on the shine; frame
  30 plays `StarAppear` and spawns `ChargeLight` rays; frame 127 restarts the course song;
  frame 140 clears `playpause`; frame 141 restores Mario's speed; frame 150/160 return the
  parent to frame 1 (`DefineSprite_1001/frame_2/DoAction.as`, `frame_30`, `frame_89`,
  `frame_107`, `frame_127`, `frame_140`, `frame_141`, `frame_150`, `frame_160`).
* **Who reveals it.** Level `onClipEvent(enterFrame)` handlers set `invis = false`, normally
  after `timecount > 12`. Conditions found in the 31 handlers: `RedCoins >= 8` (15),
  `SilverStars >= 5` (8), King Bob-omb / King Boo defeated (`kingBombdefeated`,
  `kingBoodefeated`), a named Bully's `deadcount` (2-4, 5-8, 9-08), `L5VolStar` (5-4), or just
  a delay (9-07). Many of them also write `coindata[coinnum] = 1`, but the shine never sets
  `coinnum`, so this writes the key `"undefined"` (no effect found).
* **Level Designer**: with `LevelDesigner:true` the shine starts hidden when the level has red
  coins or silver stars, and appears when `RedCoins >= LDRedCoin` or `SilverStars >=
  LDSilverStar` (each non-zero) after 12 frames; it does not touch `Star[]`
  (`frame_1/DoAction.as:6-21`, `frame_3/DoAction.as:8-20`).

> **Correction (from `docs/levels/notes/instance-scripts.md`):** 23 placed shines do set `coinnum` through
> their instance scripts; their `coindata = 1` write records that the shine was *revealed*, not collected.

### 2.7 Key pickups (#4426, #5377; #2938)

Three near-identical sprites with one script each plus a hidden `box` and two sparkles
(`frame_1/PlaceObject2_864_6`, `PlaceObject2_275_2`, `PlaceObject2_275_4`). Parameter `key`
(the `_root` flag name). Collected after 3 frames when Mario is on the ground and `box` hits
`charClip.body` or `(Char._x, Char._y-15)`. If the flag was not yet set Mario enters
`attackFrame = "Item"` (or `"Key"`) and `heldItemObtained = key` (the held-item graphic,
`DefineSprite_1646/frame_1/DoAction.as:1`).

* **#4426** (`DefineSprite_4426/frame_1/DoAction.as`): placed in 4-5 (`lvl4keyA`) and 4-7
  (`lvl4keyB`); messages "You got Boo's Key to the Staircase" / "…to the West Tower (a.k.a.
  The Cable Room)"; sets `_root[key] = true`. Used by doors in 4-2 (`openwithkey`, below).
* **#5377** (`DefineSprite_5377/frame_1/DoAction.as`): placed in 8-3..8-6 with `lvl8keyA..D`
  (frame labels of the same names select the graphic, `gotoAndStop(key)`); the message counts
  the keys already held ("You have 2 Bowser Keys! The Cannon is now unlocked!"); sets
  `_root[key] = true`. The 8-2 cannon opens with ≥ 2 of these keys (§5.1).
* **#2938** (`DefineSprite_2938/frame_1/DoAction.as`): `BowserKeyA/B` → `BowserKey1/2` and
  `LastItemGot`; documented in [bosses-cutscenes.md](bosses-cutscenes.md) (Bowser fights).

### 2.8 FLUDD nozzle boxes and water bottles

Nozzle boxes `HoverFluddBox` (997), `RocketNozzleBox` (2344), `TurboNozzleBox` (2338) are
described in player.md §7.1. Facts from their scripts: the box breaks when its `box` contains
the point `(Char._x, Char._y)` with `yspeed > 0` (landing on it), bouncing Mario with `yspeed =
-6` (`DefineSprite_997_HoverFluddBox/frame_1/PlaceObject2_864_5/… onClipEvent(enterFrame).as:2-6`);
it sets `FluddArray[Playinglevel][1|2|3]` and `SaveFluddH|R|T`, attaches the nozzle item and
plays `Nozzle Box Break` (`frame_2/DoAction.as:1-7`), and rebuilds itself 300 frames later
(`DefineSprite_997_HoverFluddBox/frame_12/DoAction.as`, `DefineSprite_2344_RocketNozzleBox/frame_11/DoAction.as`).
Rocket and Turbo boxes only exist (else 50 % alpha, label `gone`) when `BowserKey1`,
`CheatCastleUnlock` or `PlayingLevelDesigner` is true (`DefineSprite_2344_RocketNozzleBox/frame_1/DoAction.as:1-9`;
the Turbo copy is identical). The Hover box's frame-2 child still tests `_root.Course.Mario`
(stale, inert).

`WaterBottle` (4021) and `SmallWaterBottle` (3586) are identical except the refill:
`WaterAmount += 5000` vs `+= 1500` (`DefineSprite_4021_WaterBottle/frame_3/DoAction.as:8-12`).
They collect on `body` or `(Char._x, Char._y-15)`, play `Fludd Nozzle`, and respawn (back to
frame 1) once off-camera by 600 px or after 960 frames (`frame_18/DoAction.as:5-8`). Their two
bubble children wobble sideways (`frame_1/PlaceObject2_596_1/…`, `PlaceObject2_596_3/…`).

---------------------------------------------------------------------------

## 3. Boxes and switches

### 3.1 BreakableBox (2834)

Scripts: `DefineSprite_2834_BreakableBox/frame_1/DoAction.as` (init),
`frame_3/DoAction.as` (intact loop), `frame_4/DoAction.as` (break sound),
`frame_5/DoAction.as` (contents), `frame_25/DoAction.as` (`end`, respawn); art child
`DefineSprite_2832/frame_1/DoAction.as` shows frame `_parent._currentframe +
(blocknum-1)*25`, i.e. six 25-frame box styles. 171 timeline placements (164 scripted).

| Parameter | Default | Meaning | Levels |
|---|---|---|---|
| `blocknum` | 1 | box style 1–6; 1 and 4 hide the contents icon (`stuff` → `none`) (`frame_1/DoAction.as:13-17`); sound `boxbreak` (1, 4–6) or `GlassShatter` (2, 3); 3 also attaches `InvertWave` on FrontGFX (`frame_4/DoAction.as:1-29`) | 1 ×106, 2 ×17, 4 ×19, 5 ×18, 3 ×3, 6 ×1 |
| `stuffinside` | `"3coins"` | contents and icon label of child `stuff` (2661: `1coin`, `3coins`, `5coins`, `10coins`, `20coins`, `30coins`, `100coins`, `none`) | 5coins ×68, 30coins ×30, 10coins ×24, 1coin ×24, 3coins ×9, 100coins ×7, 50coins ×1, none ×1 |
| `reappear` | `true` | rebuild when far away | `false` ×23 (C-4-SC1 ×19, 9-03-2 ×4) |

* **Init** takes a coin slot (§1.5); if already used, the icon shows `none`.
* **Frame 3** attaches `OrangeBlockPL` into `Course.Platforms` at its position (solid block)
  and, inside the 600 window and while not paused, breaks (`play()` and remove the proxy) when
  (`frame_3/DoAction.as:16-47`):
  1. ground pound: `box3` hits `charClip.feet`, `yspeed > 3`, `attackFrame == "Ground"`, and
     Mario not in water unless Metal; Mario rebounds with `yspeed = yspeed*0.75 - 3`;
  2. wall bonk: `box2` hits `body`, `|xspeed| < 2`, `attackFrame == "hurt2"` (the `HitWall`
     state, player.md §6.11);
  3. ramming: `box4` hits `body` with `|xspeed| > 9` (the `Dive` sub-clause is redundant); calls
     `_root.HitWall()` and faces Mario toward the box;
  4. spin / damage: `box` touches `charClip.frame.water` during `Spin`, or an `EnemyHurtBox` is
     at `(x, y-5)`, `(x±10, y-5)` or `(x, y-30)` (Bob-omb blasts, shells, invincibility…).
* **Contents** (`frame_5/DoAction.as:1-61`), once per slot: `1coin` drops one bouncing GoldCoin
  at `(x-5, y-12)`; `Ncoins` calls `createCoins(N, perFrame)` (3/1, 5/2, 10/3, 20/5, 30/6,
  100/10) with growing random launch speeds (5coins: `yspeed` −7..−2, `xspeed` ±5; 100coins:
  `yspeed` −18..−3, `xspeed` ±9). `"50coins"`, `"bluecoin"` and `"mushroom"` spawn nothing, but
  the slot is still marked.
* **Respawn** (`frame_25/DoAction.as:4-9`): when both the camera and Mario are > 600 px away
  and `reappear`, the box returns to frame 3 (new proxy; contents not given again).

### 3.2 SwitchClip (3114)

Scripts: `DefineSprite_3114_SwitchClip/frame_1/DoAction.as`, `frame_3/DoAction.as`,
`frame_3/PlaceObject2_864_2/… onClipEvent(load).as`, `frame_12`, `frame_21`, `frame_22`
(`end`), `frame_23`, `frame_27`. 26 scripted placements; LD item 74.

* Parameter `activated` (`true` → start at `end`, pressed) (`frame_1/DoAction.as:1-4`).
* **Press** (`frame_3/DoAction.as:4-19`): `box` hits `charClip.feet` while falling (`air`,
  `yspeed > 0`). During the press animation Mario is frozen and pulled to the switch centre
  (÷5 per frame); frame 12 bounces him (`yspeed = -12`); frame 21 calls `Switchfunction()`;
  frame 22 `end` stops (pressed).
* **Re-arm**: playing on from `end` runs frames 23–27: sound `TimerEnd`, then back to frame 3.
  The level's `Switchfunction` usually installs an `onEnterFrame` that calls `play()` when its
  condition stops holding, which makes switches toggles or timers.
* **What levels do with it** (load handlers): advance `Course.BackGFX` one frame (2-2A,
  8-E3-1); play window clips and dim `Stats.screenfilter` by 17.5 (4-10); set
  `lvl4GreenSwitch` / `lvl4YellowSwitch` with a ghost message (4-5, 4-7); set
  `_parent.SwitchPL` (5-5, M2-3); play the `traingles` clips (7-2); set
  `BackGFX.waterlevel` / `Cannonvar` (9-03-2); toggle `_root.C8Switch` (C-8 basement drain /
  lake flood, two switches that re-arm each other); set `_root["M2-1WaterLevel"]` or
  `["M2-3WaterLevel"]` to the switch's height (M2-1..M2-3). Example:
  `DefineSprite_3115_C-8BackGFX/frame_1/PlaceObject3_3114_SwitchClip_170/CLIPACTIONRECORD onClipEvent(load).as`.
* **Level Designer** (`frame_5/DoAction.as:1941-1961`): `Switchfunction` plays `Tick`, sets
  `_root.OrangeBlockPLCount = 32*Tduration` and re-arms when the count reaches 0.

---------------------------------------------------------------------------

## 4. Doors and warps

All door sprites put Mario into a door state and set `_root.door = doorplace`; Mario's door
animation then calls `_root.Blackout()` and `_root.DoorTrasition(_root.door)`
(input-flow-audio §5.3, e.g. `DefineSprite_1567/frame_42/DoAction.as`). Entry requires `box`
on `charClip.feet2`, `Char.attack == false`, `Char.air == false`, and Up (or Down for
`walk == "front"` / `"warppipe"`) without Left/Right.

### 4.1 MainDoorClip (966)

Scripts: `DefineSprite_966_MainDoorClip/frame_1/DoAction.as` (state select),
`frame_2/DoAction.as` (locked), `frame_2/PlaceObject2_864_8/… onClipEvent(load).as`,
`frame_3/DoAction.as` (unlockable), `frame_4/DoAction.as` (open), `frame_5/DoAction.as`
(label `play`), `frame_14`, `frame_18`, `frame_35`, `frame_46`. Children: door art 955
(`gotoAndStop(_parent.doortype)`, `DefineSprite_955/frame_1/DoAction.as`) and lock icon 964
(`gotoAndStop(_parent.keytype)`, label 6 `none`, `DefineSprite_964/frame_1/DoAction.as`).
135 scripted placements; LD item 39.

| Parameter | Default | Meaning | Levels |
|---|---|---|---|
| `doorplace` | — | `DoorTrasition` key; `"XY"` = same-course teleport to `placeX/placeY` | 84 distinct keys |
| `doortype` | 1 | art frame of 955; 4 = metal sounds | 5 ×57, 2 ×25, 4 ×14, 3 ×7, 1, 6 |
| `walk` | — | `"far"` → `FarDoor`, `"front"` → enter with Down (`FrontDoor`); else `Door` | `front` ×4 |
| `locked` | `false` | start on frame 2/3 instead of 4 | `true` ×31 |
| `removelock` | `false` | lock can be opened (frame 3) | set by code (conditions §4.5) |
| `keytype` | `"none"` | lock icon frame | 2–5 |
| `dooropenarray` | — | index in `_root.DoorOpenedArray` | 0–9 |
| `unlockitem` | — | item shown while unlocking (`heldItemObtained`) | `GreenStar`, `BowserKeyA`, `BowserKeyB` |
| `openwithkey` | — | play the unlock animation every time (4-2 Boo-key doors) | code |
| `placeX`, `placeY` | — | target for `"XY"` | LD only |

* **Frame 1** (`frame_1/DoAction.as:1-32`): `locked` → frame 3 if `removelock`, else 2; not
  locked → frame 4.
* **Frame 2, locked** (`frame_2/DoAction.as:2-17`): jumps to 3 as soon as `removelock`
  becomes true; Up calls the level's `doorlockfunction()`. All level versions found play a
  message (`PlayMessage`), a sound (`Bowser - Laugh Muffled` or `Boo`), hold Mario in `Sign`
  with `playpause`, and after Z return to frame 1, e.g.
  `DefineSprite_2565_C-1BackGFX/frame_1/PlaceObject2_966_MainDoorClip_119/CLIPACTIONRECORD onClipEvent(load).as:11-45`.
* **Frame 3, unlockable** (`frame_3/DoAction.as:4-99`): on Up, if `dooropenarray` is set and
  `DoorOpenedArray[dooropenarray] == false` (and `locked && removelock`), it sets the entry to
  `true`, plays Mario's `UnlockDoor` animation (with `unlockitem` → `heldItemObtained`,
  `unlockdooritem = "Item"`; `DefineSprite_1657/frame_3/DoAction.as:1-5`) and, when
  `charClip.frame.done`, enters. Otherwise it enters at once. A door without
  `dooropenarray` therefore unlocks silently.
* **Frame 4, open** (`frame_4/DoAction.as:2-32`): plain entry.
* **Frame 5 `play`** (`frame_5/DoAction.as:1-7`): pulls Mario to the door centre (÷5 per
  frame) and copies `placeX/placeY` to `_root.WarpPipeX/Y`. Frame 14 plays `DoorClose`
  (`door-metal` for doortype 4), frame 35 `door-close` for doortype 4, frame 18 clears the
  loop. Frame 46 stops; for `"XY"` it sets `Camspeed = 1`, `MaxCamspeed = 99999` and replays
  from frame 1, so the LD door is reusable (`frame_46/DoAction.as:1-7`).

### 4.2 InvisibleDoor (2282)

Scripts: `DefineSprite_2282_InvisibleDoor/frame_1`, `frame_1/PlaceObject2_864_1/… onClipEvent(load).as`,
`frame_2`, `frame_3`, `frame_4`, `frame_5` (`play`), `frame_18`, `frame_52`. The same
state machine as MainDoorClip without art (only the hidden `box`), plus `walk == "warppipe"`:
Down enters with `attackFrame = "WarpPipe"` (`frame_4/DoAction.as:31-38`, `frame_3/DoAction.as`
has the same branch). `frame_2` also accepts `KeyTapUP`. 20 scripted placements (`walk`:
`warppipe` ×16, `far` ×1; one locked: C-6 → `C-O-1`, `TotalStars >= 10`, array 7). LD item 40
(warp pipe top, `doorplace:"XY"`). Frame 52 is the `"XY"` reset (as MainDoorClip frame 46).

### 4.3 LockableDoor (#2480)

Scripts: `DefineSprite_2480/frame_1`, `frame_2`, `frame_2/PlaceObject2_864_7/… onClipEvent(load).as`,
`frame_3`, `frame_4`, `frame_5` (`play`), `frame_18`. 38 frames, castle rooms only (18 scripted
placements in C-1, C-4, C-5, C-7, C-8, C-4H, C-10..C-13). `frame_2` and `frame_3` are
byte-identical to MainDoorClip's. Differences: no `doortype`/`keytype` defaults and no
art/lock-icon children (its children are plain shapes), so levels' `keytype` values (1–12) are
not read by the sprite; frame 4 has no `PauseGame` test, no `KeyTapUP/DOWN`
(`frame_4/DoAction.as:2-31`); frame 5 does not set `WarpPipeX/Y`; no door sounds and no
`"XY"` reset.

### 4.4 DoorWarp (#5323)

Scripts: `DefineSprite_5323/frame_3/DoAction.as`, `frame_3/PlaceObject2_864_4/… onClipEvent(load).as`,
`frame_4`, `frame_20`, `frame_79`. 100 frames; used only in the course-8 castle (25
placements in 8-1..8-11, each with a unique `doorplace`, e.g. `8-2-1`, `8-7utop`). Up on
`box` (`feet2`, on ground) → `attackFrame = "BigDoor"`, `door = doorplace`, play
(`frame_3/DoAction.as:4-13`). Frame 4 pulls Mario toward the door (÷10) and plays
`Door - Creak`; frame 20 clears the loop; frame 79 plays `BowserStep` (door slam). No lock
logic.

### 4.5 Locked doors in the game

From the 41 `locked=true` placements (load-handler conditions for `removelock`; every one also
accepts `_root.CheatCastleUnlock`):

| Where → `doorplace` | Sprite | Condition | `dooropenarray` |
|---|---|---|---|
| C-1 → C-2-1 | 966 | `TotalStars >= 1` | 0 |
| C-1 → C-3-1 | 966 | `TotalStars >= 2` | 1 |
| C-1 → C-2-2 | 966 | `TotalStars >= 3` | 2 (one copy has none) |
| C-1 → C-3-2 | 966 | `TotalStars >= 5` (another copy: `>= 2`) | 5 / none |
| C-1 → C-5-1 | 2480 | `TotalStars >= 8` | 3 / none |
| C-1 → C-4-1 | 2480 | `TotalStarCoins >= 5` | 6 / none |
| C-1, C-4H → C-9-1 | 966 | `BowserKey2` | 4 (C-4H, item BowserKeyB) / none |
| C-6 → C-7-1 | 966 | `BowserKey1` | 8 (item BowserKeyA) |
| C-6 → C-O-1 | 2282 | `TotalStars >= 10` | 7 |
| C-7 → C-8-1; Castle → C-8-3 | 966 | `Star[50]` (Castle: and `BowserKey1`) | 9 (item GreenStar) |
| C-8 → C-7-3 | 2480 | `TotalStars >= 20` | 10 |
| C-10 → C-11-1 | 2480 | `TotalStars >= 24` | 11 |
| C-10 → C-12-1 | 2480 | `Star[51]` | 12 (item RedStar) |
| C-12 → C-13-1 | 2480 | `TotalStars >= 32 && CurrentPlayer == "Mario"` ("Your are not my Rival!") | none |
| C-4 → C-4-SC1 / C-4-L / C-4-SC2 / C-MR | 966 | `TotalStarCoins >= 16 / 32 / 48 / 64` | none |
| 4-2 (two doors) → 4-6-1… | 966 | `_root.lvl4keyA/B` (Boo keys, §2.7), `openwithkey` | none |
| 2-2A, 4-1, 4-3, 4-4, 4-8, C-7, C-9 | 966 | never (message only, e.g. "There is no other side to this door") | — |

Example handler: `DefineSprite_1012_4-2BackGFX/frame_1/PlaceObject2_966_MainDoorClip_4/CLIPACTIONRECORD onClipEvent(load).as:1-49`.

---------------------------------------------------------------------------

## 5. Launchers

### 5.1 CannonClip (2276)

Scripts: `DefineSprite_2276_CannonClip/frame_1`, `frame_3`, `frame_3/PlaceObject2_864_7/…`,
`frame_4`, `frame_42`, `frame_53`, `frame_54`, `frame_55`, `frame_89`, and the barrel child
(char 2275, depth 2) clip events on frames 43, 53–60, 66, 78. 10 scripted placements (1-1,
1-2, 1-3, 2-1, 6-2, 7-3, 8-2, 9-03-2, Castle, M2-1).

| Parameter | Default | Meaning | Levels |
|---|---|---|---|
| `side` | `"Right"` | aim range: Right 0..75°, Left −75..0°, Both −75..75° | Right ×4, Both ×3, Left ×1 |
| `Xpower` | 35 | horizontal launch scale | 15–60 |
| `Ypower` | 25 | vertical launch scale | 30–50 |
| `cannonsetup` | — | must be `true` for the cannon to accept Mario; `false` at init → closed (frame 2) | `true` ×7 |

* Frame 1: `cannonsetup == false` → stop on frame 2 (closed lid); else play
  (`frame_1/DoAction.as:13-20`). Frame 3 waits until `box` hits `charClip.feet`,
  `|xspeed| < 7` and `cannonsetup == true`; Mario is frozen with `attackFrame = "none"`
  (`frame_3/DoAction.as:4-11`). Frame 4 pins Mario to the cannon and plays `cannon1`;
  frame 42 `cannon2`; frames 43–52 swing the barrel to its start angle (±4.5 or +2.25 per
  frame → 45°, −45°, 22.5°).
* **Aiming** (frame 53, `PlaceObject2_2275_2/… onClipEvent(enterFrame).as:2-41`): Left/Right add
  ∓1 per frame (taps ∓0.5) to `rotspeed`, which decays by `groundFriction(rotspeed,0.5,1.1)`;
  the angle is clamped by `side`. `CameraZoom` is set to 50 while aiming
  (`frame_53/DoAction.as:6-7`), sound `cannon3`. Space fires (`_parent.rotdirection = _rotation`).
* **Launch** (`frame_54/DoAction.as:1-23`): `xspeed = sin(rot)*Xpower`, `yspeed =
  -cos(rot)*Ypower`; Mario is placed 20 px up plus 30 px along the barrel, `air = true`,
  `attackFrame = "Dive"`; facing from `side` (not for Both); zoom restored. Frame 55 plays
  `Cannon Shot`. At the default 45° Right: (24.7, −17.7) px/frame. The barrel's per-frame
  `load` events on frames 54–60 set `_rotation = rotdirection` and squash it (`_yscale`
  90/80/90/100/110/105/100, recoil); frame 66 eases `rotdirection` back toward 0
  (`groundFriction(rotdirection,3,1.2)`); frame 78 slides it down 3 px and shrinks `_yscale`
  by 10 per frame (retract); frame 89 returns to frame 3.
* **Gating in levels**: Castle opens when `TotalStars >= 63`; 8-2 when ≥ 2 of `lvl8keyA..D`
  (and remembers it via its own `coindata` slot); 9-03-2 when a switch sets
  `BackGFX.Cannonvar`; M2-1 follows the water level
  (`DefineSprite_2432_CastleBackGFX/frame_1/PlaceObject2_2276_CannonClip_81/CLIPACTIONRECORD onClipEvent(enterFrame).as`,
  `DefineSprite_5352_8-2BackGFX/frame_1/PlaceObject2_2276_CannonClip_458/…`,
  `DefineSprite_6835_9-03-2BackGFX/frame_1/PlaceObject2_2276_CannonClip_1/…`). See open
  question 1 for how a cannon that started closed opens.

### 5.2 SlingStar (SlingStarBackGFX 2187, SlingStarFrontGFX 2440)

Scripts: `DefineSprite_2187_SlingStarBackGFX/frame_1`, `frame_2`, `frame_3`,
`frame_3/PlaceObject2_864_9/…`, `frame_4`, `frame_8`, `frame_10`, `frame_16`, `frame_25`,
`frame_30`; `DefineSprite_2440_SlingStarFrontGFX/frame_1`, `frame_2`. 56 scripted
placements; LD item 37. Mario's side of the move (`SlingStar` state, sprite 1501) is in
player.md §6.15.

| Parameter | Default | Meaning | Levels |
|---|---|---|---|
| `xblast`, `yblast` | — | Mario's launch velocity | x −14..20 (0 ×26), y −40..10 |
| `otherstar` | auto | name of the FrontGFX half; if undefined a `SlingStarFrontGFX` is attached (`frame_1/DoAction.as:5-10`) | `ss1`..`ss5` (19) |
| `rotation` | `_rotation` | Mario's body rotation while held | — |
| `trackclip` | — | BackGFX clip to `play()` on launch | `sst1` ×7 |

* Frame 3 waits 32 frames, then (`frame_3/DoAction.as:18-96`) catches Mario when `box` hits
  `body`, Mario is airborne with `yspeed > -7` and either not attacking or in
  `SlingStar`/`Spin`/`Dive`/`frontflip`. While held: `CameraZoom = 50`, Mario pulled to the
  centre (÷5) with speed ×0.6, rotated to `rotation`, star spins +7°/frame. When
  `|charClip.speed| > 10` (Mario's spin input) and his state's `count <= 25`, it plays the
  launch; if Mario leaves the state it resets.
* Frame 4 zoom 75; frame 8 starts Mario's `spin` animation and the front half; frame 10 zoom
  50; frame 16 sets `Char.yspeed = yblast`, `xspeed = xblast`, plays Mario's `fling`, and for
  a few frames leads the camera by `blast*2/sqrt(|21-count|)` (`frame_16/DoAction.as:6-26`);
  frame 25 restores the zoom; frame 30 idles, then the clip loops to frame 1 (32-frame
  cooldown).
* The LD computes `xblast = -cos(rot+90°)*power`, `yblast = -sin(rot+90°)*power - power/4`
  (level-designer.md item 37).

### 5.3 BulletBillLauncher (2363) and GoldBill (2418)

Scripts: `DefineSprite_2363_BulletBillLauncher/frame_1/DoAction.as` (timer),
`frame_22/DoAction.as` (fire); `DefineSprite_2418_GoldBill/frame_1/DoAction.as`. 197
timeline placements, 184 scripted; LD item 71. GoldBill also has 3 direct placements (Castle).

| Launcher parameter | Default | Meaning | Levels |
|---|---|---|---|
| `waittime` | 828 | frames between shots | 10–500 (100 ×31, 256 ×21) |
| `offset` | 0 | initial counter (phase) | 0–320 |
| `addrandomly` | `false` | count `2 + random` per frame instead of 1 | `true` ×45 |
| `limit` | 3 if `chase`, else `"none"` | max live bills from this launcher | 1, 2, 30 |
| `onlyright` / `onlyleft` | `false` | fire only toward that side | 80 / 46 |
| `lockedside` | `false` | ignore the side test | `true` ×126 |
| `rot` | — | orientation used for the side test (90, 180, 270) | 12 |
| `frame` | — | bill colour label: Red, Gold, Green, Cyan, Blue, Purple, Black, White, Brown | Red ×58, Gold ×29, White ×26, Green ×24, Black ×21, Blue ×17… |
| `eat`, `chase`, `speed`, `rotdiv`, `rotmaxspeed`, `enemyhurt` | passed to the bill | see below | `eat` true ×50, `chase` true ×36, `speed` 3/5, `enemyhurt=false` ×133 |

* Launcher (`frame_1/DoAction.as:53-113`): inside 1000 px of the camera, counts to
  `waittime`; the side is "right" if the camera is right of (rot 180: left of; 90: below;
  else above) the launcher. If the side is allowed and `total < limit`, it plays to frame 22,
  which attaches a `GoldBill` on FrontGFX 15 px from the muzzle along `_rotation`, mirrored
  for "left", with the parameters above and `parent:this`, then `total++`
  (`frame_22/DoAction.as:1-17`). Typo `ofset` ×2 in levels is ignored.
* GoldBill (`DefineSprite_2418_GoldBill/frame_1/DoAction.as`): defaults `speed 4`, `rotdiv
  10`, `rotmaxspeed 3`, `eat/chase/enemyhurt true`. Each frame inside 600 px: drops an
  `EnemyHurtBox` 22×35 for 2 frames (so it destroys enemies and boxes) unless
  `enemyhurt == false` (`:54-57`); homes toward Mario at ≤ `rotmaxspeed` °/frame when `chase`
  (`:124-156`); moves with `_root.moveObjectFromAngle(speed, rotation)`. Mario interactions
  within 100 px (`:58-106`): stomp (`body` vs `feet`, airborne, `yspeed > -3`) → `yspeed =
  -11` (−13 with Up), `Power += 25`; FLUDD water during `Spin` or `Ground` destroys it;
  otherwise `body2` contact → `MarioHit(1,90,-5,±7,7,"")` and the bill is destroyed too
  (`:95-106`); a FLUDD-destroyed bill during `Ground` also bounces Mario with `yspeed = -10`. Destroyed bills spin, fall and are
  removed after 32 frames; leaving the 600 window also removes them; both decrement
  `parent.total`. `eat` only toggles the mouth animation.

---------------------------------------------------------------------------

## 6. Platforms

### 6.1 GreenCirclePlatform (3341)

Script: `DefineSprite_3341_GreenCirclePlatform/frame_2/DoAction.as`. 524 placements (most
common placed object); LD item 8.

| Parameter | Default | Meaning | Levels |
|---|---|---|---|
| `distance` | 50 | orbit radius (px) | 10–400 (50 ×292) |
| `angle` | 0 | start angle (0 = below the centre) | −120..360 |
| `speed` | 5 | degrees per frame (sign = direction) | −15..7 (3, 2, −3 most common) |
| `scale` | 2 | platform width 1/2/3 (`pl` frame, proxy 100/150/200 %) | 1 ×394, 2 ×40 |
| `dotdistance` | 20 | path dots every N degrees; none if ≥ 360 | 370 ×327 (no dots), 15 ×91, 20 ×39 |
| `armscale` | 0 | draw an arm (`PL circle arm`) with this `_yscale` | 0–175 |

Position `(-sin a·d, cos a·d)` around the clip origin (`:31-62`); the `GreenPL` proxy is on
BPlatforms; carried when the proxy contains `(Char._x, Char._y + dy + 4)` and `yspeed > -3`
(`:64-88`). Five placements misspell `dotsistance` (ignored → default dots every 20°).

### 6.2 MovingGreenPlatform (977)

Script: `DefineSprite_977_MovingGreenPlatform/frame_2/DoAction.as`. 232 placements; LD item 7.
Motion block §1.4 with defaults `DirectionX "Right"`, `DirectionY "Up"`, `distanceX 25`,
`distanceY 0`, `accelX 1`, `accelY 0`, `speedX 5`, `speedY 0`, `scale 2`, `pauses true`
(`:2-65`). Level ranges: `distanceX` 0–160, `distanceY` 0–125, `accel` 0–2, `speedX` 0–4,
`speedY` 0–5, `scale` 1–3. `pauses == false` keeps it moving during `playpause` (2 placements).
Carry test at `(Char._x, Char._y + currentspeedY + 3)` with `yspeed > -1` (`:143-169`); `pl._y`
is offset by the upward speed so the art stays on the proxy. It calls `enterframe()` every
frame; two C-4H placements use it to move a decoration with the platform
(`DefineSprite_3131_C-4HBackGFX/frame_1/PlaceObject2_977_MovingGreenPlatform_20/CLIPACTIONRECORD onClipEvent(load).as`).

### 6.3 TouchMovingGreenPlatform (3338)

Script: `DefineSprite_3338_TouchMovingGreenPlatform/frame_2/DoAction.as`. 100 placements; LD
item 7 with field 13. Same motion block, but it starts only when Mario stands on it at full
alpha (`moving = true`, `:184-191`). After `disapearcount` frames of motion (default 32,
levels 15–375) its alpha drops by `disapearspeed` (default 20) per frame; at 0 it snaps back
to its start with saved directions and fades in at `reapearspeed` (default = `disapearspeed`)
(`:151-178`). Mario is only carried while alpha ≥ 50. Level ranges: `distanceX` 0–1200,
`distanceY` 0–700, `speedX/Y` 0–10.

### 6.4 RotatingBlockPlat (3089)

Script: `DefineSprite_3089_RotatingBlockPlat/frame_1/DoAction.as`. 332 placements; LD item 9.

| Parameter | Default | Meaning | Levels |
|---|---|---|---|
| `blocktype` | 1 | art frame (1–30) | 25 values, 2 ×87 |
| `scale` | 80 | `_xscale/_yscale` % | 30–180 |
| `rotwait` | 72 | frames between quarter turns | `"none"` ×182, 0, 16, 30, 32, 64 |
| `rotspeed` | 3 | degrees per frame during a turn | 0–6 |
| `rotdirection` | `"Left"` | Left = counter-clockwise | Left ×198, Right ×131 |
| motion block | all 0 | §1.4 | `distanceX` 0–500, `distanceY` 0–190, speeds 0–3 |

The proxy (solid, Platforms) turns by `rotspeed` until `spincount*rotspeed > 90`, then snaps
to a multiple of 90° and waits again; during the last 20 frames of the wait it jitters ±2.5°
(warning shake) (`:105-145`). Mario standing in the proxy during a turn is pushed ±`rotspeed`
px. `rotwait = "none"` (182 placements) makes `count > "none"` always false, so those blocks
never rotate (static blocks that only use the motion block). `rotspeed = 0` never finishes a
turn. Carried when on the ground inside the proxy; sets the step sound to `Mario-Step`
(`:199-211`). `quake` is set but unused.

### 6.5 RotatingTriangle (5156)

Script: `DefineSprite_5156_RotatingTriangle/frame_1/DoAction.as`. 33 placements; LD items
24–27. Same structure as RotatingBlockPlat with `rotamount` (default 120°, levels 60/120)
instead of 90, `angleoffset` (default 0; ±60 ×2), `rotwait` default 92 (levels 0/32),
`scale` 100, `rotdirection` `"Left"` (Right ×7); it pushes Mario only `rotspeed/2` per frame.
It attaches two proxies: solid `Rotating Triangle Code` and `Rotating Triangle Ice` in
`Course.Ice`, so its surface is slippery (`:98-101`). No camera window. The level-side
`DefineSprite_81_Rotating Triangle Ice` is the proxy symbol.

### 6.6 TippingLog (3502)

Script: `DefineSprite_3502_TippingLog/frame_1/DoAction.as`. 115 placements, `scale` 1–4
(frames 1–4 = lengths); LD items 12–15. A see-saw: proxy `LogPL` on BPlatforms. While Mario
stands on it, the log turns toward his side (`rotspeed += distance/5 / ((scale-1)/2+1)`,
distance from the pivot divided by `scale`), pushes him `_rotation/7` px downhill, and the
step sound is `step-wetwood`. When he leaves, he takes `(_rotation/5 - xspeed)/3` extra
x-speed, and jumping off (`yspeed < -3`) kicks the log. A spring term returns it to level;
rotation is limited to ±80° with a −0.7 bounce (`:13-50`).

### 6.7 FlippingPL (3528)

Script: `DefineSprite_3528_FlippingPL/frame_2/DoAction.as`. 86 placements; LD items 18–19.
Rotates continuously by `speed` °/frame (default 3, levels −3..4); solid proxy
`FlippingPLGround` scaled by `scale` (1/2). Mario on it is moved along the circle around the
pivot (`xdiff/ydiff` of rotating his offset by `speed`), so he slides off as it flips
(`:22-50`).

### 6.8 WaterPLclip (3104)

Scripts: `DefineSprite_3104_WaterPLclip/frame_1/DoAction.as` (`Scale` default 1),
`frame_2/DoAction.as`, `frame_3/DoAction.as`. 20 timeline placements; LD items 16–17. A
floating raft: each frame it probes `Course.Water` up to 7 px above/below its centre and adds
`±count/15` buoyancy, tilts by the water depth at `x ± 25*Scale`, damps `yspeed ×0.8` (max
±3), and is pushed out of Platforms (`frame_2/DoAction.as:9-70`). Landing on it pushes it
down by `Char.yspeed/3/Scale` and tilts it toward Mario's side; jumping off pushes it up
(`:72-106`). No pause test.

### 6.9 FallingLog (3343) and FallingBlockSpawner (#5190)

`DefineSprite_3343_FallingLog/frame_1/DoAction.as` (335 timeline placements in 23 sprites,
none scripted; LD item 11) and `DefineSprite_5190/frame_1/DoAction.as` (14 placements, all
in 7-2, no parameters set). Both attach a proxy with `fall:false` and run the same logic
on it:

| | FallingLog | FallingBlockSpawner |
|---|---|---|
| proxy / layer | `FallinglogCode` / BPlatforms | `FallingblockCode` / Platforms |
| `fallwait` | 10 | 10 |
| `fallamount` | 24 | 192 |
| `quakeamount` | 3 (x and y shake) | 2 (y shake) |
| acceleration | `_root.gravity`, `groundFriction(y,0.1,1.05)` | `fallspeed = gravity/5`, `groundFriction(y,0.01,1.25)` |
| trigger | Mario's point inside the proxy (shape-flag off), proxy within 200 px of the camera | shape-flag on, no distance test |

When triggered it shakes for `fallwait` frames, falls carrying Mario, fades out over the last
10 of `fallamount` frames, then returns to its start and fades in again (+10 alpha/frame)
before it can trigger again (`DefineSprite_5190/frame_1/DoAction.as:21-97`). FallingLog's
`fallspeed` default (10) is unused.

> **Correction (from `docs/levels/notes/instance-scripts.md`):** the 7-2 placements set `fallspeed = gravity/3`.

### 6.10 Sinking lava platform (#4622)

Scripts: `DefineSprite_4622/frame_1/DoAction.as` (defaults), `frame_3/DoAction.as`. 101
placements in world-5/7/8/9 lava courses. Child `clip` (4621 `SinkingLavaGround` art) and the
solid proxy `SinkingLavaGround` both show frame `frame` (shape 1–27). Defaults: `fallspeed1
0.2`, `fallspeed2 0.8`, `risespeed1 0.1`, `risespeed2 0.85`, `deepness 32`, `sinktime 32`
(levels: `deepness` 60–800, mostly 120; `fallspeed1` 0.05–0.5; `sinktime` 10–750). While Mario
stands on it (`sink`), and for `sinktime` frames after, it sinks toward `saveY + deepness`
(`v = (v + fallspeed1)*fallspeed2`); then it rises back (`v = (v - risespeed1)*risespeed2`)
(`frame_3/DoAction.as:15-52`). Landing adds `Char.yspeed/2` to its speed; leaving gives Mario
half its speed.

### 6.11 Dipping triangle platform (#5405)

Script: `DefineSprite_5405/frame_2/DoAction.as`. 8 placements (8-4, 8-9, 8-E5-1, 8-E5-3).
Bobs vertically: `cosine += speed` (0.04), `_Y += cos(cosine)*tall` (0.3) with a 1/50 pull back
to `saveY`; `Yoffstart` (levels 20/40) pre-runs that many frames for phase. Solid proxy
`TriangleDippingPLGround`; carries Mario vertically only (`:38-67`).

### 6.12 Swinging ship (#2427)

Script: `DefineSprite_2427/frame_1/DoAction.as`. 12 placements (7-1, 7-2, 7-6, Castle, K-2).
Children (display list): `arm`, `bell` (the hull/platform at the arm's end), `base`, and two
helper points `b2`, `b5`. Parameters: `distance` 150 (arm length; levels 125–400), `angle`
50 (start angle; levels −50..45), `basesize` 200 (hull scale; 150/500), `topsize` 35,
`thickness` 20, `speed` 1000 (levels: one 2000), `offstart` 0 (pre-simulated frames),
`graphic` false (`true` = no proxy).

* Pendulum: `rotspeed += -angle/speed; angle += rotspeed` (`:156-157`), a harmonic swing with
  period ≈ `2π·sqrt(speed)` frames (≈ 199 f = 6.2 s for 1000, ≈ 281 f for 2000). No damping.
* Proxy `SwingingShipGround` on BPlatforms follows the hull (`:98-104`). While Mario stands on
  it, he is carried and kept at his landing offset along the hull (`mariodistance`, updated
  by his `xspeed`, at most `distance/1.75`); pushed up out of the deck; on leaving he gets
  half the hull velocity (`:105-153`). One bug: `this.diffY` (capital Y, undefined) is used for
  the vertical carry (`:110`), so vertical following relies on the re-snap at `:113-117`.

---------------------------------------------------------------------------

## 7. WaterSurface (#827)

Scripts: `DefineSprite_827/frame_1/DoAction.as` (defaults), `frame_2/DoAction.as` (spring
simulation). 57 timeline placements in water/front layers of 35 sprites (40 scripted); LD item
38 uses `LDWater`.

| Parameter | Default | Meaning | Levels |
|---|---|---|---|
| `WaterLength` | 500 | surface width (px) | 100–3050 |
| `WaterDeepness` | 400 | fill depth below the surface | 20–3000 |
| `polygons` | 50 | number of spring points; ×0.5 if `BGquality == "LOW"`, ×0.75 if `"MEDIUM"` | 9–180 |
| `randomwave` | 1 | random force per point per frame | — |
| `waterstength` | 0.3 | spring stiffness | — |
| `redcolor/greencolor/bluecolor`, `alpha` | 40/128/215, 50 | fill colour | (24,78,129) ×3 |
| `graphics` | `false` | `true` = Mario makes no splashes | ×2 |
| `rot` | — | orientation (0/180 horizontal, ±90 vertical) for splash mapping | 90 ×4, −90 ×1 |

`MovieClip.prototype.makeWave/simWave` (defined on the global prototype each time a surface is
built) create points spaced `(WaterLength+100)/polygons` apart with damping 0.85 and redraw a
filled polygon every frame while Mario is within 1000 px vertically
(`frame_2/DoAction.as:5-150`). Mario crossing the surface (`|yspeed| > 5` within 20 px)
pushes the nearest point by `yspeed/2` (down) or `/3` (up) plus `xspeed/5` (`:49-68`). The
neighbour pushes use `mouseI` (undefined; a leftover from a mouse demo) instead of `marioI`,
so they hit `pts[NaN]` and do nothing (`:74-94`). Positions are measured against
`Course.FrontGFX`, which shares the origin of every world layer. This is purely visual; the
swimmable area is the `*Water` layer.

---------------------------------------------------------------------------

## 8. Signs and NPCs

### 8.1 CodedSign (1011)

Scripts: `DefineSprite_1011_CodedSign/frame_1/DoAction.as`,
`frame_1/PlaceObject2_864_1/… onClipEvent(load).as`, `frame_3/DoAction.as`,
`frame_10/DoAction.as`, `frame_16/DoAction.as`. 113 scripted placements; LD item 73.

* Parameters: `signmessage` (text, or a picture label), `picture` (default `false`; `true` ×51),
  `othercamcenter` (camera target while reading), hooks `readingfunction()` (on open) and
  `completefunction()` (on close; 8-E1-1 uses it to switch `Course.Platforms` to frame 2,
  `DefineSprite_6280_8-E1-1BackGFX/frame_1/PlaceObject2_1011_CodedSign_115/CLIPACTIONRECORD onClipEvent(load).as:4-7`).
* Frame 3 (`frame_3/DoAction.as:2-37`): the prompt `aa` fades in while `box` is on
  `charClip.feet2`, Mario is idle and not pressing Left/Right. Pressing Z there freezes Mario
  (`attackFrame = "Sign"`), centres him under the sign and the camera on it.
* Frame 10 (`frame_10/DoAction.as:1-36`): `_root.PlayMessage(signmessage)` or, with
  `picture`, `_root.PlayPicture(signmessage)` (HUD `Picture` clip 639 shows frame
  `picturenum` of `PictureClip` 638, whose labels are `Start`, `1m`, `1mrc`, `2m`, `2mice`,
  `2mmaze`, `2mrc`, `3m`, `3m2`, `3mrc`, `4m`, `4mrc`, `5m`, `5mrc`, `6m`, `6m2`, `7m`, `ttt`,
  `zoom`, `controls`, `goomba`, `bomb`, `stomp`, `squish`, `invis`, `wing`, `metal`, `hover`,
  `refill`, `turbo`, `rocket`, `breakbox`, `silverstar`; `data/frame_labels.csv`). It holds
  `playpause = true` until Z is released and pressed again, then closes the box. Frame 16
  frees Mario, calls `completefunction()`, clears `playpause`.

### 8.2 ToadNPC (#2543)

Script: `DefineSprite_2543/frame_1/DoAction.as`. Labels `idle` (2) and `walk` (3); children
`body` (with `head`), `bz` (talk prompt), `box` (sprite 2533) (display list). 87 scripted
placements (castle rooms, worlds 1–9).

**Dialogue model.** A conversation is a sequence of phases `n = 1, 2, …` defined by
variables on the Toad:

| Name | Meaning |
|---|---|
| `M<n>Txt` | text; the first `n` without text ends the conversation |
| `M<n>Moo` | mood for that line (`Talk`, `Happy`, `Mad`, `Sad`, `Shocked`, `Crazy`, `Confused`, `Smile`, `ShadowBall`) |
| `M<n>Fra` | body label (`idle`/`walk`) |
| `M<n>Sta()` | start condition for the line |
| `M<n>End()` | end condition (line is closed only when the HUD box shows the whole text) |
| `M<n>F()` | action run when the line starts (turn around, move, set `OEF`) |
| `OEF()`, `OEF2()` | per-frame hooks (animations, walking scripts) |
| `BP()` | helper: true on the frame Z is first pressed (`z == 2`) |

Level ranges: up to 13 phases (`M13Txt`), `staramount` 0–27, `Mood` 6 values, `frame`
idle/walk. Most levels define `M<n>Sta/End` as `return BP();` (press Z) or `return true;`.

* **Defaults** (`:1-59`): `staramount 0`, `frame "idle"`, `Mood "Smile"`; if `M1Moo` is
  undefined a one-line "Hello, I am a Toad." with a turn-around animation. The default
  `M1Sta` returns the function `BP` instead of calling it, so `M1Sta() == true` is false and
  this default line can never start (hypothesis; no level relies on it: all 87 level
  definitions call `BP()` or return a boolean).
* **Loop** (`:94-214`): after 4 frames `HitTestF()` tests `box` against `body` or `(Char._x,
  Char._y-15)`; the prompt `bz` shows when Mario is on the ground (or swimming) and free. A
  phase starts when `M<n>Sta()` is true, the HUD is free (`ToadMessage == ""`) and either
  (phase 1) Mario is at the prompt (`bz._alpha >= 98`, or `standnext == false` for scripted
  auto-talks) or it is a later phase. Starting sets `_root.ToadMessage = M<n>Txt`, Mario
  `attackFrame = "Talk"`, frozen, `playpause = true`; on phase 1 Toad and Mario face each
  other. A phase ends when `M<n>End()` is true and the HUD text is complete; then
  `ToadMessage = ""` and `Phase++`. While talking the camera centres on Toad, zooms toward 150
  (+3/frame) and Mario is nudged 2 px away if overlapping; afterwards the zoom returns to 100.
  Mood changes call `body.head.ChangeFrame()`.
* **Star gate**: if `TotalStars < staramount` (and no `CheatCastleUnlock`) the Toad removes
  itself at init (`:217-222`).
* **HUD box**: `Stats.tm` (sprite 186) fades in while `ToadMessage != ""`, types 2 characters
  per frame, Z shows the rest (`DefineSprite_186/frame_1/DoAction.as:8-60`).

---------------------------------------------------------------------------

## 9. Invisible triggers

### 9.1 TriggerBox (#864)

Sprite 864 has no scripts: a one-frame clip with one shape. It is used in two ways.

1. **As the `box` hit area of other objects** (§1.2).
2. **As a level trigger.** 506 scripted placements in courses. Each placement's own
   `onClipEvent(load)` sets `_visible = false`; 299 also have an `onClipEvent(enterFrame)`
   that tests `this.hitTest(Char.charClip.body)` (sometimes `feet`). Categories (counted
   from the handlers):

| Count | Kind | What the handler does | Example |
|---|---|---|---|
| 207 | static named box | no own code; 206 are named and polled by level frame scripts: `warp1..5` (158, exits/warps), `restart1..3` (39, checkpoint positions), `camCenter`, `Target1`, `leftedge`/`rightedge`, `bomb1/2`, `falloff`… | `DefineSprite_4498_4-9BackGFX/frame_3/DoAction.as:5` polls `this.warp1` |
| 93 | camera zoom zone | while inside (and not paused): remember `CameraZoom` once, lower it by 1 per frame down to a target; outside: raise it back by 1 per frame. Targets 50–90 (75 ×37). 30 are skipped when `_root._quality` is `LOW`/`MEDIUM` | `DefineSprite_3609_1-1BackGFX/frame_3/PlaceObject2_864_612/CLIPACTIONRECORD onClipEvent(enterFrame).as` |
| 64 | force field | set or add Mario's speed: updrafts/geysers (`yspeed = -14`, random x), wind (`xspeed -= 1` with friction), water currents (only when `Char.Water`), launchers (`xspeed`, `yspeed` constants), slow-fall (`yspeed *= k`); some also reset `fallcount` | `DefineSprite_3619_1-3BackGFX/frame_2/PlaceObject2_864_520/…` |
| 47 | checkpoint | copy a `restartN` marker's position (or constants) into `Course.BackGFX.StartClip` (input-flow-audio §3.1) | `DefineSprite_3711_1-4BackGFX/frame_3/PlaceObject2_864_855/…` |
| 35 | empty | `if(!this.hitTest(body)){}`: no effect (also empty in P-code) | `DefineSprite_4171_3-1BackGFX/frame_3/PlaceObject2_864_671/…` |
| 12 | conveyor | while on it (`feet`, grounded) `Char._x ±= N`; on leaving add N to `xspeed` | `DefineSprite_7213_M3-2BackGFX/frame_3/PlaceObject2_864_605/…` |
| 11 | step-sound zone | `changestep`/`StepSound` (`Mario-Step`, `step-wetwood`) | `DefineSprite_4531_4-10BackGFX/frame_2/PlaceObject2_864_275/…` |
| 9 | hint zone | `_root.TextHint = mess` while inside, cleared on exit (4-10 only while the Boo has HP) | `DefineSprite_6280_8-E1-1BackGFX/frame_3/PlaceObject2_864_293/…` |
| 8 | room flag | `_parent.inroom = true/false` | `DefineSprite_3253_C-13BackGFX/frame_4/PlaceObject2_864_51/…` |
| 5 | fall-damage reset | `hurtfallcount` or `fallcount = 0` on `feet` | `DefineSprite_4171_3-1BackGFX/frame_3/PlaceObject2_864_679/…` |
| 2 | low gravity | scale `_root.gravity` while inside, restore outside; also `Power +=` | `DefineSprite_5080_6-3BackGFX/frame_4/PlaceObject2_864_903/…` |
| 13 | other | 2-5: one-shot area text, removes FLUDD (`Fluddpow`, `CanSwitchFludd = false`); 5-2: `AntiSquish`; 8-6: switch music to `HazyMazeCave-Haze`; 8-E3-1: `Char._y -= 400` + `MarioHit(0,…)`; K-1: cut the Invisible cap timer; 9-03: `Switched = "gone"`; M1-2, M2-3: level-specific counters | listed in `docs/levels/` |

> **Correction (session 3, from `docs/levels/notes/triggers.md` §4):** the 35 TriggerBoxes with empty
> handlers are the `restartN` checkpoint markers; `fallcount` resets only affect landing lag, not fall damage; and
> the quality-gated zoom zones are 18 skipped at LOW and MEDIUM plus 12 skipped at LOW only (one of the 93 zooms in).

### 9.2 CameraOffsetTrigger (#2307)

Script: `DefineSprite_2307/frame_1/DoAction.as`. 235 placements. Parameters: `t` (`"X"` or
`"Y"`, default `"Y"`), `amount` (default 100, levels −125..130; for `"X"` the sign is flipped),
`speed` (default 15, values < 1 also give 15; levels 5–35, 20 ×142). `FindTrigger` (default:
`Trigger = hitTest(charClip.body)`) can be overridden; 18 placements do (see `docs/levels/notes/triggers.md`).

Each frame (not paused) `count` eases toward `|amount|` while Mario is inside (`count +=
(|amount| - count)/speed`) and back to 0 outside; the change is added to (or, for negative
amounts, subtracted from) `_root.CamXchangeVar`/`CamYchangeVar`. Every instance writes
`_root.CamYchange = CamYchangeVar + 50` and `_root.CamXchange = CamXchangeVar` each frame
(`:28-53`), the camera offsets read by `CharCode` (input-flow-audio §3.3). Each instance also
zeroes both `*Var` at init (`:25-26`). Several overlapping triggers therefore add up.

---------------------------------------------------------------------------

## Review corrections

Spot-check of this note against the cited scripts (GoldCoin, BlueCoin, RedCoin, SilverStar,
StarCoin/StarcoinMessage, ShineSpriteClip LD branch, BreakableBox frames 1/3/5/25, CannonClip
frames 1/3/54, BulletBillLauncher/GoldBill defaults, GreenCircle/MovingGreen/TouchMovingGreen
platforms, RotatingBlockPlat/SinkingLava/WaterSurface defaults, MainDoorClip frame 1 and the
LockableDoor byte-identity, CameraOffsetTrigger, ToadNPC defaults, `Restartcoins`, `CharCode`
coin→HP/lives). Fixed:

1. §2.2 BlueCoin: frame 4 *does* write `coindata[coinnum] = 1` for non-bouncing coins
   (`DefineSprite_3521_BlueCoin/frame_4/DoAction.as:5-8`); the earlier claim that placed blue
   coins respawn was wrong (open question 2 withdrawn).
2. §1.2 table: not every platform carry test uses a shape-flag `hitTest`; the green platforms,
   FallingLog and #5405 pass `false` (bounding box), e.g.
   `DefineSprite_977_MovingGreenPlatform/frame_2/DoAction.as:147`.
3. §8.2 ToadNPC: 87 level placements define `M1Sta` (88 files including the sprite's own
   default), not 88 level definitions.
4. §5.3 GoldBill: body contact that hurts Mario also destroys the bill; the `Ground` FLUDD
   kill bounces Mario (`yspeed = -10`) (added precision).
5. Open question 7: proxy sprite 81 (`Rotating Triangle Ice`) does have a script, a bare
   `stop();` (`DefineSprite_81_Rotating Triangle Ice/frame_1/DoAction.as`).
6. §5.1 CannonClip: the barrel clip events after the shot (frames 54–78) are now described
   instead of "animate the barrel" (added precision).

## 10. Open questions

1. **Load vs. frame-1 order.** Does a placement's `onClipEvent(load)` run before or after the
   sprite's frame-1 script? CannonClip frame 1 jumps to the closed frame 2 when
   `cannonsetup == false` and nothing in frame 2 can reopen it; 9-03-2 sets `cannonsetup =
   false` in `load` and expects a switch to enable the cannon later. That only works if frame 1
   runs before `load` (so `cannonsetup` is still undefined there). Other objects (BreakableBox
   `stuff` icon, `blocknum` art) read parameters in frame 1 and suggest the opposite.
   Measure with the AVM1 harness (`tools/research/avm1-order`).

   **Resolved (measured, session 3):** `tools/research/avm1-order/mkloadorder.py` in Ruffle 0.8.0
   gives, for both a root-placed clip and a clip placed inside a layer sprite: parent timeline's
   frame-1 script → the clip's `onClipEvent(load)` → the clip's own frame-1 script; the first
   `onClipEvent(enterFrame)` fires on the next frame, before that frame's script. This matches
   O'Reilly, *ActionScript: The Definitive Guide*, ch. 10 "Order of Execution". So per-instance
   parameters set in `load` are visible to frame 1 and survive `if (x == undefined)` defaults.

   Consequence: CannonClip instances whose `load` sets `cannonsetup = false` (9-03-2, and 8-2
   before its keys are saved) go to frame 2 and wait there, closed. The lid child on frame 2
   (#2273, [misc-a.md §3.5](misc-a.md)) watches `_parent.cannonsetup`; once an instance
   `enterFrame` sets it, the lid plays its 132-frame opening scene and calls `_parent.play()`.
   Watched in play in Ruffle (`tools/research/ingame-probe`, cannon-9-03-2): the cannon
   reaches frame 3 132 frames after it is enabled. So the design works with load-first order.
2. (Resolved: placed BlueCoins do write `coindata`, see Review corrections.)
3. Why do 13 ShineSpriteClip level handlers write `coindata[coinnum]` when the shine never
   sets `coinnum`?
4. ~~`ToadNPC`'s default `M1Sta` returns `BP` rather than `BP()`~~ **Measured (session 3):**
   `f == true` and `f == false` are both `false` for a function `f` (`Number(f)` is `NaN`), in Ruffle
   0.8.0 and the 2023-07-16 nightly. So that default start test never passes; only placements that
   override `M1Sta` can start a conversation.
5. LockableDoor (#2480) placements pass `keytype` 1–12 equal to their `dooropenarray`; the
   sprite has no icon child that reads it. Leftover from a MainDoorClip copy?
6. SwingingShip (#2427) uses `this.diffY` (undefined) for the vertical carry. *Settled from the
   code plus a measured rule:* the ship sets `diffy` (`frame_1/DoAction.as:73`), so
   `Char._y += this.diffY` (`:110`) assigns `NaN`, which is ignored (ingame-probe
   remove-and-undefined-x), and that line never moves Mario. The horizontal carry (`diffx`, `:109`)
   works; the snap to the anchor point (`:113-116`) and ground collision still hold him on the deck.
   How visible the missing vertical carry is in play has not been watched.
7. Who drives `Rotating Triangle Ice` / `Rotating Block Plat Code` beyond their initial
   position (proxy symbols 83/7558 have no scripts; 81 only has `stop();`)? Only the parent's
   `tellTarget` writes were found.
8. The `stuffinside` value `"50coins"` (one box) and `"bluecoin"`/`"mushroom"` branches give
   nothing. Placeholder content?

## 11. Proposed names

`char_id | name | evidence`

* `2427 | SwingingShip | DefineSprite_2427/frame_1/DoAction.as:38 attaches "SwingingShipGround" into BPlatforms; children arm/bell/base; pendulum update :156-157`
* `4622 | SinkingLavaPlatform | DefineSprite_4622/frame_3/DoAction.as:4 attaches "SinkingLavaGround"; sinks by deepness while stood on (:15-52); placed only in lava courses`
* `5405 | DippingTrianglePlatform | DefineSprite_5405/frame_2/DoAction.as:29 attaches "TriangleDippingPLGround"; cosine bobbing :42-45`
* `4426 | BooKeyPickup | DefineSprite_4426/frame_1/DoAction.as: key lvl4keyA/B, "You got Boo's Key…", sets _root[key]`
* `5377 | Lvl8KeyPickup | DefineSprite_5377/frame_1/DoAction.as: keys lvl8keyA..D (also its frame labels), "You have N Bowser Keys" messages`
* `2938 | BowserKeyPickup | DefineSprite_2938/frame_1/DoAction.as: key BowserKeyA/B → BowserKey1/2, LastItemGot`
* `1001 | ShineAppearAnim | child "star" of ShineSpriteClip frame 3; DefineSprite_1001/frame_30 plays "StarAppear", frame_160 returns _parent to frame 1`
* `186 | ToadMessageBox | instance "tm" in Stats Clip (825); DefineSprite_186/frame_1/DoAction.as types _root.ToadMessage 2 chars/frame`
* `243 | RedSilverCounterHUD | in Stats Clip; DefineSprite_243/frame_1/DoAction.as picks frame 1-4 from RedCoins/SilverStars > 0`
* `955 | DoorArt | child of MainDoorClip/LDItem; DefineSprite_955/frame_1/DoAction.as: gotoAndStop(_parent.doortype)`
* `964 | DoorLockIcon | child of MainDoorClip frame 2; DefineSprite_964/frame_1/DoAction.as: gotoAndStop(_parent.keytype); label 6 "none"`
* `2832 | BreakableBoxArt | child of BreakableBox; DefineSprite_2832/frame_1/DoAction.as shows _parent frame + (blocknum-1)*25 (150 frames = 6 styles)`
* `2661 | BoxContentsIcon | instance "stuff" in BreakableBox; labels 1coin..100coins, none`
* `2275 | CannonBarrel | child of CannonClip; its clip events aim with Left/Right and Space (DefineSprite_2276_CannonClip/frame_53/PlaceObject2_2275_2/…)`
