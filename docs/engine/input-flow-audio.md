# Input, platform movement, course flow, music, camera transitions and messages

Scope: the `_root` helper library defined on root frames 2 and 3:

- `src/as/frame_2/DoAction_2.as`: math helpers, `MoveAllPlats`, `Key*` input wrappers, `ChangeFludd`
- `src/as/frame_3/DoAction.as`: `StartChar` (course instantiation), `CharCode` (per-frame course driver + camera), credits course, walk sound
- `src/as/frame_3/DoAction_2.as`: global constants and per-course config tables (music, backgrounds, zoom limits, gravity, step sound), painting exit positions, star-count messages
- `src/as/frame_3/DoAction_3.as`: camera zoom-out, damage, screen transitions, music, course loading/leaving, door table, messages, death/revive

The sprite scripts quoted below were read only to confirm how these functions are called. Unless noted otherwise, every path is relative to `src/as/`.

## 1. Overview

- The game runs at 32 fps on a 450×300 stage (`frame_3/DoAction_2.as:444-446`). Every course, including the castle hub and the level designer, runs on the root frame labelled `Courseframe` (root frame 13, `data/frame_labels.csv`).
- A course is built at runtime from library symbols named `<courseid><Layer>`, for example `1-1Platforms` and `1-1BackGFX`. The data contains 132 `…Platforms` exports (`data/sprites.csv`). `StartChar` attaches these symbols and also attaches the `Char` player clip (`frame_3/DoAction.as:28-72`).
- Per-course settings are looked up dynamically as `_root[courseid + "<Key>"]`. The keys are `Music`, `MusicIntro`, `Background`, `FarBackground`, `MidBackground`, `CloseBackground`, `Maxzoomout`, `Maxzoomin`, `Gravity` and `defaultstep`. They are filled in at `frame_3/DoAction_2.as:7-386` and read at `frame_3/DoAction.as:12-40,125-140,163-212`.
- The engine has no camera object. The view scrolls because `MoveAllPlats` moves every world layer in the opposite direction, and the world zooms through `_xscale`/`_yscale` of `_root.Course` (`frame_2/DoAction_2.as:64-101`, `frame_3/DoAction.as:226-233`).
- While a course runs, the root `onEnterFrame` calls `_root.CharCode()` every frame. Every course entry point sets this hook (for example `frame_3/DoAction_3.as:531-534`). `CharCode` calls `_root.UnpausedCharEngine()` (defined at `frame_4/DoAction.as:1`) when `PauseGame == false` (`frame_3/DoAction.as:309-313`).
- Music always plays through a single global `Sound` object, `_root.bgsong`. Voice and SFX lines use `_root.Mariosound`, footsteps use `_root.walksound`, and short one-shots use local `Sound` objects.

## 2. Input layer

### 2.1 Key wrappers (`frame_2/DoAction_2.as`)

The game stores no key state. Each wrapper polls `Key.isDown()` when it is called and returns `true`/`false`. Every wrapper except `KeyTapLEFT` and `KeyTapRIGHT` has a "Wii mode" branch that reads the mouse/pointer instead. Wii mode is a **vestigial, unreachable** control scheme. `_root.WiiMode` starts out `false` (`frame_3/DoAction_2.as:448`). Root frame 8 (`File Select`) places two buttons: `DefineButton2_9340` sets `_root.WiiMode = true; nextFrame();` and `DefineButton2_9341` sets it `false`. However, frame 8's own script ends with `nextFrame()` (`frame_8/DoAction.as:13`), so the prompt is skipped before either button can be clicked, and these are the only scripts that set `WiiMode`. If it were enabled, the `Pointer` sprite (char 33, attached as `_root.pointer`) would follow the mouse. It writes the per-frame delta to `_root.mousemoveX/Y`, draws `trail` clips and keeps `_root.MouseDown` up to date (`DefineSprite_33_Pointer/frame_1/DoAction.as:15-52`). The machinery is complete but switched off. *(Reviewed against docs/engine/boot-save-menus.md.)*

| Wrapper | Line | Keyboard keys (key code) | Wii-mode source | Main uses (evidence) |
|---|---|---|---|---|
| `KeyUP` | 102 | Up (38), A (65), S (83), D (68) | pointer near top / upward flick | jump and jump buffer (`frame_4/DoAction.as:86-94,523`); enter doors and paintings (`DefineSprite_966_MainDoorClip/frame_4/DoAction.as:8`, `DefineSprite_2645/frame_2/DoAction.as:5`); swim up |
| `KeyDOWN` | 118 | Down (40) | pointer near bottom | crouch/ground-pound/dive branch (`frame_4/DoAction.as:181,193,504`); front doors |
| `KeyLEFT` | 134 | Left (37) | pointer left of centre | walk; double-tap run (`frame_4/DoAction.as:395-430`) |
| `KeyRIGHT` | 150 | Right (39) | pointer right of centre | as `KeyLEFT` |
| `KeyTapRIGHT` | 166 | none | pointer slightly right | tap-walk (`frame_4/DoAction.as:254,470`). Returns `undefined` when not in Wii mode |
| `KeyTapLEFT` | 177 | none | pointer slightly left (tests `mousemoveX > 7`, the same sign as TapRIGHT; probably a bug) | tap-walk (`frame_4/DoAction.as:264,487`) |
| `KeyTapDOWN` | 188 | `'` (222) | none | OR'd with `KeyDOWN` at doors and when swimming (`frame_4/DoAction.as:718,738`) |
| `KeyTapUP` | 196 | `;` (186) | none | OR'd with `KeyUP` at doors and when swimming (`frame_4/DoAction.as:701,780`) |
| `KeySPACE` | 204 | C (67), Space (32) | `_root.MouseDown` | FLUDD spray/hover/rocket/turbo (`frame_4/DoAction.as:133,664,746,755`); turbo camera lead (`frame_3/DoAction.as:339`) |
| `KeyMinus` | 220 | PageDown (34), `-` (189) | none | zoom out: `CameraZoom -= 2` per frame (`frame_3/DoAction.as:240-243`) |
| `KeyPlus` | 228 | PageUp (33), `=` (187) | none | zoom in: `CameraZoom += 2` per frame (`frame_3/DoAction.as:236-239`) |
| `KeyHome` | 236 | P (80) in both branches | P | pause toggle (`DefineSprite_820/frame_1/DoAction.as:9-25`) |
| `KeySHIFT` | 252 | Shift (16) | none | cycle FLUDD nozzle (`frame_4/DoAction.as:49-67`) |
| `KeySPIN` | 260 | X (88) | none | spin attack (`frame_4/DoAction.as:648`) |
| `KeyX` | 268 | X (88) | none | menu/switch confirm, OR'd with Z/Space (`DefineSprite_7529/frame_1/DoAction.as:37`) |
| `KeyZ` | 276 | Z (90) | none | dive (`frame_4/DoAction.as:186`); advance cinema text (≈184 sites of the form `KeyZ()==true && lastframeZ!==true`); 635 references in total |

The Wii-mode thresholds use `_root.pointer` (the attached `Pointer` clip, `frame_3/DoAction.as:143`) and `_root.screensizeX`. For example, `KeyLEFT` fires when `pointer._x < 450/2 - 450/5`, or when a flick satisfies `mousemoveX < -15` (`frame_2/DoAction_2.as:138`).

### 2.2 Tap and hold logic

The wrappers report only whether a key is held. Callers build edge detection and timing themselves:

