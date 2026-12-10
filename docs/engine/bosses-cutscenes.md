# Bosses, cutscenes and endings

This document covers the story cutscenes on root frames 18–25, the boss fights (Bowser ×3, the 8-12 robot,
Kamek ×2, King Bob-omb, King Boo), the ending escape, the credits and the "secret ending".

Related docs:
- Course IDs, `StartChar`/`changecourse`, the door table, music helpers and `MarioHit`: [input-flow-audio.md](input-flow-audio.md).
- The save file, `CalculateStars` and the menu "Credits" page: [boot-save-menus.md](boot-save-menus.md).
- The generic enemy pattern and Big Bully: [enemies-objects.md](enemies-objects.md) (§2.8).
- Mario's `DiveSpin`/`JumpSpin` throw states: [player.md](player.md).

All paths are relative to `src/as/`. Frame numbers are 1-based, as in the FFDec export. "pic N" is the value of
`_root.CinemaMessageFrame`: the portrait in the cinema message box.

---

## 1. Overview

### 1.1 How a cutscene is built

Every story cutscene uses the same layout:

1. **A root frame places one sprite at depth 1.** That sprite is the "cinema clip", and the next root frame
   removes it. Frames 18–25 have no DoAction of their own.
2. **The cinema clip places three things:**
   - a `Course` wrapper sprite, which holds a `Stuff` sprite that contains the actual animation and dialogue;
   - the cinema message box, sprite 646;
   - the skip button, sprite 9750.
3. **The inner `Stuff` hands control back to the cinema clip** by calling `_parent._parent.play()` or
   `_parent._parent.nextFrame()`. The cinema clip's last frame calls `_root.StartChar(...)` to start gameplay again.
   - Example: `DefineSprite_10377/frame_333/DoAction.as` → `DefineSprite_10379/frame_12/DoAction.as:3`.
4. **The skip button calls `_parent.Skip()`.** Sprite 9750 calls it when it is hovered and clicked
   (`DefineSprite_9750/frame_1/DoAction.as:21-31`). Each cinema clip defines its own `Skip`, which usually jumps to an
   `end` or `sceneN` label.

### 1.2 The cinema message box

- **Showing a line.** A frame that shows a line sets `_root.CinemaMessageFrame` (the portrait) and
  `_root.CinemaMessage`, then calls `stop()`.
- **Typing.** Sprite 646 types the text at 2 characters per frame and sets `_root.CinemaMessageFinished`
  (`DefineSprite_646/frame_1/DoAction.as:10,45`).
- **Advancing.** The frame's `onEnterFrame` waits for a rising edge of Z while `CinemaMessageFinished` is set. It then
  clears the message and calls `play()`. This is the `lastframeZ` pattern described in input-flow-audio.md §2.2.
- **Auto-advance.** Some credits lines advance on their own after 96 frames
  (`DefineSprite_10626/frame_954/DoAction.as:8`).

**Portraits (inferred from the speaker names):**

| pic | Portrait |
|---|---|
| 1 | Toad, Eddie, or plain narration |
| 2 | Kamek |
| 3 | Bowser |
| 4 | Peach (also used once for a "Koopa", `DefineSprite_6776/frame_42/DoAction.as:1`) |

### 1.3 Other shared mechanics

- **Screen shake.**
  - `_root.QuakeX` and `_root.QuakeY` are set directly.
  - `_root.RumbleNum` is read by sprite 9821 (`DefineSprite_9821/frame_1/DoAction.as:11-21`), which converts it to
    `trumble = round(sqrt(RumbleNum)+1)*1.2`.
- **Freezing Mario.** Bosses freeze Mario with `Char.attackFrame = "bosscinema"` while they talk. They show text with
  `_root.PlayMessage(...)`, not with the cinema box.
- **Boss music.**
  - `_root.StartBossMusic()` is at `frame_3/DoAction_3.as:180`.
  - `_root.StartBoss64Music()` is at `frame_3/DoAction_3.as:190`.
- **`_root.BossCheckpoint`.** Once a Kamek fight's second phase starts, this flag skips the intro on respawn
  (§3.4, §3.5).

---

## 2. Root frames 18–25

These placements come from the root-level tags of the FFDec dump. Every frame removes depth 1 and places the next
sprite there.

| Frame | Label | Placed (depth 1) | Length | Reached from |
|---|---|---|---|---|
| 18 | `Intro` | sprite 9773 | 1051 frames; labels `Scene2` (10), `end` (1049) | `frame_10/DoAction.as:4-8`: after file select, if `TotalStars == 0` (sets `CurrentPlayer="Mario"`, `CheatCastleRestore=true`) |
| 19 | `Intro2` | sprite 10067, plus static chars 2544, 2547, 2552, 2553, 2556, 2561 at depths 116–131 | 436 frames; labels `scene2` (409), `scene3` (433), `scene4` (434), `end` (436) | door `"C-Opening"` when `Star[39] == false` (`frame_3/DoAction_3.as:811-823`: `bgsong.stop()`, `gotoAndStop("Intro2")`, `RemoveCourse()`). The door is `DefineSprite_6339_8-E1-2-2BackGFX/frame_2/PlaceObject2_2282_InvisibleDoor_417`, i.e. the end of the intro course 8-E1-2-2. If `Star[39]` is already set, the same door goes to `Castle` |
| 20 | `BowserBattle2` | sprite 10259 | 23 frames | `DefineSprite_6478_8-E5-4BackGFX/frame_4/DoAction.as:6`, after the 2nd Bowser fight (§3.1) |
| 21 | `KamekBattle2` | sprite 10363 (linkage `9-08CinemaClip`) | 50 frames; label `end` (50) | `DefineSprite_3190_C-11BackGFX/frame_3/DoAction.as:20-27`: warp pipe `warp1` in castle room C-11 (sets `Fluddpow=""`, `StopBGsong()`, `BossCheckpoint=false`) |
| 22 | `BowserBattle3` | sprite 10379 | 12 frames | `DefineSprite_5750_8-15BackGFX/frame_3/DoAction.as:26` (warp1 in 8-15, entered while rising); also door `"BC-0"` (`frame_3/DoAction_3.as:1200-1204`), a warp pipe on the castle exterior (`DefineSprite_2432_CastleBackGFX/frame_1/PlaceObject2_2282_InvisibleDoor_145`) |
| 23 | `Ending` | sprite 10448 | 12 frames | `DefineSprite_5782_8-16BackGFX/frame_3/DoAction.as:31-40`, 12 frames after the final Bowser's `HP <= 0` |
| 24 | `Credits` | sprite 10706 | 4426 frames | `DefineSprite_6996_BC-3BackGFX/frame_3/DoAction.as:26`, warp1 at the end of the BC-3 escape |
| 25 | `SecretEnding` | **nothing** (only `RemoveObject2` depth 1 + `ShowFrame`) | 1 | **no caller**: no `gotoAndStop`/`gotoAndPlay` with this label or frame number exists in `src/as` |

The Credits row is unrelated to the main menu's "Credits" entry (`DefineSprite_9482/frame_1/DoAction.as:30`, which calls
`TransitionF("Credits")`). That entry is a page of the menu sprite 9536 and is covered in boot-save-menus.md.

---

## 3. Bosses

### 3.1 Bowser — `DefineSprite_5910` (animation clip `5908`)

The same Bowser object is used in three arenas. Each container sets `difficulty` in its `onClipEvent(load)`:

| Course | Container | `difficulty` | Intro text | Result |
|---|---|---|---|---|
| 8-E2-2 | `DefineSprite_6406_8-E2-2FrontGFX/frame_1/PlaceObject2_5910_1` | 1 | tail-grab tutorial (below) | key `BowserKeyA` → `BowserKey1` |
| 8-E5-4 | `DefineSprite_6479_8-E5-4FrontGFX/frame_1/PlaceObject2_5910_1` | 2 | 5 lines (below) | root `BowserBattle2` (sets `BowserKey2`) |
| 8-16 | `DefineSprite_5911_8-16FrontGFX/frame_1/PlaceObject2_5910_2` | 3 | none | root `Ending` |

The approach to 8-E2-2 is announced by the 8-E2-1 "Evil Elevator" (`DefineSprite_6384/frame_1/DoAction.as:9`): "Bwahahahahaha!! Mario,
you may have made it this far in my trap, but you'll never get past my Evil Elevator!!".