| Mechanism | Storage | Behaviour | Evidence |
|---|---|---|---|
| Jump buffer | `_root.JumpPress`, `_root.LastFrameJumpPress` | A rising edge of `KeyUP` sets `JumpPress = 7`. Otherwise it decrements by 1 each frame. A jump requires `JumpPress > 0 && KeyUP()`, so a press counts for 7 frames. `StartChar` resets both values. | `frame_4/DoAction.as:86-94,516,523`; `frame_3/DoAction.as:109-110` |
| FLUDD switch latch | Char-local `canChangeFludd`, `changeFludd` | Holding Shift produces one `changeFludd = true` frame. Releasing Shift re-arms the latch. `_root.ChangeFludd()` runs only while `attack == false`. | `frame_4/DoAction.as:49-67` |
| Double-tap run | Char-local `runtap`, `runcount` | A first press sets `runtap = "R"/"L"` and `runcount = 9`. Release changes it to `"Right"/"Left"`. A second press sets `attackFrame = "Run"`. | `frame_4/DoAction.as:395-430` |
| Tap-walk | none | `KeyTapLEFT/RIGHT && !KeyLEFT/RIGHT` selects `tapwalkspeed` (0.6) instead of `walkspeed` (1.2). These wrappers return `undefined` without Wii mode, so tap-walk only exists in the unreachable Wii mode. | `frame_4/DoAction.as:254-270,470-500`; `frame_3/DoAction_2.as:407-408` |
| Pause toggle | sprite-local `presskey`, `rewind` | A P press while unpaused sets `PauseGame = true` and plays the pause clip forward. A second press rewinds it with `prevFrame()`. Releasing P re-arms. | `DefineSprite_820/frame_1/DoAction.as:1-34` |
| Cinema text advance | caller-local `lastframeZ` | Text advances on the rising edge of Z only when `CinemaMessageFinished`. | pattern seen in about 184 sprite scripts (grep `lastframeZ`) |
| Course-select cursor | `keytimer`, `lestpressed` | Raw `Key.isDown(37/39)` with a 15-frame auto-repeat; the cursor skips stars not yet unlocked. | `frame_11/DoAction.as:58-121` |

### 2.3 `ChangeFludd` (`frame_2/DoAction_2.as:284-354`)

`ChangeFludd` runs inside `tellTarget(_root.Course.Char)` and acts only when the Char-local `changeFludd` is true. It cycles `_root.Fluddpow` through `""` → `"H"` → `"R"` → `"T"` → `""` and skips nozzles that are not available. A nozzle `n` is available if `_root.FluddArray[_root.Playinglevel][n]` is true or if the matching `_root.SaveFludd{H,R,T}` flag is true (index 1=H, 2=R, 3=T).

- From `"H"`, `"R"` or `"T"`, the cycle always reaches `""` and never wraps to H directly. From `""`, nothing happens if no nozzle is available.
- A change plays `"FluddSwitch"` on `_root.Mariosound` at `MarioVolume` (`:346-352`).
- `FluddArray` is a 12-entry array, `["",[ "",false,false,false ],…]` (`frame_2/DoAction.as:144`). Per-course unlocks set entries such as `FluddArray[Playinglevel][2] = true` (`DefineSprite_2344_RocketNozzleBox/frame_2/DoAction.as:1`). Index meaning: H = hover, R = rocket, T = turbo (hypothesis, from the nozzle box name and the `RocketBlast`/`turbospeed` constants).

## 3. Platform and layer system

### 3.1 Layer data model

`StartChar` (`frame_3/DoAction.as:28-72`) builds the following clip tree. In the table, `a` is the course id, `(b,c)` is the level point centred on screen, and `(d,e)` is the player position in level coordinates.

| Clip | Library symbol | Initial position | Visibility | `MoveAllPlats` factor | Role |
|---|---|---|---|---|---|
| `_root.FarBackground` | `_root[a+"FarBackground"]` | stage centre | visible | 0 (not moved; only rotated in credits) | sky |
| `_root.BGCourse.BG` | `_root[a+"Background"]` | (-b/10, -c/10) | visible | 1/10 | far parallax |
| `_root.MidBackground.BG` | `_root[a+"MidBackground"]` | (-b/5, -c/5) | visible | 1/5 | mid parallax |
| `_root.BGCloseCourse.BG` | `_root[a+"CloseBackground"]` | (-b/2, -c/2) | visible | 1/2 | near parallax |
| `_root.Course` | empty clip | stage centre | n/a | n/a | world container; its scale is the zoom |
| `Course.Puddle`, `Course.Ice` | `a+"Puddle"`, `a+"Ice"` | (-b,-c) | visible | 1 | surface-type hit masks |
| `Course.BackGFX` | `a+"BackGFX"` | (-b,-c) | visible | 1 | level art plus objects; holds `StartClip` |
| `Course.Platforms` | `a+"Platforms"` | (-b,-c) | `_visible:false` | 1 | solid collision mask |
| `Course.BPlatforms` | `a+"BPlatforms"` | (-b,-c) | `_visible:false` | 1 | second collision mask (hypothesis: one-way/back platforms) |
| `Course.Char` | `Char` (sprite 2086) | (d-b, e-c) | visible | 1 | player |
| `Course.Water`, `Course.Lava` | `a+"Water"`, `a+"Lava"` | (-b,-c) | Lava `_visible:false` | 1 | liquid masks |
| `Course.FrontGFX` | `a+"FrontGFX"`, or an empty clip if the symbol is missing (`:57-62`) | (-b,-c) | visible | 1 | foreground art |
| `Course.Edge` | `a+"Edge"` | (-b,-c) | `_alpha:0` | 1 | level bounds (hypothesis) |
| `Course.CamEdge` | `a+"CamEdge"` | (-b,-c) | `_alpha:0` | 1 | camera bounds |
| `Course.Enemyhurt` | empty clip | (-b,-c) | n/a | 1 | container for enemy hitboxes (hypothesis) |
| `_root.Stats` | `Stats Clip` (825) | (0,0) | n/a | n/a | HUD; hosts `Message`, `Picture` and `AreaTextClip` |
| `_root.Transition` | the transition linkage from parameter `i` | stage centre | n/a | n/a | wipe clip |
| `_root.pointer` | `Pointer` (33) | stage centre | n/a | n/a | Wii pointer |

All world layers share the same origin. Because of that, level coordinates are the same in every layer, and objects locate the player with `Char._x - Layer._x` (for example `frame_3/DoAction.as:248`). `StartChar` creates the respawn marker `BackGFX.StartClip` at the player's start position (`:68-72`). Checkpoint objects later move it; about 54 sprite scripts assign `StartClip._x/_y`, for example `DefineSprite_5378_8-3BackGFX/frame_3/.../onClipEvent(enterFrame).as:4-5`.

### 3.2 `MoveAllPlats(Yamount, Xamount)` (`frame_2/DoAction_2.as:64-101`)

- The arguments are in Y, X order.
- Both values are rounded to 0.1. The function does nothing unless one of them exceeds 0.1 in absolute value.
- It adds `(X,Y)` to the eleven world layers and to `Char`, adds 1/10 of it to `BGCourse.BG`, 1/5 to `MidBackground.BG` and 1/2 to `BGCloseCourse.BG`.
- Scrolling therefore moves the world under a fixed stage centre, and the player's screen position changes only through this function.
- `_root.Course` itself never moves after `StartChar`; only its children move.

### 3.3 Camera (inside `CharCode`, `frame_3/DoAction.as:314-436`)

- **Target.** The target is `_root.Camcenter`. It is reset to `_root.Course.Char` at the end of every frame (`:436`), so a script that wants another target must set it every frame, as `DefineSprite_2645/frame_2/DoAction.as:10-13` does for paintings.
- **Following the player.** The camera speed is `-(Char pos + offset)/Camspeed`. The vertical offset `CamYchange` is meant to ease toward 80 in the air and 50 on the ground (`:316-326`), but the update is an assignment, `CamYchange = (80 - CamYchange)/10`, not `+=`. It therefore settles at the fixed point 80/11 ≈ 7.3 (air) or 50/11 ≈ 4.5 (ground) and alternates on the way there. This is an original bug; CameraOffsetTriggers and some course scripts set it directly (see `docs/levels/notes/triggers.md` §4). A velocity lead of `-speed/4` is added (`:327-328`).
- **Following another target.** For a non-player target, the speed is `-(target + target._parent)/Camspeed` (`:334-337`).
- **Special cases:**
  - Turbo-nozzle dash: an X lead of `-Char._x/5 - xspeed` (`:339-343`).
  - `attackFrame == "Flying"`: a 1.5× velocity lead (`:344-348`).
  - `"Lava"`: slow vertical follow (`:349-352`).
- **Speed limits.** Speeds are clamped to ±`MaxCamspeed` (`:353-356`).
- **Camera-edge push-back.** This applies only when `Camspeed > 1`. If `CamEdge` hit-tests at a stage edge, the speed towards that edge is limited to 1. The function then probes up to 50 px inward from each edge and pushes the world back with `MoveAllPlats` (`:362-420`).
- **Applying the move.** Unless `_root.nullCam` is set, speeds below 1 px are zeroed and `MoveAllPlats(camYspeed, camXspeed)` is called (`:421-432`).
- **Per-frame reset.** `Camspeed = 10`, `MaxCamspeed = 1200` and `nullCam = false` are reset every frame (`:433-435`), so these overrides also last one frame.
- **Zoom.** `CameraZoom` (+/- keys) is clamped to `[Maxzoomout, Maxzoomin]`. The defaults are 50 and 200. Overrides: castle 75 (`frame_3/DoAction_2.as:123`, used as `CastleMaxzoomout`), many `C-*` rooms 100 (no zoom-out, `:124-139`), `9-07` 80 and `9-08` 100 (`:140-141`).
  - `CameraZoom2` eases towards `CameraZoom` by `round(diff)/20` per frame.
  - `coursescale2` starts at `f-100` (the entry zoom parameter) and decays through `groundFriction(x,3,1.01)`.
  - `coursescale = coursescale2 + CameraZoom2` is applied to `_root.Course`. The parallax layers scale by `(coursescale-100)/5+100`, `/2` and `/1` (`:226-233,357-361`).
- **`ZoomoutCam()`** (`frame_3/DoAction_3.as:1-7`) sets `nullCam` for the current frame, applies `coursescale2 -= 7; *= 0.9` and shifts the world down 3 px. It is called repeatedly from cinematic sprites, for example `DefineSprite_1424/frame_3/DoAction.as:6`.
- **`groundFriction(a,b,c)`** (`frame_2/DoAction_2.as:11-30`) returns `sign(a)*max(|a|-b,0)/c`.

## 4. Function reference

Notes on this table:

- "R" lists globals read and "W" lists globals written; all are `_root.` unless prefixed `Char.`.
- `StartChar`, `CharCode`, `StartCreditsCourse` and `CreditsEnterFrame` are defined without the `_root.` prefix, but they run on the root timeline, so they are root members.
- The plain helpers in `frame_2/DoAction_2.as:1-63` are also root members.