#### Setup (`DefineSprite_5910/frame_1/DoAction.as`)

- **Starting values.** `HP = 3`, `gettingbackoncourse = false` (`:12`), `tall`/`wide` 60.
- **Intro wait.** A `loopcode` waits until Mario is on the ground, then freezes him (`attackFrame="bosscinema"`) and
  plays the intro messages.
- **Messages for difficulty 1** (`:23`, `:27`):
  1. "Tough Luck! Looks like the Princess isn't here... Gwa ha ha!! Go ahead! Just try to grab me by the tail!"
  2. "A wimp like you could never dive into my tail to grab it and swing me around by pressing Right and Left
     repeatedly!"
- **Messages for difficulty 2** (`:35-53`). The second line shows the child clip `Orb`.
  1. "Hahaha!! Mario, You think by appearing here that you'd be able to stop my Master Plan!!"
  2. "I've retrieved what I needed down here, and was just about to leave when you showed up."
  3. "I was getting worried you caught onto my plan, and was trying to stop me; but of course"
  4. "your ignorance has lead you straight into another trap of mine. Now, with you here,"
  5. "I can go straight ahead to the next step in my Master Plan... which is to ..... DESTROY YOU!"
- **Difficulty 3** shows no messages.
- **End of the intro.** `end()` moves Bowser to frame 4. Frame 3 only sets `StartClip._y = -100`.

#### Main loop (`DefineSprite_5910/frame_4/DoAction.as`, 453 lines)

**Arena and camera**
- Attaches a moving `BowserGround` platform under Bowser (`:3`). It follows him (`:432-438`) and drops 1000 px while he
  is being spun.
- Camera centre is `BackGFX.camCenter` (`:11`). Zoom is 95–100 minus `max(distance/3-100, 0)` (`:13-20`).

**Idle timer**
- `idlecount++` each frame. On difficulty 2 it gets an extra `+= 0.5` (`:32-37`).
- `idlecounts = idlecount / framerate`.
- The timer resets on landing and on take-off.

**Ground behaviour** (`idlecounts > 3`, not attacking, on the ground)
- If Mario is more than 10 px behind him, Bowser turns.
- 1 in 48 per frame: a `step` toward Mario (`:234`). The step clip `5798` moves him 2 px per frame.
- Attack roll `random(9)+1` (`:251`):

  | Roll | Attack |
  |---|---|
  | 1–3 | `fire1` |
  | 4–5 | `fire2` |
  | else | `Jumping` |

- Difficulty 2 only (`:252-268`): if Mario is rising and |dx| < 200, 1/4 chance of forcing 8. A roll of 8 or more is
  re-rolled with chance 1/2.
- If Mario is above Bowser, `random(8)+1 >= 3` (6/8) forces a jump (`:273-277`).

**Air behaviour** (`yspeed < 0`, `idlecounts > 0.3`, `:295-311`): `random(4)+1`:

| Roll | Attack | Chance |
|---|---|---|
| ≤2 | `fire1air` | 50 % |
| 3 | `fire2air` | 25 % |
| 4 | `fire3air` | 25 % |

**Contact damage to Mario** (`:136-173`). `MarioHit(dmg, blink, vy, vx, stun)`; the sign of vx follows the side Mario
is on.

| Part | Call |
|---|---|
| left body | `MarioHit(1,30,-5,±7,7)` |
| right body | `MarioHit(2,30,-5,±7,7)` |
| spikes while Mario falls | `MarioHit(2,30,-9,±3,7)` |
| head (stomp) | `MarioHit(2,30,-5,±2,7)` |

**Grab** (`:195-210`)
- Trigger: `tail` hits Mario's body while Mario is in `Dive` on the ground and `blink >= 0`.
- Bowser goes to `spin`. Mario goes to `DiveSpin`, or `JumpSpin` on difficulty 3. Sound "Bowser - Grab".
- The swing and throw are run by Mario's sprites `1614` (DiveSpin) and `1637` (JumpSpin), which set Bowser to `tossed`
  (see player.md).

**Damage to Bowser.** Only a `tossed` Bowser hitting an armed bomb counts. A bomb is armed when its gfx is on frame 1.
Each hit does `HP -= 1`, sets `hurt`, and moves the bomb gfx to frame 2, so each bomb works once.

| Difficulty | Bombs | Knockback | Extra condition | Lines |
|---|---|---|---|---|
| 1, 2 | `bomb1`, `bomb2` | xspeed ±5, yspeed −7 | — | `:329-354` |
| 3 | `bomb1`…`bomb5` | xspeed `*-0.5 ∓5` clamped ±8, yspeed −4 | `gettingbackoncourse == false` | `:355-379` |

- In 8-16 the five bombs orbit the centre at radius 450, `rot += 0.004` per frame
  (`DefineSprite_5782_8-16BackGFX/frame_3/DoAction.as:5-25`).
- `tossed` and touching `BackGFX.Bomb` also sets `hurt`, but without HP loss (`:320-325`).
- 3 HP means 3 bomb hits, on every difficulty.

**Fall-off** (`:381-405`)
- Trigger: Bowser's feet touch `BackGFX.falloff`, or |X| > 1000, or Y > 1000.
- He is respawned at Y = 200, X = ±500 (±300 on difficulty 2), with yspeed −35 and xspeed ∓5 (∓3 on difficulty 2).
- It sets `shockwave = true`, so the landing triggers `Shockwave` (`:62-67`).

**Child clips of 5908** (labels 2 `step`, 5 `turn`, 6 `hurt`, 7 `recover`, 8 `fire1`, 9 `fire1air`, 10 `fire2`,
11 `fire2air`, 12 `fire3air`, 13 `spin`, 14 `charge`, 15 `Shockwave`, 16 `tossed`, 17 `Jumping`, 18 `Orb`):

| Clip | Role | Numbers |
|---|---|---|
| 5792 idle | animation speed rises as HP drops | +2 / +3 / +5 for HP 3 / 2 / ≤1 (`DefineSprite_5792/frame_1/DoAction.as:6-16`) |
| 5839 `fire1` | fireballs along the ground | count: HP 3 → 1–2, HP 2 → 1–3, HP 1 → 2–3, each +1 at chance 1/4, max 3 (`frame_1/DoAction.as:1-24`). Speed 6 / 7 / 8 by HP (`frame_16/DoAction.as:1-6`), rotation ±5 |
| 5843 `fire1air` | air fireballs | 50 % bouncing (BowserFire1 frame 2), else straight with rotation −15…+5 (`frame_7/DoAction.as:1-30`) |
| 5861 `fire2` | flame breath | "Bowser - Inhale" at f2, "Bowser - Fire" at f42. Hurts from f47 to f85: `MarioHit(2,90,0,±3,20,"none")`, pops Mario to `yspeed ≤ -16`, sets `attackFrame="Lava"` (`frame_47/DoAction.as:11-19`) |
| 5866 `fire2air` | angled fireballs | rotation −45, random bounce |
| 5871 `fire3air` | steep fireballs | rotation 70±10, speed 11, bouncing, max 2 (`frame_15/DoAction.as`) |
| 5888 `Shockwave` | landing quake | for difficulty ≥ 2: 2× `GroundShockwave` + FG/BG FX (`frame_3/DoAction.as:3-6`) |
| 5889 `Jumping` | jump at Mario | yspeed −12, X step `clamp((Bx−Mx)/40, −1, 1)`, `shockwave=true` (`frame_5/DoAction.as:6`) |
| 5827 `recover` / `defeated` | defeat sequence | see below |
| 5907 `Orb` | shows the Orb in the difficulty-2 intro | — |

**Defeat sequence (clip 5827).**
- f7: `HP <= 0` → `defeated` (`frame_7/DoAction.as:1-3`).
- f26: `attack=false; blink=-96`.
- f30: waits for Mario to land, then "Bowser: Gwaahhhhh......" and `StopBGsong()` (`frame_30/DoAction.as:15,34`).
- f31: sound "BowserKeyDrop".
- f103: `FrontGFX.defeated = true` (`frame_103/DoAction.as:3`).

**Projectile `BowserFire1`** (`DefineSprite_5706_BowserFire1`)
- Bouncing fire uses a `lifetime` of `framerate*3` (`frame_1/DoAction.as:43`).
- Every fireball is removed after `framerate*30` (`frame_2/DoAction.as:197`).
- On a bounce, speed ×0.7 (`:65-95`).