| Function | Location | Purpose | Notable globals |
|---|---|---|---|
| `radiansToAngle(a)` / `angleToRadians(a)` | `frame_2/DoAction_2.as:1`, `:6` | Convert between degrees and radians. | none |
| `groundFriction(a,b,c)` | `frame_2/DoAction_2.as:11` | Moves `a` towards 0 by `b`, then divides by `c`. Used for speed decay and zoom decay. | W: leaks the global `d` |
| `moveObject(dx,dy,mc)`, `moveObjectFromAngle(dist,deg,mc)`, `moveObjectFromRadians(dist,rad,mc)` | `frame_2/DoAction_2.as:31,36,41` | Translate a clip. | none |
| `shuffleArray(arr,n)` | `frame_2/DoAction_2.as:46` | Performs `n` random swaps. `arr.push()` with no arguments returns the length. | leaks `d,e,f,g,i` |
| `MoveAllPlats(dy,dx)` | `frame_2/DoAction_2.as:64` | Scrolls the world (§3.2). | W: positions of all `Course.*` layers and parallax `BG`s |
| `KeyUP` … `KeyZ` | `frame_2/DoAction_2.as:102-283` | Input wrappers (§2.1). | R: `WiiMode`, `pointer`, `mousemoveX/Y`, `MouseDown`, `screensizeX` |
| `ChangeFludd()` | `frame_2/DoAction_2.as:284` | Cycles the FLUDD nozzle (§2.3). | R: `Char.changeFludd`, `FluddArray`, `Playinglevel`, `SaveFluddH/R/T`; W: `Fluddpow`, `Mariosound` |
| `StartChar(a,b,c,d,e,f,g,h,i,resetmusic)` | `frame_3/DoAction.as:1` | Builds a course (§3.1), resets Char-local physics state (`:73-112`), sets up the camera and zoom, and attaches `Stats`, `Transition` (linkage `i`) and `pointer`. Selects the Mario frame (1) or Luigi frame (4) and the matching jump speed. With `resetmusic == true` it clears power-ups and starts course music (§6). The parameter `g` is never read; `CurrentPlayer` is used instead. | W: `playingcourse`, `AreaTextAppear`, `CinemaMessage(Frame)`, `TextHint`, `ToadMessage`, `gravity`, `defaultstep`, `StepSound`, `StartX/Y`, `Camcenter`, `Controll`, `CameraZoom(2)`, `coursescale(2)`, `CamX/Ychange`, `Fluddpow`(=h), `CanSwitchFludd`, `Maxzoomout/in`, `jumpspeed`, `AntiSquish`, `PlayingChar`, `playpause`, `DiveRot`, `JumpPress`; with music: `Invincible`, `Metal`, `Invisible`, `WingCap`, `PowerTimer`, `bgsong`, `SongIntro`, `SongRepeat`, `PlayingIntro` |
| `CharCode()` | `frame_3/DoAction.as:215` | Per-frame course driver: <br>• re-applies the BGM volume <br>• decrements the coin-sound throttle <br>• recomputes `StartX/Y` <br>• clamps `Power`/`WaterAmount` <br>• applies zoom <br>• converts 100 coins into +1 life (spawns `1upAnimation`) <br>• converts 5 HP coins into +1 HP (cap 8); `Invincible` refills HP every frame <br>• sets Char `tall`/`wide` hitbox sizes per player and nozzle <br>• runs `UnpausedCharEngine` if not paused <br>• runs the camera (§3.3) | R/W: `coincount`, `CharLives`, `hpcoincount`, `CharHP`, `hpcoinplay`, `lastcoinsound`, `Power`, `WaterAmount`, `Waterpercent`, `Powerpercent`, `Controll`, `Camcenter`, `currentCamX/Y`, `Camspeed`, `MaxCamspeed`, `nullCam`; R: `PauseGame`, `Fluddpow`, `CurrentPlayer` |
| `StartCreditsCourse(a,b,c,d,e,f)` | `frame_3/DoAction.as:438` | Builds a course's layers like `StartChar` does, but with no Char, Stats or music. Sets `onEnterFrame = CreditsEnterFrame`. Called from 28 credits sprites. | W: `playingcourse`, `gravity`, `defaultstep`, `PauseGame=false`, `CreditsQuiet=true`, `CreditsCamFirstFrame` |
| `CreditsEnterFrame()` | `frame_3/DoAction.as:512` | Positions, scales and rotates all layers from externally driven `CreditsCourseX/Y/ScaleX/ScaleY/Rot`. Lines 520-521 set `BGCloseCourse._y/_x` where the scale was probably meant (bug, hypothesis). | R: `CreditsCourse*`; W: `coursescale`, `currentCamX/Y = 0` |
| `RemoveCreditsCourse()` | `frame_3/DoAction.as:559` | Removes the credits layers and clears `onEnterFrame`. | W: `CreditsQuiet=false` |
| `playWalkSound()` | `frame_3/DoAction.as:570` | Plays the footstep sound `StepSound`, re-attaching only when the step type changes. Pan is `clamp(Char._x, -100, 100)`. | R: `StepSound`, `MarioVolume`; W: `playedStepSound`, `walksound` |
| `ZoomoutCam()` | `frame_3/DoAction_3.as:1` | One-frame cinematic zoom-out (§3.3). | W: `nullCam`, `coursescale2` |
| `MarioHit(a,b,c,d,e,f,g)` | `frame_3/DoAction_3.as:8` | Damage (§7.1). | R: `Char.blink`, `Invincible`, `Invisible`, `CharHP`, `playpause`, `CurrentPlayer`; W: `CharHP`, `hpcoincount=0`, `Char.hurt/attack/attackFrame/blink/xspeed/yspeed/setXspeed/setYspeed/StunTime/divewaitcount`, `Mariosound` |
| `Blackout()` / `Blackin()` / `Whiteout()` | `frame_3/DoAction_3.as:120,124,128` | Attach `Blackout` (7460) / `StarIn` (7461) / `Whiteout` (7463) as `_root.Transition` at stage centre. | none |
| `GetStarMusic1()` | `frame_3/DoAction_3.as:132` | Stops the BGM and plays the `"Star Swish"` one-shot. | W: `bgsong` |
| `GetStarMusic2()` | `frame_3/DoAction_3.as:141` | Plays the `"GetStar"` one-shot. Does not stop the previous sound first. | W: `bgsong` |
| `GetKeyMusic()` | `frame_3/DoAction_3.as:148` | Stops the BGM and plays `"mario-gotkey"`. | W: `bgsong` |
| `PaintingSound()` / `PaintingSound2()` | `frame_3/DoAction_3.as:157,165` | Play `"enter-painting"` / `"exit-painting"` on `bgsong`. | W: `bgsong` |
| `StopBGsong()` | `frame_3/DoAction_3.as:173` | Stops `bgsong` and replaces it with a fresh `Sound` that has nothing attached (silence). | W: `bgsong` |
| `StartBossMusic()` | `frame_3/DoAction_3.as:180` | Loops `"Boss Music"` (999 loops). Uses `new Sound()` with no target. | R: `MuteBGMusic`, `BgVolume`; W: `bgsong` |
| `StartBoss64Music()` | `frame_3/DoAction_3.as:190` | Plays `"Boss Music 64 - Intro"`, then loops `"… - Repeat"`. | same |
| `PlayMusicAndIntro()` | `frame_3/DoAction_3.as:209` | Restarts the current course music from `SongIntro`/`SongRepeat`. Used after a power-up ends (`frame_4/DoAction.as:1313`), on revive, and after cutscenes. | R: `SongIntro`, `SongRepeat`, `MuteBGMusic`, `BgVolume`; W: `bgsong` |
| `StartNewMusicAndIntroNoVar(a,b)` | `frame_3/DoAction_3.as:254` | Plays intro `a` then loops `b`; if `b` is undefined, loops `a`. Does **not** update `SongIntro`/`SongRepeat`, so `PlayMusicAndIntro` later restores the course song. Used for cap music (`"WingCap - Intro"`, `"MetalCap - Intro"`) and castle music. | W: `bgsong` |
| `HazymazeCaveSongChange(a)` | `frame_3/DoAction_3.as:298` | Crossfades without restarting: it reads `bgsong.position` and restarts `"HazyMazeCave-Haze"` (a==1) or `"HazyMazeCave-Rock"` at the same time offset. Clears power-ups. Called by `3-3`, `3-5` and `3-6` BackGFX (`DefineSprite_4292_3-3BackGFX/frame_2/DoAction.as:72,81`). | W: `Invincible`, `Metal`, `Invisible`, `WingCap`, `PowerTimer`, `SongIntro="None"`, `bgsong` |
| `BuoyBaseSongChange(a)` | `frame_3/DoAction_3.as:341` | Same idea for `"BuoyBaseGalaxy(Wet/Dry)-Intro/Repeat"`; respects `PlayingIntro`. **No callers** in `src/as`. | as above plus `PlayingIntro` |
| `RemoveCourse()` | `frame_3/DoAction_3.as:415` | Removes `pointer`, `Stats`, `Course`, the BG layers and `FarBackground`, and clears `onEnterFrame`. Also calls `_root.Blackout.removeMovieClip`, but `_root.Blackout` is the function (the transition clip is named `Transition`), so that call has no effect (hypothesis). | W: `onEnterFrame = null` |
| `ReturnToTitle()` | `frame_3/DoAction_3.as:427` | Resets HP, water, power, coins and star state, then `gotoAndStop("Title")`. Called from `DefineSprite_813` and the highscores screen. | W: `PlayingLevelDesigner=false`, `Fluddpow`, `Starnamenum=0`, `CharHP`, `WaterHP`, `WaterAmount`, `Power`, `newstar=false`, `LastItemGot=""`; calls `CalculateStars`, `Restartcoins` |
| `ReturnToCastle()` | `frame_3/DoAction_3.as:443` | Leaves a course for the hub (§5.4). In level-designer mode it calls `CreateLevelDesigner()` instead. | R: `PlayingLevelDesigner`, `newstar`, `LastItemGot`, `PaintingPosition`, `Playinglevel`; W: `TotalCoins = Coins`, `Playinglevel = 0`, `SongIntro/SongRepeat` |
| `StartInsideofCastle()` | `frame_3/DoAction_3.as:493` | Loads `C-1` with the `StarIn` wipe and music reset. Used for door `"inCastle"`. | |
| `StartBombombBattlefield()` | `frame_3/DoAction_3.as:503` | Loads `1-1` with `Fromwhite`. Defined only; no callers outside this file (grep). | |
| `StartHazyMazeCave()` | `frame_3/DoAction_3.as:513` | Loads `3-1` with `Fromwhite`. No callers. | |
| `StartNewCourse(level,remove,transition)` | `frame_3/DoAction_3.as:523` | Generic course entry: optionally calls `RemoveCourse`, then `gotoAndStop("Courseframe")`, `StartChar(level,0,0,0,0,100,…,Fluddpow,transition,true)` and `onEnterFrame = CharCode`. | |
| `changecourse(transition,level,camX,camY,charX,charY,resetmusic)` | `frame_3/DoAction_3.as:536` | Moves to another area: `RemoveCourse`, then `StartChar(level,a,b,c,d,100,…,transition,e)`. `e` defaults to `false`, so the music continues. 307 call sites in 83 files. | |
| `gotoCourseSelect(n)` | `frame_3/DoAction_3.as:551` | Painting entry for main course `n`: sets `Playinglevel = n`, then `RemoveCourse`, `Restartcoins`, root frame `CourseSelect`, `Fromwhite` wipe and the `"Star Swish"` sound. | W: `Playinglevel`, `bgsong` |
| `gotoMiniCourseSelect(n)` | `frame_3/DoAction_3.as:565` | As above for mini-course `n`: `Playinglevelnum = n`, `Playinglevel = n + 8`, root frame `MiniCourseSelect`. | W: `Playinglevelnum`, `Playinglevel` |
| `DoorTrasition(doorplace)` (sic) | `frame_3/DoAction_3.as:580` | Door/warp dispatch table (§5.3). | R: `WarpPipeX/Y`, `Star[39]`; W: various |
| `StartLevel1()` | `frame_3/DoAction_3.as:1234` | Loads the test course `"Level1"` (camera (1200,-500), char (1200,0), zoom 40, `Fromwhite`). No callers (grep). | |
| `PlayBGSong(song)` | `frame_3/DoAction_3.as:1244` | Reuses the existing `bgsong`: stop, attach, loop 999. Does not check `MuteBGMusic`; callers do (`DefineSprite_1001/frame_127/DoAction.as:1-4`). | W: `bgsong` |
| `PlayMessage(text)` / `StopMessage()` | `frame_3/DoAction_3.as:1251,1261` | HUD message box: `Stats.Message.gotoAndPlay(1)` with `mtext = text`, or `gotoAndPlay(7)` to close. About 60 callers, mostly door/sign clip events. | W: `Stats.Message.mtext` |
| `PlayPicture(n)` / `StopPicture()` | `frame_3/DoAction_3.as:1256,1265` | Same for `Stats.Picture.picturenum`. Used by `CodedSign` (`DefineSprite_1011_CodedSign/frame_10/DoAction.as:8`). | |
| `HitWall()` | `frame_3/DoAction_3.as:1269` | Wall bonk. Inside the Char it sets `hitwall`, `attack=true`, `attackFrame="hurt2"`, faces away from the motion direction, zeroes speed, and plays `"Mario-Squish"`. For Luigi, `Mariosound.start()` runs with no sound attached. Called from run collisions (`frame_4/DoAction.as:1134,1150`) and `BreakableBox`. | W: Char state, `Mariosound` |
| `LifeLost()` | `frame_3/DoAction_3.as:1298` | Death bookkeeping (§7.2). | R/W: `CharLives`, `TotalStars`, `newstar`, `LastItemGot`, power-up flags |
| `ReviveMario(level,x,y)` | `frame_3/DoAction_3.as:1338` | Respawn (§7.2). | |
| `AreaTextClipF(txt,frame)` | `frame_3/DoAction_3.as:1350` | Attaches `AreaTextClip` (7544) into `Stats` at (225,75) with `txt` and `frame`. The clip removes itself unless `AreaTextAppear` is true or `Starnamenum == 0` (`DefineSprite_7544_AreaTextClip/frame_1/DoAction.as:9-16`). | R: `AreaTextAppear`, `Starnamenum` |
| `StartLevelDesigner(num)` | `frame_3/DoAction_3.as:1354` | `RemoveCourse` and `gotoAndStop("LDMenu")`. `num` is unused. Called from `DefineSprite_2890/frame_100/DoAction.as:1`. | |

Non-function state initialised in `frame_3/DoAction_2.as`:

- **Physics constants** (`:403-424`): `gravity 1`, `bounce 0.5`, `IceAccel 5`, `PuddleAccel 2.2`, `walkspeed 1.2`, `Mariojumpspeed 10`, `Luigijumpspeed 11`, `RocketBlast 25`, `turbospeed 75`, `Divespeed 35`, `WaterDrownSpeed 80`, and others.
- **Volumes** (`:425-427`): `BgVolume`, `MarioVolume` and `SoundFXVolume` are all 100.
- **Player state:** `CharLives 4` (`:429`), `CharHP 8`, `WaterHP 8` (`:438-439`), `respawnblink 90` (`:428`).
- **Quality:** `QualityArray`/`Qualitynum` (`:435-437`).
- **Cheat flags** (`:453-456`).
- **Star-count messages:** `StarMessage1…63` (`:390-402`). Their display code is not in these files.

## 5. Courses and course loading

### 5.1 Course-ID scheme

Course ids are strings. They are used as prefixes for library symbols and for the config keys. All ids below have a `<id>Platforms` export in `data/sprites.csv`. Area names come from `AreaTextClipF` calls in each `<id>BackGFX` sprite (`DefineSprite_<n>_<id>BackGFX/…`).

| Pattern | Meaning | Ids present | Area text (where found) |
|---|---|---|---|
| `Castle` | castle grounds (outside) | Castle | "Castle Grounds: Outside the Castle" |
| `C-<n>[suffix]` | castle interior rooms | C-1, C-2, C-2-2, C-3, C-3-2, C-4, C-4H, C-4-SC1, C-5, C-6, C-7, C-8, C-9, C-10, C-11, C-12, C-13, C-O | C-1 "Main Hall", C-6 "Hall Staircase", C-7 "Basement", C-10 "Upper Hallway", C-12 "Star Room", C-13 "The Staircase", C-O "Castle Grounds: Backyard" |
| `1-*` | course 1 | 1-1 … 1-5 | "Bob-Omb Battlefield (Course #1)"; 1-5 "Secret of the Mountain" |
| `2-*` | course 2 | 2-1, 2-2, 2-2A, 2-3, 2-4, 2-5 | "Snowman's Land (Course #2)"; 2-5 "Inside / The Secret of the Igloo" |
| `3-*` | course 3 | 3-1 … 3-8 | "Hazy Maze Cave (Course #3)"; 3-8 "Secret of the Lake" |
| `4-*` | course 4 | 4-1 … 4-11 | "Boo's Mansion (Course #4)"; 4-11 "Secret of the Library" |
| `5-*` | course 5 | 5-1 … 5-9 | "Lethal Lava Land (Course #5)"; 5-5 "Inside the Volcano"; 5-9 "Secret of the Fortress" |
| `6-*` | course 6 | 6-1, 6-1-2, 6-2 … 6-6 | "Tall Tall Mountain (Course #6)"; 6-5 "Secret of the Mountainside" |
| `7-*` | course 7 | 7-1 … 7-6 | "Rainbow Ride (Course #7)"; 7-6 "Secret of the Triangle Tower" |
| `8-<n>` | course 8 | 8-1 … 8-16, 8-10-b | "Bowser's Castle (The Final Challange)" |
| `8-E1-*` | tutorial | 8-E1-1, 8-E1-1-2, 8-E1-2, 8-E1-2-2 | "Mushroom Kingdom (Tutorial)" |
| `8-E2-*` | first trap | 8-E2-1, 8-E2-2 | "Bowser's (First) Trap (In the Dark World)" |
| `8-E3-*` | tutorial 2 | 8-E3-1, 8-E3-2 | "Outskirts of Castle Grounds (Tutorial #2)" |
| `8-E5-*` | second trap | 8-E5-1 … 8-E5-4 | "Bowser's Second Trap (The Ancient Fortress)" |
| `9-<nn>[suffix]` | castle secret stars | 9-01 … 9-08, 9-03-2, 9-03-D, 9-10, 9-10-2, 9-11 | 9-01 "Secret of the Mushroom", 9-02 "Tropical Island", 9-03 "Jolly Roger Bay", 9-03-2 "The Cave of Empuzzlement", 9-04 "Frosty Fludd", 9-05 "Secret of the Sky", 9-06 "Thwomp's Castle", 9-07 "Peach's Garden", 9-08 "Kamek's Castle", 9-11 "A Galaxy of Stars" |
| `M<n>-*` | mini-courses | M1-1, M1-2, M2-1 … M2-3, M3-1 … M3-3 | M1 "Shifting Sand Land", M2 "Wet-Dry World", M3 "Tick-Tock Clock" |
| `K-*` | edge of the Mushroom Kingdom | K-1, K-2, K-3 | K-1 "The Edge of Mushroom Kingdom" |
| `BC-*` | Bowser course (hypothesis) | BC-1, BC-2, BC-3 | none |
| special | | `GameOver`, `LevelDesigner`, `Level1` (also `LDItem`, `LDTile` match the pattern but are designer assets) | none |

Ids that are referenced but have no layer symbols:

- `C-S`: only `Maxzoomout` and `Background` keys (`frame_3/DoAction_2.as:126,150-151`).
- `9-09`: only `Music` keys (`:105-106`).
- lowercase `level1`: door `"level1"` (`frame_3/DoAction_3.as:1225-1228`) plus the `level1…` keys at `:370-371`. AS2 in SWF 8 is case-sensitive, so this is a separate id from `Level1` (hypothesis: dead test code).

### 5.2 Indices: `Playinglevel`, `Starnamenum`, `Star[]`

- **`Playinglevel`** is the course slot:
  - 0 = hub, 1-8 = main courses, 9-11 = mini-courses (`gotoMiniCourseSelect` sets `n+8`, `frame_3/DoAction_3.as:568`).
  - It indexes `FluddArray` (12 entries) and `PaintingPosition` (12 entries, `frame_3/DoAction_2.as:389`).
  - Hub area scripts reset it to 0, for example `DefineSprite_2432_CastleBackGFX/frame_1/DoAction.as:8`.
- **Star numbering:**
  - Main courses use `Star[Playinglevel*5-5+i]` with i = 1..5 (`frame_11/DoAction.as:19,31`), giving stars 1-40.
  - Mini-courses use `Star[Playinglevelnum*3+51+i]` (`frame_12/DoAction.as:19`), giving stars 55-63.
  - Secret, tutorial and trap stars set `Starnamenum` directly in their BackGFX/entry scripts. Examples: 9-01 → 44 (`DefineSprite_2484/frame_100/DoAction.as:1`), 9-02 → 45, 9-05 → 48, 9-06 → 49, 9-08 → 51, 9-03-2 → 52, 9-10 → 53, 8-E1 → 39, 8-E3 → 41, 3-8 → 15, 4-11 → 20.
  - The names are in `StarNameArray[0..64]` (`frame_2/DoAction.as:442-570`).
- **`Starnamenum`** is the star being attempted; 0 means no star (hub). `StartChar` sets `AreaTextAppear = true` only when `Starnamenum == 0` (`frame_3/DoAction.as:4-7`). As a result, the area name appears on every hub room change, but inside a star course it appears only once.
- **`PaintingPosition[Playinglevel] = [roomId, x, y]`** is where the player reappears after collecting a star (`frame_3/DoAction_2.as:389`):

  | Slot | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Room | C-1 | C-2 | C-2-2 | C-7 | C-8 | C-10 | C-10 | C-12 | C-13 | C-3 | C-8 | C-12 |

  From this, course 1's painting is in C-2, course 3's is in the basement C-7, courses 5 and 6 are in C-10, and the mini-courses are in C-3, C-8 and C-12 (hypothesis: it assumes painting = exit point).