| Explosion | Call |
|---|---|
| small (f3) | `MarioHit(1,90,-3,±5,7)` |
| large "Explode9" (f4) | `MarioHit(2,90,-9,±9,7)` |
| ground (f5) | `MarioHit(1,90,-13,±3,7)` |

**After the fight**
- **Difficulty 1 (8-E2-2).**
  1. `DefineSprite_6405_8-E2-2BackGFX/frame_3/DoAction.as` waits for `FrontGFX.defeated`.
  2. Frame 110 places key sprite 2938 with `key="BowserKeyA"`.
  3. `DefineSprite_2938/frame_1/DoAction.as` sets `BowserKey1=true`, `LastItemGot="BowserKey1"` and
     `attackFrame="Key"`.
  4. `BowserKeyB` sets `BowserKey2` and shows "CONGRATULATIONS!… 2nd Bowser Key. Now the Upper Rooms of the Castle are
     unlocked!".
- **Difficulty 2 (8-E5-4).** `DefineSprite_6478_8-E5-4BackGFX/frame_3/DoAction.as:8-15` waits for
  `FrontGFX.Bowser.HP <= 0` and a count above 50. Frame 4 then jumps to root `BowserBattle2` (`frame_4/DoAction.as:6`).
  - The frame-110 key (`BowserKeyB`) placed in this BackGFX is therefore never reached.
  - `BowserKey2` is set instead by the cutscene (`DefineSprite_10249/frame_734/DoAction.as`).
- **Difficulty 3 (8-16).**
  - `DefineSprite_5782_8-16BackGFX/frame_2/DoAction.as` clears FLUDD (`CanSwitchFludd=false`, `SaveFludd*=false`,
    `Fluddpow=""`) and sets `Playinglevel=0`.
  - `frame_3/DoAction.as:31-40` goes to root `Ending` once `endcount > 11` after HP reaches 0, wherever Bowser
    is at the time.
  - The same frame moves the five bombs round a circle of radius 450 px (`rot += 0.004` a frame), outside the
    floor (x ≈ −236..239, measured), so a throw only scores if it carries Bowser past the edge. A spent bomb
    (`bombgfxN` frame 2) is back on frame 1 about 31 frames later (measured in Ruffle).
  - Bowser's body hitbox still hurts Mario while Bowser is `tossed` or `hurt`, because the guard
    `attack == false || (… || attackFrame !== "spin")` is always true.
  - The Ruffle soft-lock reported by TASVideos is not reproduced by a scripted bot in Ruffle 0.8.0 or in the
    2023-07-16 and 2024-06-13 nightlies; see `tools/research/ingame-probe/README.md` (bowser-8-16-bot) for the
    cheats the bot uses and what that leaves open.
  - In Adobe Flash Player 32.0.0.387 the fight plays out the same way. With real key presses and
    no damage or idle cheats (Mario took hits, Bowser used his shockwave), Bowser reached HP 0 at
    t=1076 and the game moved to `Ending` 12 frames later (`tools/research/flashplayer/`).

### 3.2 8-12 "robot" boss — `DefineSprite_5689` (clip `5688`) in `DefineSprite_5691_8-12FrontGFX`

Labels: `Idle`, `Talk`, `move`, `atk1`, `stomp`, `summon`, `atk2pre`, `atk2`, `hurt`, `hurt2`. `hp = 3`
(`frame_1/DoAction.as:13`).

**Intro** (`frame_1/DoAction.as:55-115`). It only plays if `_root.lvl8keyE == false`. Bowser (pic 3) says:
1. "Hahaha!! Mario, You think that you can actually stop my Master Plan!!" (`:24`)
2. "The Meteor is almost ready to launch." (`:28`)

Then `StopBGsong()` and `StartBossMusic()` (`:110`), and the AI starts at frame 3. If `lvl8keyE` is already true, the
robot moves away and advances BackGFX, FrontGFX and Platforms, so the fight is skipped.

**AI** (`frame_3/DoAction.as`)
- `diffcounter = (3 - hp) * 3`.
- An action is chosen when `aiwait >= 64 - diffcounter*2` frames (`:41-49`), i.e. every 64 / 58 / 52 frames at
  hp 3 / 2 / 1. `aicount` cycles 0–6.
- Choice:

  | Condition | Action |
  |---|---|
  | Mario within 80 px, and `aicount` not 2/4/5 | `stomp` (`:54`) |
  | otherwise | `atk1`: fireball pattern `random(7+diffcounter)+diffcounter`, capped at 18 (`:61-121`) |
  | `aicount == 2` | `atk2pre` or `move` (`:123-133`) |
  | `aicount == 4` | `summon` (`:143-145`) |
  | `aicount == 5` | `atk2pre` (`:155-157`) |

- At hp 3 the fireball pattern is 0–6; at hp 1 it is 6–18.
- Fireball types (clip 5631): 0 straight, 1 bounce, 2 homing, 3 multi-bounce (lifetime 960), 4 large.
- Patterns:

  | # | Pattern | # | Pattern |
  |---|---|---|---|
  | 0 | [0,0,0] | 10 | [3,2,2,3] |
  | 1 | [1,1] | 11 | [3,1,1,3] |
  | 2 | [2,0] | 12 | [0,1,2,3,3] |
  | 3 | [2,2] | 13 | [1,1,1,1] |
  | 4 | [1,4] | 14 | [3,4,4,3] |
  | 5 | [3,3,3] | 15 | [4,4,4,4,4] |
  | 6 | [3,2,0] | 16 | [3×7] |
  | 7 | [2,2,2] | 17 | [2×10] |
  | 8 | [4,0×9] | 18 | [1×6] |
  | 9 | [4,4,4] | | |

**Child clips**
- 5643 `summon`: `KamekTriangleAttack` Goombas and Bob-ombs from (0,−600). It spawns 4 + 2, then one every 32 frames
  until the count passes 192, plus a BlueCoin.
- 5644 `atk2pre` leads into 5647 `atk2`, a flame: `MarioHit(1,90,0,±3,20,"none")` plus `Lava`
  (`DefineSprite_5647/frame_22/DoAction.as:11-15`).
- 5634 `stomp`; 5653 `hurt`, 5687 `hurt2` (frame labels 5, 9, 10 of sprite 5688).

**Damage**
- To Mario: blade or shell contact, `MarioHit(1,90,-5,±7,7)` (`frame_3/DoAction.as:286-301`).
- To the robot: only a head stomp **during `atk2`** counts. It does `hp--` (`:306`) and plays `hurt` or `hurt2`;
  Mario bounces with yspeed −12/−9 and xspeed ±7/8.

**Defeat** (`DefineSprite_5687`, `hurt2`)

| Frame | Event |
|---|---|
| f16 | "VolcanoErupting" |
| f73 | "Explode9" |
| f127 | Bowser: "Ha that robot was just a diversion!!" |
| f132 | Bowser: "It's too late Mario; the Meteor is fully charged and ready to launch!!! Soon, it will crash into Peach's Castle and decimate the World!!! You Can Not Do Anything To Stop Me Now!!!!!" |
| f136 | `SongIntro`/`SongRepeat` = BowserTrapIntro/Repeat |
| f142 | "A Sling-Star has appeared." |
| f152 | "You can use this Warp-Pipe to return to Castle." |
| f156 | `SaveMessage` |
| f161 | `BowserKey3 = true; lvl8keyE = true` (`frame_161/DoAction.as:1-2`); this is the only place `BowserKey3` is set |

**Arena** (`DefineSprite_5583_8-12BackGFX`)
- `frame_1` sets `Starnamenum = 36` and `Fluddpow="H"`.
- `frame_2`: warp → `DoorTrasition("8-13")`.
- `frame_3` holds an `InvisibleDoor` with `doorplace = "C-13-Warp"`. This answers input-flow-audio.md open question 6:
  that door is assigned here.

### 3.3 Kamek, 9-07 "Peach's Garden" — `DefineSprite_6708` in `DefineSprite_6739_9-07BackGFX` (star 50)

**Intro** (`frame_1/DoAction.as:3-12`). If `BossCheckpoint == false`, Kamek waits for Mario to stand on the box, then
says (pic 2): "Gah! "+CurrentPlayer+" What are you doing here?!? You might mess up my Master's plans, so I'll have to
kill you now!". Otherwise he goes straight to mode `m7`. Frame 12 starts the SuperMarioGalaxyPurpleCoin music, then `m1`.