### 5.3 How courses are loaded

All paths end in `StartChar` and then `_root.onEnterFrame = function(){ _root.CharCode(); }`.

1. **Painting → course select.** A painting clip waits for Up while the player stands on its `box` (`DefineSprite_2645/frame_2/DoAction.as:5-15`). It then sets `Char.attackFrame = "Painting"`, pins `Camcenter` to itself, and on frame 100 calls `gotoCourseSelect(n)`.
   - Main paintings: sprites 2645→1, 2839→2, 3003→3, 3030→4, 3158→5, 3163→6, 3218→7 (each `…/frame_100/DoAction.as:1`).
   - Mini paintings: 2855→M1, 3098→M2, 3214→M3.
   - No script calls `gotoCourseSelect(8)`. Instead, the C-13 staircase background sprite sets `Playinglevel = 8` and calls `changecourse("righttransition2","8-1",0,0,0,0,true)` (`DefineSprite_3247_C-13BG/frame_276/DoAction.as:1-10`).
2. **Course select → course.**
   - The root `CourseSelect` frame (`frame_11/DoAction.as`) resets per-course flags (King Bob-omb, King Boo and switches for 4, volcano for 5: `:40-57`). Once `_root.StartCourse` is set, it plays "Mario-LetsGo" / "Luigi - Okey", attaches `Whiteout`, and after 32 frames sets `Starnamenum = Playinglevel*5-5+Starnum` and calls `StartNewCourse(Playinglevel+"-1", false, "Fromwhite")` (`:133-157`). Every main course therefore starts in area `<n>-1`.
   - `MiniCourseSelect` (`frame_12/DoAction.as:135-145`) does the same with `"M"+n+"-1"`. It presets `_root["M2-1WaterLevel"] = -200` for M2.
3. **Direct paintings.** Sprite 2484 starts `9-01` and sprite 2873 starts `9-02` through `StartNewCourse(id, true, "Fromwhite")` after setting `Starnamenum` and `Fluddpow = ""`.
4. **Doors.**
   - `MainDoorClip` (966) and `InvisibleDoor` (2282) set `_root.door = doorplace`, `Char.attackFrame = "Door"/"FarDoor"/"FrontDoor"` and `WarpPipeX/Y = placeX/Y` (`DefineSprite_966_MainDoorClip/frame_4/DoAction.as:8-30`, `frame_5/DoAction.as:6-7`).
   - The door animation sprites call `_root.Blackout()` and then `_root.DoorTrasition(_root.door)`, for example `DefineSprite_1571/frame_35` and `/frame_47`.
   - `DoorTrasition` (`frame_3/DoAction_3.as:580-1233`) is a flat if-chain of 147 door keys. Most are `changecourse("StarIn", id, camX, camY, charX, charY [,true])`. Unknown keys fall back to `C-1` at (0,0) (`:1229-1232`).
   - Special keys:
     - `"XY"`: same-course teleport to `WarpPipeX/Y` (relative to BackGFX) with a `StarIn` wipe (`:582-588`).
     - `"inCastle"` → `StartInsideofCastle`. `"outCastle"` → Castle at (0,50), zoom 150, music reset.
     - `"C-4-L"` toggles `CurrentPlayer` between Mario and Luigi (`:679-690`).
     - `"C-Opening"`: if `Star[39]` (the Mushroom Kingdom tutorial star) is set, goes to Castle (-1300,100) with `righttransition2`; otherwise goes to root frame `Intro2` (`:811-823`).
     - `"8-12-Warp"` / `"C-13-Warp"` reset the `lvl8key*` flags and set the music (`:1116-1145`).
     - `"BC-0"` → root frame `BowserBattle3` (`:1200-1204`).
     - `"8-E5-1"`, `"9-02"`, `"9-04"`, `"9-06"` also call `Restartcoins()` and clear `Fluddpow`.
   - Keys that pass `resetmusic = true` (and so start that area's own music) include `Castle-02`, `C-6-3`, `C-8-3`, `C-10-D3`, `C-O-*`, `4-11-1`, `6-5`, `7-6`, `8-2-uleft`, `8-5`, `8-10-b`, `8-10u`, `8-11*`, `8-E2-2`, `8-13`, `8-E3-1`, `8-E5-1*`, `9-02/04/06` and `M1-2`.
5. **Other `StartChar` entry points:**
   - root `GameOver` frame → `"GameOver"` (`frame_16/DoAction.as:4`)
   - level designer → `"LevelDesigner"` (`frame_5/DoAction.as:1402`)
   - cinematics → `8-16`, `BC-1`, `8-E1-1`, `9-08`, `Castle` (`DefineSprite_10379/frame_12`, `DefineSprite_10448/frame_12`, `DefineSprite_9773/frame_1051`, `DefineSprite_10363_9-08CinemaClip/frame_50`, `DefineSprite_10067/frame_436`, `DefineSprite_10249/frame_1226`)
   - root frame 10 → `8-E3-1` or `Castle` (`frame_10/DoAction.as:15,24`)

**`StartChar` parameters.** The layers are placed at `(-b,-c)` and the player at `(d-b, e-c)`. So `(b,c)` is the level point placed at stage centre and `(d,e)` is the player's level position. `f` is the entry zoom (100 = none; `coursescale2 = f-100` decays to 0). `h` is the FLUDD nozzle. `i` is the transition linkage: `StarIn`, `Fromwhite`, `righttransition2` or `lefttransition2`. Each transition clip removes itself on its last frame (`DefineSprite_7461_StarIn/frame_12/DoAction.as:2`, `DefineSprite_7449_Fromwhite/frame_11/DoAction.as:2`). `Blackout` sets `_root.starwarpframe = true` on frame 11 (`DefineSprite_7460_Blackout/frame_11/DoAction.as:1`).

### 5.4 Leaving a course (`ReturnToCastle`, `frame_3/DoAction_3.as:443-492`)

- **Not in level-designer mode.** The function resets FLUDD, HP, water, power and `Starnamenum`, sets `TotalCoins = Coins`, calls `Restartcoins`, `RemoveCourse`, goes to `Courseframe` and calls `StopBGsong`. Then:
  - If `newstar !== true`: `StartChar("Castle",0,-100,0,0,100,…,"","StarIn",true)`, which is the castle grounds.
  - Otherwise it sets `SongIntro = "None"` and `SongRepeat = "InsidetheCastleWalls"`, then spawns at `PaintingPosition[Playinglevel]` with zoom 200. Exceptions: `LastItemGot == "BowserKey1"` → `C-5` at (-450,50); `"BowserKey2"` → `C-7` at (0,0).
  - The exit is then animated by sprites 1707/2072. Their labels are `oldstar`, `gotstar`, `gotitem`, `exit`, `GameOver` and `bowserkey1` (`data/sprites.csv`), selected by `LastItemGot` (`DefineSprite_1707/frame_1/DoAction.as:25-50`). These sprites restart `"InsidetheCastleWalls"` through `StartNewMusicAndIntroNoVar` (`DefineSprite_1707/frame_126/DoAction.as:1-4`).
  - Finally `Playinglevel = 0`.
- **In level-designer mode:** `RemoveCourse` + `CreateLevelDesigner()`.

## 6. Music and sound

- **Per-course table** (`frame_3/DoAction_2.as:9-120`). `StartChar(..., resetmusic=true)` reads `_root[id+"MusicIntro"]` and `_root[id+"Music"]` (`frame_3/DoAction.as:156-213`).
  - If an intro exists (and is not `"None"`), the intro plays once, then `onSoundComplete` sets `PlayingIntro = false` and loops `Music` 999 times.
  - If there is no intro, `Music` loops.
  - `SongIntro` and `SongRepeat` are stored so that `PlayMusicAndIntro` can restart the song later.
  - Areas entered with `resetmusic` false keep the current song. An id with no `Music` key gets `attachSound(undefined)`, presumably silence (hypothesis).
  - Castle grounds has no music key, and `CastleBackGFX` frame 1 calls `StopBGsong()` (`DefineSprite_2432_CastleBackGFX/frame_1/DoAction.as:1`).

| Course id(s) | Intro linkage | Loop linkage | Line |
|---|---|---|---|
| Level1 | NSMBLandIntro | NSMBLandRepeat | 9-10 |
| K-1 | SuperMarioGalaxyPurpleCoin-Intro | SuperMarioGalaxyPurpleCoin-Repeat | 11-12 |
| C-1, C-4, C-6, C-8, C-10 | none | InsidetheCastleWalls | 13-17 |
| 1-1 | Bombomb Battlefield Intro | Bombomb Battlefield Repeat | 18-19 |
| 1-4 | none | Bombomb Battlefield Repeat | 20 |
| 1-5, 3-8, 4-11, 5-9, 6-5, 7-6, 9-04, 9-06, M3-1 | Secret Course - Intro | Secret Course - Repeat | 21-22, 30-31, 34-35, 40-41, 44-45, 48-49, 95-96, 99-100, 119-120 |
| 2-1 | Snowmans Land - Intro | Snowmans Land - Repeat | 23-24 |
| 2-6 | HazyMazeCave-Intro | HazyMazeCave-Haze | 25-26 (no `2-6` layers exist) |
| 3-1, 9-10, M2-1 | HazyMazeCave-Intro | HazyMazeCave-Rock | 27-28, 107-108, 116-117 |
| 3-6, 9-10-2, M2-3 | none | HazyMazeCave-Haze | 29, 109, 118 |
| 8-6, M1-2 | HazyMazeCave-Intro | HazyMazeCave-Haze | 56-57, 114-115 |
| 4-1 | Boos Mansion - Intro | Boos Mansion - Repeat | 32-33 |
| 5-1, 5-4, 8-5, 9-08 | Melty Molten Galaxy - Intro | Melty Molten Galaxy - Repeat | 36-39, 54-55, 103-104 |
| 6-1 | Bombomb Battlefield Intro | Bombomb Battlefield Repeat | 42-43 |
| 7-1 | Rainbow Ride - Intro | Rainbow Ride - Repeat | 46-47 |
| 8-1, 8-2, 8-7, 8-8, 8-9, 8-10-b, BC-1, 8-E2-1, 8-E5-1 | BowserTrapIntro | BowserTrapRepeat | 50-53, 58-65, 69-70, 75-76, 81-82 |
| 8-11 | none | Danger Ahead | 66 |
| 8-13, 9-03, 9-03-D, 9-03-2, 9-11 | BuoyBaseGalaxy(Dry)-Intro | BuoyBaseGalaxy(Dry)-Repeat | 67-68, 85-90, 110-111 |
| 8-E1-1, 8-E1-2-2, 8-E3-1, 9-07 | PrincessPeachesCastle-Intro | PrincessPeachesCastle-Repeat | 71-74, 79-80, 101-102 |
| 8-E2-2, 8-E5-4 | Bowsers Theme - Intro | Bowsers Theme - Repeat | 77-78, 83-84 |
| 9-01, 9-05, 9-09 | SuperMarioGalaxyPurpleCoin-Intro | SuperMarioGalaxyPurpleCoin-Repeat | 91-92, 97-98, 105-106 |
| 9-02, M1-1 | Gritzy Desert (SSBB) Intro | Gritzy Desert (SSBB) Repeat | 93-94, 112-113 |

- **Other BGM set in code.**
  - Hard-coded in `frame_3/DoAction_3.as` or the BackGFX scripts: `"BowserPlan-Intro/Repeat"` (`frame_3/DoAction_3.as:1143`, C-13), `"EndlessStairs-Repeat"` (`DefineSprite_3253_C-13BackGFX/frame_4/DoAction.as:12`).
  - Cap themes `"WingCap - Intro/Repeat"` and `"MetalCap - Intro/Repeat"` come from the cap clip events (for example `DefineSprite_2303_CapMetalCode/...:4`).
  - Boss themes: `"Boss Music"` and `"Boss Music 64 - Intro/Repeat"`.
  - Level-designer songs come from `LDSongRepeatArray` (`frame_5/DoAction.as:1491`) and the file-select song `"FileSelectSong-Repeat"` from `frame_15/DoAction.as:9`.
- **Power-ups and music.** Every music reset path (`StartChar` with reset, the song-change helpers, `LifeLost`) clears `Invincible`, `Metal`, `Invisible`, `WingCap` and `PowerTimer`. When `PowerTimer` reaches 0, the engine clears the flags and calls `PlayMusicAndIntro()` (`frame_4/DoAction.as:1305-1314`).
- **Mute and volume.**
  - `MuteBGMusic` gates every `bgsong.start` in the music helpers. `GetStarMusic*`, `GetKeyMusic`, `Painting*` and `gotoCourseSelect` ignore it.
  - `CharCode` re-applies `bgsong.setVolume(BgVolume)` every frame (`frame_3/DoAction.as:217`).
  - Voices and SFX use `MarioVolume`. `SoundFXVolume` is initialised but is not read in these files.
- **Voice/SFX linkages used here:** "FluddSwitch", "Mario - Ohhhhh", "Luigi - Faint", "Mario - Doh", "Mario - Uh", "Lugi - Owowow!" (sic), "Luigi - Wah!", "Mario-Squish", "Star Swish", "GetStar", "mario-gotkey", "enter-painting", "exit-painting", "Mario-LetsGo", "Luigi - Okey", "Explosion" (LifeLost clip), "Mario-Fall", and the step sounds "Mario-Step" (default), "step-wetwood" (4-3…4-9), "step-grass" (9-05, 9-11, M1-1) (`frame_3/DoAction_2.as:372-381`).
- **Gravity overrides:** 8-13 and 8-14 0.8; 8-15, 8-16 and 9-11 0.75 (`frame_3/DoAction_2.as:382-386`).

## 7. Damage, death, lives, revive

### 7.1 `MarioHit(dmg, blink, vy, vx, stun, sound, additive)` (`frame_3/DoAction_3.as:8-119`)

- **Guard.** The hit applies only if `Char.blink <= 0`, the player is not `Invincible` or `Invisible`, `CharHP >= 1` and `playpause == false`. The guard also has a clause `!(attack==true && attackFrame=="Fall" && attackFrame=="Respawn" && …)`. It compares one variable against four different strings with `&&`, so it is always true. It also reads the unqualified `attack`/`attackFrame` in root scope instead of the Char's (bug).
- **Effects:**
  - Sets `Char.hurt`, `blink = b` (invulnerability frames) and `CharHP -= a`, and clears `hpcoincount`.
  - If `a > 0`: halves the speeds, sets `divewaitcount = 7` and `attack = true`. The knockback is then either additive (`g == true`, frames `hurt2`/`hurt3` depending on direction) or set through `setXspeed`/`setYspeed` (frame `hurt1`).
  - If `a <= 0`: the knockback is added and no hurt state is set.
  - `e > 0` sets `StunTime`.
- **Sound.**
  - `f === "none"` makes no voice.
  - A non-empty `f` plays that linkage.
  - Otherwise a random voice plays. `random(2)+1` gives only 1 or 2, so the case-3 branches are dead.
  - At HP ≤ 0 it plays "Mario - Ohhhhh" / "Luigi - Faint" instead. The faint or death animation itself is driven by the engine in `frame_4` (not covered here).

### 7.2 Life loss and respawn

1. **Death animation.** For example `DefineSprite_1732_Mario/frame_90/DoAction.as:1-21`: `StopBGsong`, play "Mario-Fall", and call `_root.LifeLost()` on sound complete or after 160 frames. Other death clips call `LifeLost` directly (for example `DefineSprite_1727_MarioDeathGFX/frame_60/DoAction.as:1`; 12 files in total).
2. **`LifeLost()`** (`frame_3/DoAction_3.as:1298-1337`):
   - Clears power-ups and calls `StopBGsong`.
   - Not in the level designer:
     - If `TotalStars == 0` it first adds one life, so a player with no stars never loses lives.
     - It then does `CharLives -= 1`.
     - If `CharLives < 0` (game over): `CharLives = 4`, `newstar = true`, `LastItemGot = "GameOver"`, `RemoveCourse()`, `ReturnToCastle()`. The player respawns at the painting exit and sprite 1707/2072 plays its `GameOver` label.
     - Otherwise it attaches the `LifeLost` clip (7502) at stage centre.
   - In the level designer: `RemoveCourse()` + `CreateLevelDesigner()`.
3. **`LifeLost` clip (7502):**
   - frame 1: stores `lives = CharLives+1` for display, plus `saveX/saveY = Course.BackGFX.StartClip._x/_y` (the checkpoint).
   - frame 2: `RemoveCourse()`, `PauseGame = false`.
   - frame 14: plays "Explosion".
   - frame 28: `lives = CharLives`, which shows the decrement.
   - frame 59: `_root.ReviveMario(_root.playingcourse, saveX, saveY)`, then the clip removes itself.

   Evidence: `DefineSprite_7502_LifeLost/frame_{1,2,14,28,59}/DoAction.as`.
4. **`ReviveMario(level,x,y)`** (`frame_3/DoAction_3.as:1338-1349`): `gotoAndStop("Courseframe")`, then `StartChar(level,x,y,x,y,100,…,"StarIn",false)`, which centres the camera on the checkpoint and keeps the power-up state. It then sets `Char.attack = true` and `attackFrame = "Respawn"`, restarts the stored course song with `PlayMusicAndIntro()`, and sets `onEnterFrame = CharCode`. HP is not reset here (hypothesis: the `Respawn` attack frame in `frame_4` restores it).
5. **Extra lives.** Every 100 `coincount` gives +1 `CharLives` (`frame_3/DoAction.as:244-249`). `CharLives` starts at 4 (`frame_3/DoAction_2.as:429`).

## 8. Open questions

1. *(Resolved: unreachable)* Root frame 16 (`GameOver`) builds a `"GameOver"` course (`frame_16/DoAction.as:1-9`; course symbols `GameOverPlatforms` #7277, `GameOverFrontGFX` #7283, `GameOverCamEdge` #7285), but nothing can reach it:
   - No root `gotoAndStop`/`gotoAndPlay` names `"GameOver"` or frame 16. Every literal root target was listed (Title, File Select, Courseframe, LDMenu, CourseSelect, MiniCourseSelect, Intro2, BowserBattle2/3, KamekBattle2, Ending, Credits). The only `GotoLabel "GameOver"` in the P-code is on the painting-exit clips' own timelines (`src/asm/DefineSprite_1707/frame_1/DoAction.asm:95`, same for 2072).
   - The root is only advanced by `nextFrame()`/`play()` from the preloader 2111 (frame 1), intro clip 9280 (placed on root frame 6), frame 8's own `nextFrame()`, and `MenuBlackTrans` 2153. `MenuBlackTrans` is attached only by the menu clip 9536, which lives on root frame 9 and is removed at frame 10. So nothing steps from frame 15 (`LDMenu`, which starts with `stop()`) into 16.
   - The game over that players actually see is in `LifeLost` (§7.3): `LastItemGot = "GameOver"`, `ReturnToCastle()`, then the exit-painting clip plays its own `GameOver` label. Root frame 16 and its course are dead content, like root frame 25 `SecretEnding`.
2. *(Resolved from code)* The three extra course layers:
   - **`Edge`** is the bottomless-pit trigger. It is attached with `_alpha:0` (`frame_3/DoAction.as:63`). In `CharCode`, if Mario's mid-point touches it and he isn't already in a death or respawn state, `attack = true; attackFrame = "Fall"` (`frame_4/DoAction.as:1174-1178`), which is the fall-death sequence. The Level Designer draws it as a red strip below the level (`frame_5/DoAction.as:1470-1475`).
   - **`BPlatforms`** is an invisible container (`_visible:false`, `frame_3/DoAction.as:52`) for moving-platform logic. Platforms such as `MovingGreenPlatform` (#977), `GreenCirclePlatform` (#3341), `TippingLog` (#3502) and `GoonieCode` (#2331) attach their collision clips into it (e.g. `DefineSprite_977_MovingGreenPlatform/frame_2/DoAction.as:67-68`). Nothing hit-tests the layer as a whole; each attached clip does its own collision. Every course has a `<id>BPlatforms` symbol (112 in `data/symbols.csv`).
   - **`Enemyhurt`** is an empty clip (`frame_3/DoAction.as:65`) that holds short-lived `EnemyHurtBox` clips (#63, invisible, removed after `time` frames). Explosions and thrown shells attach them: Bob-omb, exploding Bob-omb, Koopa shell, Gold Bill, Kamek's triangle attack, #3707, #6738 and `frame_4`. Enemies and breakable boxes hit-test `Enemyhurt` to take damage: Goomba, Koopa, Bob-omb, Shy Guy, Cheep Cheep, Bully, Big Bully, Skeleton Goonie, `BreakableBox` and #3913.
3. *(Resolved)* The Wii-mode prompt on frame 8 is skipped by `nextFrame()`, so Wii mode is unreachable. `Pointer` would supply `mousemoveX/Y`. Was the prompt still in use in the 2009 Classic build?
4. `KeyTapUP` (`;`) and `KeyTapDOWN` (`'`) are odd bindings. Are they leftovers from a debugging layout?
5. `StartChar` sets `StartX/Y = StartClip - BackGFX` (`frame_3/DoAction.as:71-72`), while `CharCode` uses `StartClip + BackGFX` (`:220-221`). Which convention do consumers of `StartX/Y` expect?
6. *(Resolved in review)* Both door keys are used. InvisibleDoor placements set `doorplace = "8-12-Warp"` in `DefineSprite_3261_C-13FrontGFX/frame_3/PlaceObject2_2282_InvisibleDoor_15/…onClipEvent(load).as:2` and `doorplace = "C-13-Warp"` in `DefineSprite_5583_8-12BackGFX/frame_3/PlaceObject2_2282_InvisibleDoor_35/…:2`. The first draft missed them because it only searched for the literal in script frames, not in clip-event parameters.
7. *(Resolved: dead code)* `BuoyBaseSongChange`, `StartBombombBattlefield`, `StartHazyMazeCave` and `StartLevel1` occur only at their definitions (`frame_3/DoAction_3.as:341/503/513/1234`), in both `src/as` and `src/asm`, buttons and clip events included. No constant pool holds a fragment that could build these names at run time (the only `"Bombomb"` constant belongs to `KamekTriangleAttack` frame 7).
8. The config tables contain ids with no matching symbols (`C-S`, `2-6`, `9-09`, lowercase `level1`). Line `frame_3/DoAction_2.as:229` duplicates the `5-5FarBackground` assignment. Lines 226-228 next to it set `5-6Close/Mid/Background` to the 5-5 art, so 229 was almost certainly meant to be `5-6FarBackground`. **Effect (from code):** `_root["5-6FarBackground"]` stays undefined, so `StartChar` (`frame_3/DoAction.as:28`) attaches nothing as 5-6's far background; that layer is missing in 5-6.
9. Where are `StarMessage<n>` and the `Stats.Message` / `Stats.Picture` frame layouts consumed? The open/close frames 1 and 7 are inferred only from `PlayMessage` and `StopMessage`.
10. *(Resolved from code)* `FluddArray[level][1/2/3]` and `SaveFluddH/R/T` map to `"H"`, `"R"`, `"T"` in `ChangeFludd` (`frame_2/DoAction_2.as:284-316`). The nozzle sprites confirm the letters: `Hnozzle` #42, `Rnozzle` #39, `Tnozzle` #45 and the boxes `HoverFluddBox` #997, `RocketNozzleBox` #2344, `TurboNozzleBox` #2338. `Fluddpow` is only ever set to `""`, `"H"`, `"R"` or `"T"` (every write checked, including `StartChar`'s parameter, whose callers pass `""` or `_root.Fluddpow`). So the `"S"` branch at `frame_4/DoAction.as:898` never runs; it is a leftover.