**Modes and thresholds** (`frame_14/DoAction.as:5-57`). The mode is chosen by `BackGFX.defeatedcount`:

| defeatedcount | Mode |
|---|---|
| ≥ 8 | `m2` |
| > 20 | `m3` |
| > 30 | `m5` |
| > 45 | `m7` |

- Each change summons a BlueCoin (`:85`).
- `m3` and `m5` (clip 6691) are camera moves that `nextFrame()` into `m4` and `m6`.
- The pre-checks use `>=` (`:19`, `:33`, `:47`), but the jumps use `>`.

**Enemy waves and counting**
- Enemies come from `KamekTriangleAttack` (`DefineSprite_6751_KamekTriangleAttack`) with explodetype
  Goomba / Bob-omb / small.
- Enemies spawned with `battleArena:true` add to `defeatedcount` when they die
  (`DefineSprite_2403/frame_13/DoAction.as:5`, BombombCode frame 3 `:45`).

| Clip | Mode | Wait between waves |
|---|---|---|
| 6677 | `m1` | `random(5)+4+(onscreen−defeated)*4` frames |
| 6687 | `m2`/`m4`/`m6` | `15+random(9)+(onscreen−defeated)*2`; left- and right-side patterns plus ExplodeBomb-omb rain |

**Mode `m7`** (`DefineSprite_6707`)
- f2: checkpoint plus `BossCheckpoint = true` (`frame_2/DoAction.as:3`).
- f44: "Kamek: I've wasted enough time here. So I'll leave you trapped here with my goomba's!".
- f235: `StartBoss64Music()`.
- f311: `BackGFX.gotoAndStop(5)`.

**Big Goomba** (`DefineSprite_6738`), placed on BackGFX frame 5
- `hp = 1`, `inv = true` (`frame_1/DoAction.as:14-15`). Hint: "Hint: Press Z in the air to ground pound!".
- A ground pound while `inv == false`:
  - if `hp < 3`, it plays `stomped`; clip 6732 f33 does `_parent.hp++`, the goomba grows, and a BlueCoin appears at f22;
  - otherwise it dies (`gotoAndStop(5)`, `:20-40`).
- So 3 ground pounds are needed.
- Body contact: `MarioHit(1,90,-3,±5,7)` (`:70-74`).
- It does super-jumps with a shadow; the timer advances by `random(2)+hp` (`:86`). Walk speed is `4+hp` (`:142-148`).
- On death, clip 6737 f68 calls `BackGFX.gotoAndStop(6)` (`DefineSprite_6737/frame_68/DoAction.as:3`). Frame 6 places
  the Shine with `starnum = 50`
  (`DefineSprite_6739_9-07BackGFX/frame_6/PlaceObject3_1002_ShineSpriteClip_127/CLIPACTIONRECORD onClipEvent(load).as:3`).

### 3.4 Kamek, 9-08 "Kamek's Castle" — `DefineSprite_6776` in `DefineSprite_6777_9-08BackGFX` (star 51)

The level is entered through the root `KamekBattle2` cutscene (§4.4).

**Arrival**
- BackGFX sets `Starnamenum = 51` and AreaText "Outskirts of Bowser's Castle: Kamek's Castle".
- Clip 6758 flings Mario in with a Sling Star (`CharHP = 8`). After landing, f80 → `BackGFX.Kamek.play()`.

**Kamek's frames**
- f1: if `BossCheckpoint`, go to `boss` (`frame_1/DoAction.as:2`).
- f25 is `gotoAndStop("skip"); play();` (`frame_25/DoAction.as:1`). So the monologue on f28–f34 is **never shown**:
  "I can't believe Master Bowser! … After I raised him from a baby, this is how he treats me!?!?!".
- Reachable lines:
  1. f40 Kamek: "Well, we'll see about that..."
  2. f42 Koopa (pic 4): "Who's that over there?"
  3. f84–85 Kamek: "Gah!! Mario! What are you doing here!! You may be Bowser's Enemy and Bowser may now be my Enemy, but that
     does not make you my ally! You will still perish at the might of my Magic!!!"
- f117: PurpleCoin music.
- f143: chase mode.
  - Kamek's X goes up 0.5 per frame to 2340, and the camera edge clip 6779 scrolls 0.5 per frame to 1400.
  - Summons are aimed at Mario (velocity = distance/48) and add BlueCoins (`frame_143/DoAction.as:44-62`).
  - At count ≥ 2400 FrontGFX and BackGFX go to frame 2; at ≥ 3000, Kamek goes to `boss`.

**Boss phase** (`DefineSprite_6775`)
- f2: `BossCheckpoint = true`.
- f41: "Kamek: I've wasted enough time here. So I'll leave you trapped here with my Big Bully!".
- f246: `StartBoss64Music()`.
- f295: BackGFX and FrontGFX `gotoAndStop(3)`.

**Big Bully** (`DefineSprite_6777_9-08BackGFX/frame_3/PlaceObject3_4090_BigBullyCode_550`)
- Set up with `restart=true, scale=2, bounceto 815`; X is clamped to [520, 1100].
- Its `onClipEvent(enterFrame)` sets `scale` to 2 / 2.5 / 3 at HP 3 / 2 / 1 (`:4-22`).
- The Shine (`ShineSpriteClip_542`, `starnum = 51`) appears once `bully1.deadcount > 32`.
- Big Bully AI: enemies-objects.md §2.8.

**`BossCheckpoint` reset.** It is cleared to false in C-11 (`DefineSprite_3190_C-11BackGFX/frame_3/DoAction.as:20-27`)
and in `DefineSprite_2975_C-OBackGFX/frame_3/DoAction.as:53`.

### 3.5 King Bob-omb, course 1-4 — `DefineSprite_3913` (clip `3912`) in `DefineSprite_3914_1-4FrontGFX`

Labels: `idle`, `walk`, `throw`, `grab`, `turn`, `jump`, `hurt`, `defeated`. `HP = 3` (`frame_1/DoAction.as:1`).

**Intro** (`frame_3/DoAction.as:20-39`). `PlayMessage("Mario... I remember you... You can't grab me and throw me this
time, so I'll destroy you with my bombs!!")`, then `StartBoss64Music()`, and the Edge/CamEdge clips go to frame 2.

**AI** (`frame_4/DoAction.as`)
- Turns toward Mario after 0.5 s.
- After 1 s it rolls `random(3)+1` (`:46`): throw, walk or jump.
- `throwcount > random(4)+2` forces a throw (`:58`).
- It grabs Mario within 30 px (`:102-108`).

**Child clips**
- 3767 `throw`: at f26 spawns a `BombombCode` with `exploding:true` and `xspeed = -xscale/8`.
- 3811 `grab`: at f63 tosses Mario (Dive, −5).
- 3839 `jump`: −6, with a `GroundShockwave`.

**Damage**
- To Mario: crown contact `MarioHit(1,30,5,±7,0)` (`:130-134`).
- To King Bob-omb: any `_root.Course.Enemyhurt` hit box at his sides, centre or top (`:137`) puts him in `hurt`.
  In practice that means Bob-omb explosions (enemies-objects.md §2.2, §2.19). Grabbing him does nothing, as his intro
  line says.

**Hurt and defeat** (`DefineSprite_3911`)
- f9: `HP--`. At 0 it removes his ground and goes to `fall`.
- f39: "Next...time...I'll...be...stronger..........." (`frame_39/DoAction.as:15`).
- f67: `kingBombdefeated = true`, course music 1-1 again, edges reset (`frame_67/DoAction.as:8`).

**Reward.** `DefineSprite_3711_1-4BackGFX/frame_3/PlaceObject2_1002_ShineSpriteClip_843` appears once
`kingBombdefeated` is set. The flag is cleared on course select (`frame_11/DoAction.as:42`), and the FrontGFX placement
skips the boss when it is set (`DefineSprite_3914_1-4FrontGFX/frame_3/PlaceObject2_3913_40/CLIPACTIONRECORD onClipEvent(load).as:2`).

### 3.6 King Boo, course 4-10 — `DefineSprite_933` (clip `932`) in `DefineSprite_940_4-10FrontGFX`

Labels: `shine`, `hurt`, `defeated`, `move`, `turn`, `none`. `HP = 3`. The boss is skipped if `kingBoodefeated`
(`frame_1/DoAction.as:3,12`).

**Intro** (clip 903). Knocks Mario back, opens the windows, adds a screen filter, and calls `StartBossMusic()` at f200
(`DefineSprite_903/frame_200/DoAction.as:3`).

**Damage** (`frame_3/DoAction.as:18-69`)
- To King Boo: both BackGFX windows `w1` and `w2` must be open (frames 2–11), and Mario must hit him with
  `|xspeed| > 7`, i.e. a Turbo-FLUDD ram. Then `HP -= 1` (`:39-41`), and Mario is knocked back with
  `MarioHit(0,0,-5,±7,15,"none")` (`:54-58`). The game hint reads "(Now Ram into King Boo using Turbo Fludd!)".
- To Mario: any other contact is `MarioHit(1,90,-5,±7,7)` (`:65-69`).
- King Boo's alpha is `openWindows*45+10`.

**Hurt and defeat**
- Clip 908 (`hurt`) moves him, closes the windows, and sets the FrontGFX frame from HP.
- Clip 910 (`defeated`) restarts the course music 4-1 at f77 and sets `kingBoodefeated = true` at f80
  (`DefineSprite_910/frame_80/DoAction.as:1`).

**Reward.** `DefineSprite_4531_4-10BackGFX/frame_1/PlaceObject2_1002_ShineSpriteClip_193`. The flag is cleared at
`frame_11/DoAction.as:46`.

### 3.7 Other boss-music users

- `DefineSprite_4862` (5-6 FrontGFX `lava`): rising lava. `StartBossMusic()` at count 128
  (`frame_1/DoAction.as:20`), after which the lava rises.
- Big Bully calls `StartBoss64Music()` in its own intro (`DefineSprite_4090_BigBullyCode/frame_3/DoAction.as:38`).

---

## 4. Cutscene scripts

Each line below is "frame — speaker (pic): text". All lines are on `:2` of `DefineSprite_<sprite>/frame_<f>/DoAction.as`
unless another line is given.

### 4.1 Intro (root frame 18, sprite 9773)

- `frame_1/DoAction.as`: `Skip` → `gotoAndPlay("Scene2")`.
- `frame_2`: `TotalStars = 0; Cinema = true`. `_root.Cinema` is read by `DefineSprite_6285/frame_1/DoAction.as:30`.
- `frame_10` (`Scene2`): `Skip` → `end`. `frame_64` holds an empty DoAction.
- **Text.** The only text is static, not cinema-box text:
  1. title card 9751, "Mushroom Kingdom";
  2. at f293, text 9754 inside sprite 9755: "Toad: Mario should be arriving any minute now for his Surprise Party!".
- **Placements.** Sprite 9763 at f697. The 8-E1-2 background art (6338, 6342) at f546, and 844 (8-E1-2-2CloseBG).
- `frame_1051/DoAction.as:1-9`:
  `TotalStars=0; Cinema=false; CheatCastleRestore=true;`
  `StartChar("8-E1-1",0,0,0,0,100,CurrentPlayer,"","StarIn",true); onEnterFrame=CharCode; gotoAndStop("Courseframe")`.
  Play then starts in the intro course 8-E1-1. The `C-Opening` door to Intro2 is in 8-E1-2-2; the path between the
  two was not traced (hypothesis: through 8-E1-2).

### 4.2 Intro2 (root frame 19, sprite 10067 → Course/Stuff 9938, 10014, 10065)

**Sprite 10067**
- f1: `Skip` → `scene2`, `CinemaMessageFrame=1`, `Fluddpow="H"`.
- f22: music "Danger Ahead".
- Dialogue:
  1. f319 Kamek (2): "The Airship is loaded and ready for attack, Master Bowser..."
  2. f335 Bowser (3): "Perfect... Let phase 1 of my Master Plan, the Invasion, begin!!"
- f409 (`scene2`): PrincessPeachesCastle music, `BGSpeed=0.1`, `Skip` → `scene3`. Places Course 9939, which holds
  Stuff 9938.
- f432: `stop`.
- f433 (`scene3`): `Skip` → `scene4`, holds Course 10015 / Stuff 10014.
- f434 (`scene4`): `Skip` → `end`, holds Course 10066 / Stuff 10065.
- f436 (`end`): `Restartcoins(); CharXscale=100; CheatCastleRestore=false; StartChar("Castle",80,60,80,60,100,…,"StarIn")`.

**Scene 2 — the party and the invasion (sprite 9938)**

| f | Speaker (pic) | Text |
|---|---|---|
| 240 | A Toad (1) | I just finished setting up the banners inside the Castle... |
| 256 | Peach (4) | The Cake for Mario is still sittting in the Fridge? We'll need heat it up for when Mario gets here.... |
| 271 | A Toad (1) | ......Mario is still a half-an-hour away; that should be enough time... |
| 297 | Toads on the Left (1) | No! That's not it! We're here to celebrate the day Mario defeated Bowser... |
| 317 | Another Toad (1) | But Bowser has been defeated many times already, not just once... |
| 338 | A 3rd Toad (1) | Then it's the very first time Mario squashed Bowser's Plan, not one of the many insignificant times after... |
| 382 | Toads (1) | Woah! Mario you surprised me!... |
| 502 | A Toad (1) | Well, that's kind of ironic, since this was supposed to be a surprise party for Mario... |
| 512 | Peach (4) | Mario, you always get here so fast... we weren't expecting your another 30 minutes! |
| 521 / 526 | A Toad (1) | (music fades) "What's that noise?" |
| 528 | — | music "Airship Theme" |
| 761 | Bowser (3) | Let the Invasion... BEGIN!! |
| 1232–1395 | — | `QuakeX`/`QuakeY` shakes |
| 1421 | Bowser (3) | Your Castle mine, Princess! (random quake) |
| 1521 | Bowser (3) | Kamek, get rid of Mario! |
| 1536 | Kamek (2) | ... |
| 1538 | Kamek (2) | Yes, Sir. |
| 1565–1654 | — | quakes; fade at 1771; `stop` at 1871; `_parent._parent.play()` at 1907 |

**Scene 3 — the Shine Sprite Orb is destroyed (sprite 10014)**

| f | Speaker (pic) | Text |
|---|---|---|
| 20 | — | music "Danger Ahead" |
| 50 | Bowser (3) | Here it is... The Shine Sprite Orb! |
| 52 | Bowser (3) | With this, I have control of this Castle! |
| 57 | Bowser (3) | Kamek, status report! |
| 75 | Kamek (2) | Master Bowser, the Toads have retreated, and Peach has been captured... |
| 77 | Kamek (2) | Mario is lying unconcious outside the Castle; he shouldn't wake up for a few hours. |
| 79 | Kamek (2) | The Battle has been won. |
| 97 | Bowser (3) | Perfect, everything is going according to plan... |
| 102 | Bowser (3) | Kamek, DESTROY IT NOW!!!!! |
| 145–193 | — | fade; "Airship Repeat" music at 173; quake decaying by 0.01 per frame from 175. The bouncing shards (sprite 10006) appear at 173, and sprite 10013 spawns 50 `Cinema2Scene3StarClip` (10012) at 193 |
| 338 / 372 | — | fade; "Danger Ahead" |
| 411 | Kamek (2) | The Shine Sprites will drift around aimlessly. Eventually they will be lost forever... |
| 425 | Bowser (3) | Muwahhahhaha! Then the plan should succeed. |
| 437 | Kamek (2) | What should we do with Mario? He's bound to interfere... |
| 450 | Bowser (3) | Forget about Mario, there's now way he can even get into the Castle. |
| 451 | Bowser (3) | The entire Castle is now locked up.... |
| 452 | Bowser (3) | Right now... I'll start the search for It........... |
| 472 / 493 | — | `stop`; then `_parent._parent.play()` |

**Scene 4 — Eddie wakes Mario (sprite 10065)**. f1 stops `bgsong`. The table lists every line, in order, all pic 1.

| f | Speaker | Text |
|---|---|---|
| 11 | ??? | ...Mario... |
| 59 | ??? | ...Mario... |
| 121 | ??? | Mario... Wake up! |
| 187 | ??? | Finally you're awake! |
| 188 | ??? | I've been trying to wake you up for 4 hours now! |
| 196 | ??? | My Name is Eddie! |
| 198 | Eddie | Right after Kamek got you, the battle went completely downhill. |
| 199 | Eddie | We were all outnumbered... |
| 200 | Eddie | Almost every Toad ran away, abandoning the Castle. . . |
| 202 | Eddie | Also, the Shine Sprite Orb must've been broken, since Mushroom Kingdom is now shrouded in darkness! |
| 462 | Eddie | What is it Mario? |
| 650 | Eddie | Wow, a Shine Sprite! |
| 651 | Eddie | Wait... I thought they were all lost forever! |
| 656 | Eddie | Bowser destroyed them all! |
| 659 | Eddie | Or did he? |
| 692 | Eddie | If this one was just sitting there, then that means Bowser didn't destroy them all, but just scattered them! |
| 694 | Eddie | That means that there is probably some hope for saving the Castle and rescuing Princess Peach! |
| 697 | Eddie | Come on Mario, lets go put the Shine Sprite in the Castle! |
| 761 | — | `_parent._parent.play()` → 10067 `end` |

### 4.3 BowserBattle2 (root frame 20, sprite 10259 → Course 10250 → Stuff 10249)

**Sprite 10259**
- f1: `Skip = function(){ Course.Stuff.gotoAndPlay("Scene2"); gotoAndStop(23); }`, `CinemaMessage=""`, `StopBGsong()`.
- f17: `stop`.

**Sprite 10249** (f1: `BGSpeed = 0.5`)

Part 1, Bowser (pic 3), frames 118–381:
1. f118: "...... \*pant\* .... \*pant\* ........ ... You put up a good fight....."
2. f119: "...... But none the less, just a battle won't stop my Master Plan!!"
3. f130: "....I still have the Orb of Power!!!"
4. f131: "....You see, the Final step is about to begin!!!!!"
5. f160: "....Soon, all of Mushroom Kingdom will be a smoldering pile of molten rubble...."
6. f161: "....every pitiful rock and tree shall burn and disintegrate in scorching heat...."
7. f201: "... All the worthless creatures of Mushroom Kingdom will perish amidst an engulfing pyrotechnic Inferno!!!"
8. f221: "... ... Your entire World will meet it's firey demise!!!"
9. f252–255: "The Orb of Power will grant me unimaginable magical abilities, allowing me to summon a meteor .... / ....THE
   Meteor of ULTAMITE DESTRUCTION.... / ....to crash down into Princess Peach's Castle incinerating the entire pitiful
   landscape into a raging Inferno... / ...as an Apocalyptic Explosion completely Obliterates and Eradicates the entire
   Mushroom Kingdom..."
10. f283–284: "... except for my specially fortified Castle, of which resides a defensive Force Field......." / "... ...An
    utter Extermination of the WORLD!!!!"
11. f334–337: "Then, after my Meteor purged it of all the miserable creatures it now has, my Master Race of Koopa's... /
    ...those loyal Koopa's of which were protected within my Castle... / ...will expand out and rule all of the
    Mushroom Kingdom, with me as the Supreme Ruler!!!!!"
12. f379–381: "Now, with the Orb of Power I have gotten, my dream of ruling the World will finally Succeed!! / ... ... The
    End has come, you worthless pile of pixelized sludge... / You will suffer the molten madness about to be summoned
    upon this powerless kingdom!!"

Frame events during and after part 1:
- f136: "Airship Theme" music.
- `_parent._parent.nextFrame()` at f147, f180, f237, f270, f360 and f627.
- Quakes at f397 and f594.
- f627: clips coloured by `TotalStars`.
- f628 (`Scene2`): `BGSpeed = 0.1`, `Skip` → `end`.
- f650: music stops.

**f734 — save point.** `BowserKey2 = true; stop(); DoneWithHighScores = false; attachMovie("SaveMessage")`, and it
`play()`s once `DoneWithHighScores` is set (`frame_734/DoAction.as`). This is the save prompt, `DefineSprite_7556_SaveMessage`.

**Part 2 — return to the castle** (pic 1 unless noted)

| f | Speaker | Text |
|---|---|---|
| 784 | Eddie | Mario!!! You're back!!! |
| 788 | Eddie | I was wondering why you were taking so long in that underground fortress... |
| 792 | Eddie | But I'm overjoyed that you are back and...... |
| 797 | Toad to Left | ......!!!!... You look exhausted!!! (waits for `toadrun`) |
| 802 | New Toad | ......It looks as if he just escaped from Bowser's clutches with the next Key. |
| 807 | Eddie | ... The next Key!?!?!?!? |
| 812 | Toad on the Left | .....That means that we can get to the final rooms of the Castle and save the Princess!!! |
| 819 | Toad on the Right | ....But Bowser isn't foolish enough to just leave the Princess inside her own Castle! |
| 820 | Toad on the Right | .....Bowser must've locked up the Princess inside his own castle, Bowser's Castle! |
| 821 | — | `RumbleNum = 4` |
| 859 | Eddie | .....What Was THAT!?!?!?!?! |
| 872 | — | "Airship Repeat" music |
| 874–948 | Bowser (3) | "....ATTENTION MUSHROOM KINGDOM!!!!!!!" / "....This is King Bowser, lord of the Koopa's, and soon-to-be Supreme Ruler of the World!" / "....In a few short days, you will no longer be alive!!" / "....I may have kidnapped your Dear Princess Peach...." / "....and may have taken over the Castle...." / "....but until now, I wasn't able to take over YOU!!" / "....Now that I have the Ancient Orb of Power in my Control, I have the ability to Summon a Meteor...." / "...THE Meteor of Ultamite Destruction that, in 2 days, will Crash into the Castle...." / "....exterminating the entire Mushroom Kingdom With it!" / "However, your dear Princess was wise enough to join sides with me...." / "...During the Apocalypse, she'll be at the only safe place left on this Planet, at MY Castle!!" / "Join me, or meet your DEMISE!!!!" / "......You have 2 Days left to decide............" (f948 is in `DoAction_2.as`; `RumbleNum = 0`) |
| 961 | Eddie | .......What the...... The Princess would never do that!! ("Danger Ahead" music) |
| 962 | Eddie | ...She'd never betray the Toads or Mushroom Kingdom! |
| 963 | Another Toad | ....What is this talk about a Meteor?!?!!! |
| 964 | The Same Toad | .......Meter of Ultamite Destruction?!?!?!?!?!? |
| 965 | A 3rd Toad | ....Oh My Goomba!! WE'RE ALL GONNA DIE!!! |
| 966 | Eddie | .......We have to join Bowser!!! |
| 967 | 2nd Toad | .........NO!!! Everyone!! WE have to run around in Circles!!!! |
| 968 | Eddie | EVERYBODY CALM DOWN!!!!!! |
| 969 | Eddie | ......I'm sure that Bowser is just making all that stuff up.... |
| 974–992 | — | quakes, then `stop` |
| 1008 | A Toad | AAAHHH!!! |
| 1009 | Another Toad | ...Then what was that, Eddie!!!.. |
| 1016 | Eddie | .....Well, even if the Meteor isn't a bluff, we have Mario on our side..... |
| 1017 | Eddie | .....Mario can stop Bowser before any harm is done!! |
| 1024 | Toad to Right | ......But didn't you hear Bowser?!?!? He has this Orb of Power or something!! |
| 1031 | Toad to Left | .... Even I don't think Mario is that good!! |
| 1032 | Toad to Left | ........ I'll take refuge at Bowser's Castle, just in case!!!! |
| 1042 | Eddie | ....We don't need you, you COWARD!!! |
| 1045 | Eddie | ....Grrr.....But now, how are you supposed to reach Bowser?!? |
| 1052–1054 | Toad | ....The guards at the gate around Bowser's Castle would let in a Toad or Goomba... / ....but if Mario shows up, they would obviously refuse to let him in... / ....Mario is Bowser's archenemy; Bowser would never let Mario get that close to stopping him. |
| 1062 | Eddie | ....Sneak him in?... |
| 1070–1073 | Toad to Left | ....No... Just last month, me and my family went to on a vacation to Bowser's Castle... / ......it's utterly impossible to sneak in.... / .... They have guards around every corner and every gate.... / .....The only way in is through the air; far above the gates and towers.... |
| 1080 | Eddie | .....Then we must find a different way to get into Bowser's Castle.... |
| 1089 | Toad to Right | .....The Sling Star!!!! |
| 1097–1100 | "Edie" (sic) | .....Yes!!! / .....We can use the Super Sling Star that is locked in the uppermost tower!! / .....Mario will then be able to fly over all those obstacles!! / Mario, we must hurry and get enough Shine Sprites to undo the spell and reach the Sling Star!! |

f1226: `Restartcoins(); StartChar("Castle",450,80,450,80,100,…,"StarIn")`.

### 4.4 KamekBattle2 (root frame 21, sprite 10363 "9-08CinemaClip")

**Sprite 10363**
- f1:
  - `Skip` → `end` (the P-code twin shows `GoToLabel "end"`); `BGSpeed = 0.5`;
  - places Course 10264 (Stuff 10263), the message box 646 and the skip button 9750;
  - f1–16 run a fade (sprites 7478–7480).
- f17: `stop`, music "Melty Molten Galaxy".
- f18: places 10358, a flashback.
- f32: `stop`.
- f50 (`end`): `StartChar("9-08",0,0,0,0,100,…,"lefttransition2",true)`. Gameplay continues in §3.4.

**Sprite 10263** (Kamek on rotating platform 5285; all pic 2), f90–f99:
1. "I can't believe Master Bowser!!!!! ...!!! .. !!"
2. "I have helped Bowser in devising his Master Plan, or technically, my Master Plan!!"
3. "I helped him when he needed to borrow my Magic to create the Airship, and command all the forces for him!!! ...."
4. "And I practically told him where the Orb of Power is! And this is how he repays me?!?!?!??!"
5. "He has kicked me out of his high ranking officers..... in other words, he Fired his teacher!!"
6. "@#$%%#@@ I should've known Bowser couldn't handle that much Power..."
7. "The Orb of Power must've posessed him; he's trying to destroy the entire planet!!"
8. "Not just take it over, but actually blow it up with that Meteor he's planning on summoning!!"
9. "I raised him from a baby!! That's it, Bowser!!!! I will defeat you!"
10. "You have always treated me like scum, and now you're gonna get it!"

At f102 it calls `_parent._parent.play()`.

**Sprite 10358 (flashback)**
- f1: music fades by 5 per frame.
- f20: "Yoshis Island Kameks Theme".
- Dialogue:
  1. f30 Kamek (2) (`:3`): "YOU! Your n-n-not welcome HERE!!! Yoshi, please hand OVER THE BABY!"
  2. f99 Kamek (2): "Oh, dear... / What to do... / Young Master Bowser awakes..."
  3. f102 Bowser (3): "Kamek, it's too noisy in here!! / I want to go sweepy-byyye!!!"
- f289: `stop(); _parent.play()`.

### 4.5 BowserBattle3 (root frame 22, sprite 10379 → Course 10378 → Stuff 10377)

**Sprite 10379**
- f1: `rex = 0; rey = -300`; clears the message.
- f11: `stop`.
- f12: `Fluddpow=""; CharHP=8; StartChar("8-16",0,-250,0,-350,100,CurrentPlayer,Fluddpow,"Fromwhite")`
  (`frame_12/DoAction.as:1-3`). This leads to the final fight (§3.1, difficulty 3).

**Sprite 10377**
- f136: `StopBGsong()`. f141: "Danger Ahead".
- Bowser (3), f243–255:
  1. "...So you finally arrived..."
  2. "Too bad, Mario, the Meteor is just minutes away from crashing into the planet!!"
  3. "I was worried that you were too weak to reach me...."
  4. "....But I'm glad you've arrived!"
  5. "Now, with all the Magic of Kamek's and the Orb of Power within me..."
  6. "....I can settle our bitter rivalry once and for all!!!"
- f283: `stop`.
- f285: `SongIntro`/`SongRepeat` = "Super Mario Galaxy Bowser Battle 2 - Intro"/"- Repeat", `PlayMusicAndIntro()`.
- f333: `SongIntro = SongRepeat`; `_parent._parent.play()`.

### 4.6 Ending (root frame 23, sprite 10448 → Course 10447 → Stuff 10446)

**Sprite 10446**
- f1: `StopBGsong()`.
- Dialogue and events:

| f | Speaker (pic) | Text / event |
|---|---|---|
| 314 | Peach (4) | Thank You, Mario, for saving me... |
| 317 | Peach (4) | Now that Bowser has been destroyed, we can save Mushroom Kingdom. |
| 323 | — | `RumbleNum = 8` |
| 336 | — | "Danger Ahead" |
| 352 | Peach (4) | Ahhh!! What is going on?? |
| 365 | Kamek (2) | Hold On Mario!!!! (`RumbleNum = 3`; Z-wait at f400 with `RumbleNum = 2`) |
| 403 | Kamek (2) | Normally, Bowser would never want to destroy the entire planet! He just wants to rule it! |
| 405 | Kamek (2) | The Orb of Power has taken control of him! |
| 407 | Kamek (2) | It's Orb of Power that wants the world to be destroyed forever! |
| 409 | Kamek (2) | And now that the meteor is close enough, theres no way to stop it! |
| 411 | Kamek (2) | \*gasp\* That's it!! We will reverse Bowser's force field! |
| 413 | Kamek (2) | Then the explosion of the meteor will be trapped in Bowser's Castle... |
| 415 / 470 | — | fade; `stop` |
| 473 | Kamek (2) | There. We need to get out of here fast! The whole place will start to explode! |
| 476 | Kamek (2) | I'll offer you and Peach a ride out of here. |
| 508 | — | "Super Mario Galaxy Bowser Battle - Intro/Repeat", `RumbleNum = 8`; 518 `RumbleNum = 3` |
| 1023 | — | `_parent._parent.play(); RumbleNum = 0` |

**Sprite 10448, f12.** `Fluddpow=""; CharHP=8; StartChar("BC-1",0,0,0,0,100,…,"Fromwhite")`.

**Escape route (gameplay)**
1. `DefineSprite_6892_BC-1BackGFX`: frame 1 clears FLUDD and sets `Playinglevel = 0`. Frame 3's warp calls
   `changecourse("lefttransition2","BC-2")`.
2. `DefineSprite_6931_BC-2BackGFX` frame 3 → BC-3.
3. `DefineSprite_6996_BC-3BackGFX/frame_3/DoAction.as:26` → root `Credits`.

### 4.7 Credits (root frame 24, sprite 10706)

**Sprite 10706**
- f1: `CinemaMessageFrame=1; CinemaMessage=""; Star[36]=true; CalculateStars(); SaveFile();`
  (`frame_1/DoAction.as:1-5`). Star 36 is `StarNameArray[36] = "The Final Battle"` (`frame_2/DoAction.as:514`), so
  finishing the escape is what awards and saves that star.
- f1–17: places Course 10627 (Stuff 10626) and a fade. f18: `stop`. Stuff 10626 later restarts the clip (below).
- f30 (`frame_30/DoAction.as:1-32`): starts the scrolling credit-course backdrops and syncs the timeline to the song:
  - `StartCreditsCourse("1-1",…)`;
  - each frame it computes
    `frame = (1 - (endtime - (starttime+position)) / (endtime - starttime)) * 4562`
    from `_root.bgsong.position` and `duration`, and calls `nextFrame()` until `_currentframe` catches up;
  - if the song stalls (no progress, or NaN) for more than 32 frames, it advances one frame at a time;
  - when the song ends it calls `play()`.
- Credit course swaps. Each is `RemoveCreditsCourse(); StartCreditsCourse(id,…)`; for the functions see
  input-flow-audio.md §4 (`frame_3/DoAction.as:438/512/559`).

  | Frame | Course |
  |---|---|
  | 30 | 1-1 |
  | 342 | 1-2 |
  | 695 | M1-1 |
  | 1030 | 9-01 |
  | 1340 | 2-1 |
  | 1483 | 2-4 |
  | 1655 | 3-5 |
  | 1945 | 9-05 |
  | 2258 | 4-1 |
  | 2498 | M2-3 |
  | 2640 | 5-3 |
  | 2880 | 5-4 |
  | 3080 | 6-2 |
  | 3331 | 6-4 |
  | 3478 | M3-1 |
  | 3640 | 9-11 |
  | 3787 | 7-3 |
  | 3962 | BC-3 |
  | 4111 | (removed) |

- Credit text: depths 673–680 hold a new graphic every ~25–30 frames (chars 10628–10693, f30–f4141). Nearly all are
  vector shapes (converted text), so the names are not in the decompiled data.
  - The one real text is `DefineText` 10650 at f1483: "Rips from Super Mario 64: Various Textures - Raccoon Sam,
    Sound Effects - The Trasher546 …".
  - The full list of names has not been extracted.
- f4142: `onEnterFrame = null; play()`. It places Course 10695 (Stuff 10694) and the "The End" picture 10697. 10694
  f330 calls `_parent._parent.play()`.
- f4166: `stop`.
- f4168: "The End" text (`DefineText` 10698 inside sprite 10699).
- **f4241: sprite 10704, the 64-star check** (`DefineSprite_10704/frame_1/DoAction.as:1-8`):
  - `if (TotalStars >= 64) gotoAndStop(3) else gotoAndStop(2)`.
  - Frame 2 keeps shape 10701 on screen and starts sound 10702.
  - Frame 3 removes shape 10701 and starts sound 10703.
  - So a 64-star save gets a different sound and image after "The End". What the two sounds are is not identified
    (they have no export name).
- f4426: `swapDepths(-314); _root.gotoAndStop("Title")`.

**Ending epilogue (Stuff 10626, inside 10627).** It runs while 10706 waits at f18.
- f1: `RumbleNum = 2`, rising by 0.016 per frame.
- f347: song cleared, `StopBGsong()`.
- f457: `RumbleNum = 15`, decaying ×0.97 per frame, then ×0.95 from f504. f558: `RumbleNum = 0`.
- f629: `_parent._parent.nextFrame(); BGSpeed = 0.1`.
- Dialogue:
  1. f815 Kamek (2): "Bowser's Castle has been obliterated, yet nothing else is scathed."
  2. f861 Kamek (2): "I have helped you save Mushroom Kingdom; however, that doesn't mean we aren't enemies..."
  3. f871 Kamek (2): "Until we meet again, Mario.... Good-bye...."
  4. f914 Eddie (1): "Yay!!!! WE DID IT!!!"
  5. f940 A Toad (1): "Congratulations, Mario, I didn't think you could've done it, but you did."
  6. f950: music "Super Mario 64 Ending Theme" (`bgsong.start(0,1)`, played once).
  7. f954 Another Toad (1): "Hey! How about we have that Party now?" (auto-advance after 96 frames)
  8. f968 Peach (4): "I have the cake already made, let's go inside and enjoy..." (auto-advance after 96 frames)
  9. f1174 Peach (4): "Mario! Are you coming?..." (auto-advance after 96 frames)
- f1318: `_parent._parent.play()`. This resumes 10706 from f18, so f30 starts the credits courses timed to the Ending
  Theme.

---

## 5. Endings and unlock conditions

- **Normal ending.** The only path to the credits is:
  1. beat 8-16 Bowser → root `Ending`;
  2. BC-1 → BC-2 → BC-3 → root `Credits`;
  3. this sets `Star[36]` and saves.

  The route there is:
  - `BowserKey1` (8-E2-2);
  - `BowserKey2` (8-E5-4 / BowserBattle2);
  - `BowserKey3` (8-12);
  - then the Sling Star and Kamek's Castle (9-08);
  - 8-15 warp → `BowserBattle3` → 8-16.

  Other gates on the way, per the castle scripts:
  - C-12 door: `TotalStars >= 32 && CurrentPlayer == "Mario"`
    (`DefineSprite_3221_C-12BackGFX/frame_1/PlaceObject2_2480_7/CLIPACTIONRECORD onClipEvent(load).as:5`).
  - C-13 "endless stairs": they loop while `TotalStars < 32 || CurrentPlayer == "Luigi"`, unless `CheatCastleUnlock`
    (`DefineSprite_3253_C-13BackGFX/frame_4/DoAction.as:6`).

- **"Secret ending".** Root frame 25 `SecretEnding` is **empty** and **unreachable**: no script jumps to it, and it
  places nothing.
  - The only all-stars check in the ending is sprite 10704 (`TotalStars >= 64`, §4.7), which only swaps a sound and
    image after "The End".
  - `TotalStars` reaches 64 at most (`CalculateStars`, boot-save-menus.md; `CheatAllShines` forces 64).
  - Other high-star gates elsewhere: castle cannon `CannonClip_81` needs `TotalStars >= 63`
    (`DefineSprite_2432_CastleBackGFX/frame_1/PlaceObject2_2276_CannonClip_81/CLIPACTIONRECORD onClipEvent(enterFrame).as:3`);
    other cannons need 50 (sprites 9307, 9811, 10018).
- **Star Coins.** No script in the ending or credits path reads `TotalStarCoins` or `StarCoin[]`.
- **Course-select shine groups.** `DefineSprite_762/frame_1/DoAction.as:11-24` lights the "story" Shine group when
  `Star[39]`, `[41]`, `[50]`, `[51]` and `[36]` are all set:
  - 39 "Mushroom Kingdom",
  - 41 "Mushroom Kingdom 2",
  - 50 "Peach's Garden",
  - 51 "Kamek's Castle",
  - 36 "The Final Battle".

---

## 6. Open questions

1. **`SecretEnding` (frame 25)** is empty with no caller. It is perhaps a cut feature or a placeholder for a later
   version (hypothesis).
2. **8-16 bomb damage.** *Resolved (session 3): the flag is reset from Mario's side. The JumpSpin throw (sprite 1637, `frame_24/DoAction.as:26-28`) sets Bowser's `attackFrame = "tossed"` and `gettingbackoncourse = false`. So a throw arms him, and he is hurt only if he meets a bomb before he lands; landing disarms him again. In Ruffle a toss into `bomb1` takes HP 3 → 2 and switches `bombgfx1` to frame 2 (`tools/research/ingame-probe`, bowser-8-16-bombhit). The original text below was wrong about "never reset".* On difficulty 3, a bomb only damages Bowser if `gettingbackoncourse == false`. The flag is
   set to true at every landing (`DefineSprite_5910/frame_4/DoAction.as:69`) and on fall-off (`:383`), and is never
   reset. The P-code confirms the only `false` push is in frame 1. If Bowser ever stands on a platform in 8-16, he
   would become immune. Possibly his own `BowserGround` never registers under his probe there, so he counts as
   airborne (hypothesis). This needs a runtime check.
3. **`BackGFX.Bomb.hitTest(0,0,false)`** (`DefineSprite_5910/frame_4/DoAction.as:320`) tests the stage point (0,0)
   against a `Bomb` clip; no clip named `Bomb` was confirmed in the arenas. What is it for?
4. **8-12 periodic summon.** `DefineSprite_5583_8-12BackGFX/frame_1/DoAction.as` reads
   `_root.Course.FrntGFX.Bowser.hp`. Both the path (typo `FrntGFX`) and the name (the robot is not named `Bowser`)
   are wrong, so the summon every 288 frames never fires. This looks like a bug.
5. **8-E5-4 BackGFX frame 110** (key `BowserKeyB`) is never reached, because frame 4 leaves for `BowserBattle2`.
   `BowserKeyB`'s own message ("2nd Bowser Key …") is therefore never seen; is this dead content?
6. **9-08 monologue** (`DefineSprite_6776` f28–f34) is skipped by `gotoAndStop("skip")` at f25. It was probably
   superseded by the `KamekBattle2` cutscene, whose text is similar (hypothesis).
7. **9-07 mode checks** use `>=` in the pre-check but `>` in the jump (`DefineSprite_6708/frame_14/DoAction.as:19-57`),
   so `defeatedcount == 20 / 30 / 45` triggers the BlueCoin/pre-check one kill early. The intent is unclear.
8. **Sounds 10702 and 10703** (64-star check after "The End") have no linkage names; their content is unidentified.
   Shape 10701 was not rendered.
9. **Credits names** are vector shapes (chars 10628–10693) and were not transcribed.
10. **`BC-0` warp pipe** (`CastleBackGFX` `InvisibleDoor_145`) has no visibility condition in its own `onClipEvent`.
    What gates access to it (e.g. the Sling Star / 8-15 route) has not been traced.
11. **Speaker portraits.** The mapping (pic 1–4) is inferred from speaker names, not from the art of sprite 646.
