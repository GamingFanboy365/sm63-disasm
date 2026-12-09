# Enemies and interactive objects (`*Code` sprites)

Scope: the enemy/object behaviour sprites whose export name ends in `Code`, plus
`EnemyHurtBox` (63), `ThwompClip` (5383), `FlameTowerClip` (3544),
`SkeletonGoonieBone` (4656) and the child animation sprites that they drive.
All paths are relative to `src/as/`. Line numbers refer to the FFDec AS2 export.
Display-list facts (which child sprite sits at which frame/label, and instance
names such as `clip`, `body`, `head`, `eye`) come from the SWF tag stream via
`tools/swfindex.py`'s parser, not from the `.as` files. They are given as
"(display list)".

Coordinate conventions used below:

* `_root.Course.Char` is Mario. `Char._xscale = -100` means facing **right** and `+100`
  means facing **left** (`frame_4/DoAction.as:234-246`).
* Positive `yspeed` means moving down. Gravity is `_root.gravity` (1 by default, `frame_3/DoAction_2.as:403`).
* The frame rate is 32 fps (`_root.framerate = 32`, `frame_3/DoAction_2.as:444`). Every timer below counts frames.

---------------------------------------------------------------------------

## 1. Common object pattern

### 1.1 Frame layout of a `*Code` sprite

Most walking enemies (Goomba, Bob-omb, Shy Guy, Koopa, Penguin, Bully,
Cheep Cheep, Skeleton Goonie) have three frames:

| Frame | Contents |
|---|---|
| 1 | `DoAction.as`: parameter defaults (`if(x == undefined) x = …`), `restartvars()`, `saveX/saveY`, coin slot registration. `DoAction_2.as` (when present): movement helpers (`Moveright`, `Moveleft`, `HitTest`, `MakeSound`). Child `clip` (the animation container) is placed at depth 1 (display list). |
| 2 | Nothing. This is a one-frame delay. |
| 3 | Hit-box children `body`, `head`, `eye` (char 921 or 2411) are placed (display list). `DoAction.as` does `stop()` and installs the per-frame `onEnterFrame` AI loop. |

Big Bully adds an intro frame: frame 3 is the boss intro and frame 4 is the AI loop.
Ghost has its init and loop on frame 3. Goonie, Butterfly, Pendulum and
ExplodeBomb-omb run everything from frame 1.

Hypothesis: the empty frame 2 and the frame-3 loop make sure that
`onClipEvent(load)` parameters set by level timelines are applied, and that the
hit-box children exist, before the AI starts.

**Parameterisation.** Hand-made levels place the sprites on `*BackGFX`/`*FrontGFX`
timelines and override defaults in `onClipEvent(load)` (for example,
`DefineSprite_6797_9-10BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_576/CLIPACTIONRECORD onClipEvent(load).as`).
A survey of all placed instances found these overrides:

* Koopa: `State="Flying"` ×230, `underwater=true` ×54, `State="Shell"` ×33.
* Shy Guy: `State="Flying"` ×245.
* Goomba: `scale=2` ×37.
* Penguin: `State="Flying"` + `walkspeed=0` + `WalkDistance=0` ×69.
* Cheep Cheep: `idlespeed` and `chasespeed` values, `scale=2`, and `hungry=false` ×13.
* Bully: `AiGround=false` ×13.
* Bob-omb: `tumble/exploding/xspeed`, so that some start already lit.
* Thwomp: `mariowait=true` ×35.

The Level Designer spawns the same symbols with `attachMovie` and an init
object (`frame_5/DoAction.as:1834-1989`). Item ids 51–81 match the names in
`DefineSprite_8972_LDMenu/frame_1/DoAction.as:255-258`:

* 51 Goomba, 52 Huge Goomba (`scale:2`), 53 Mini Goomba (`scale:0.5`)
* 54/55 Shy Guy and Flying Shy Guy
* 56/57/58 Koopa, Flying Koopa and Koopa Shell (always `underwater:true`)
* 59 Bob-omb
* 60 Bully, 61 Big Bully (`restart:true, scale:2`)
* 62 Cheep Cheep, 63 Mega Cheep (`scale:2, chasespeed:0.7, idlespeed:3`)
* 64/65 Boo and Big Boo (`GhostCode`)
* 66/67 Penguin and Flying Penguin
* 68 Goonie, 69/70 Skelegoon and Wingless Skelegoonie (`frame:"run", runspeed:3`)
* 72 Butterfly, 77 1-up
* 78–81 caps (`Time` = item field 3)
* Thwomp is id 44 (`frame_5/DoAction.as:1753-1774`). Flame Tower is id 45 (`frame_5/DoAction.as:1775-1833`). Pendulum ("clock") is id 20/21 (`frame_5/DoAction.as:1667-1674`).

### 1.2 Shared variable names

| Variable | Meaning |
|---|---|
| `xspeed`, `yspeed` | velocity in px/frame. It is added to `_X/_Y` once per frame. |
| `scale` | size multiplier. It is re-applied to `_xscale/_yscale` every frame. Impulses are usually divided by it. |
| `wide`, `tall` | half-width and height of the probe box used for wall and `Enemyhurt` tests. |
| `frame` | the label passed to `clip.gotoAndStop(frame)` at the end of the loop. |
| `State` | the high-level state in later enemies (`Walk`/`Flying`/`Tumble`/`Shell`/`Squish`). |
| `air` | not on ground. |
| `tumble`, `powerhit`, `hurt`, `bounce` | knock-back/death flags. See §1.5. |
| `seeing`, `see` | the `eye` clip overlaps Mario. `see` is set only on the first frame of sight. |
| `movedirection`, `randomnum`, `WalkDistance` | patrol direction and a counter. The direction flips when the counter exceeds `WalkDistance`. |
| `saveX`, `saveY`, `restartvars()` | spawn point and the reset function used for respawning. |
| `coinnum`, `coinappear` | index into the per-course coin-collected array. See §1.6. |
| `deadcount` | frames spent dead. It is used by the respawn test. |
| `battleArena`, `attached` | set by boss spawners (Kamek). In that mode the enemy is removed and counted instead of respawned. |
| `distancevolume`, `panX`, `soundclip` | positional audio. The volume is `100 - min(100, dist/100*15)` and the pan is `-(camX - x)/2`, clamped to ±100 (`DefineSprite_2412_GoombaCode/frame_3/DoAction.as:19-34`). |

### 1.3 Activation and terrain

**Activation.** The loop runs only when `_root.PauseGame == false`. Several
objects also require `_root.playpause == false`, and the object must be within
a camera window of `|camX - x| < R` and `|camY - y| < R`. The radius `R` is:

* 600: Goomba, Bob-omb, Koopa, Bully, Cheep, Thwomp, Flame Tower
* 1000: Shy Guy, Penguin, Skeleton Goonie, 1-up
* 500 × 600: Big Bully

Ghost, Goonie, Butterfly and Pendulum have no radius.

**Terrain** is tested with point `hitTest`s against `_root.Course.Platforms`
(solid), `BPlatforms` (jump-through), `Water` and `Lava`. The point is
converted to stage coordinates with `x*coursescale/100 + _parent._x*coursescale/100 + Course._x`.
The pattern is the same everywhere:

* fall if the feet point is not in ground
* `while` loops push out of the floor (`_Y-1`), the walls (`_X±wide`, `_Y-tall/2`) and the ceiling
* snap down to ground (`_Y+3`)

See `DefineSprite_2412_GoombaCode/frame_3/DoAction.as:193-290`.

`_root.groundFriction(a,b,c)` moves `a` toward 0 by `b`, then divides by `c`
(`frame_2/DoAction_2.as:11-28`).

**Edge probing.** `Moveright`/`Moveleft` (in `frame_1/DoAction_2.as`) scan points
ahead of the enemy:

* x offset `Xspot2 + xspeed*7`, where `Xspot2` runs from 15 to <30 in steps of 10 (Goomba)
* y offset from -5 to 30, with a growing step

If no Platforms/BPlatforms pixel is found, or the scan reaches Water first, the
enemy treats the edge as a cliff. It then reverses or turns instead of
accelerating (`DefineSprite_2412_GoombaCode/frame_1/DoAction_2.as:1-51`).

### 1.4 Finding Mario

* **Line of sight**: the invisible `eye` clip (char 2411) is hit-tested against
  `_root.Course.Char.charClip.body` (`DefineSprite_2412_GoombaCode/frame_3/DoAction.as:39`).
  Sprite 2411 hides itself, rotates randomly on frame 13 ("looking around"), and
  locks at frame 20 while `_parent.seeing` is true (`DefineSprite_2411/frame_1/DoAction.as:1-9`,
  `frame_13`, `frame_20`). The eye's scale is reset to `1/scale` every frame, so
  the vision cone does not grow with the enemy. Bob-omb narrows it to 40% width
  and Bully to 50%.
* **Distance**: Cheep Cheep (Euclidean), Ghost (dx/dy) and Thwomp (`|dx| < Xrange`, Mario below).
* **Contact**: the enemy's `body` or `head` against Mario's `charClip.body`, `.feet`
  or `.head`. Mario's FLUDD spray uses `charClip.water` or `charClip.frame.water`.

### 1.5 How interactions are detected

| Interaction | Test (Goomba as reference) |
|---|---|
| **Stomp** | `head.hitTest(Char.charClip.feet) && Char.air && Char.yspeed > 0` (`…GoombaCode/frame_3/DoAction.as:181`). No enemy checks `attackFrame == "Ground"`, so a ground pound is just a stomp (no special case found). |
| **Contact damage** | `body.hitTest(Char.charClip.body)`, Mario not diving (`attackFrame=="Dive" && |xspeed|>0.3`), not Turbo-dashing, and the enemy not tumbling. The enemy then calls `_root.MarioHit(...)` (`…GoombaCode/frame_3/DoAction.as:170-180`). |
| **Dive attack** | `body.hitTest(Char.body) && Char.attackFrame=="Dive" && Char.attack && |Char.xspeed|>1`. The enemy tumbles and takes Mario's x speed (`:66-76`). |
| **Turbo FLUDD ram** | `body.hitTest(Char.body) && |Char.xspeed|>=7 && KeySPACE() && Power>=100 && WaterAmount>0 && Fluddpow=="T"` (`:159-169`). |
| **FLUDD spray / Spin** | `body` or `head` overlaps `charClip.water` or `charClip.frame.water` (`:113-158`). If `Char.attackFrame=="Spin"`, the push is ±20/scale away from Mario. Otherwise the spray pushes 3/scale in Mario's facing direction. With `Fluddpow=="T"` (or `"H"` while diving), it pushes 6/scale the opposite way, because the jet points backwards. |
| **EnemyHurtBox** | The probe points `(_X±wide, _Y-tall/2)` are tested against `_root.Course.Enemyhurt` (`:77-112`). If both sides hit, the enemy pops up (`yspeed -= 1.4/scale`, random x). If one side hits, it is pushed ±12/scale away (Goomba/Bob-omb), ±9 (Shy Guy), ±5 (Koopa, Cheep) or ±6 (Bully). |
| **Water / Lava** | The enemy's origin point is tested against `Course.Water` or `Course.Lava`. Most enemies die. Bully only dies in lava. |

**`_root.Course.Enemyhurt`** is an empty clip created per course
(`frame_3/DoAction.as:65-67`, and again for the credits course at `:501-503`). It
is scrolled with the level by `MoveAllPlats` (`frame_2/DoAction_2.as:98-99`).
Anything that should damage enemies attaches an `EnemyHurtBox` (char 63) into
it. The box is invisible and removes itself after `time` frames
(`DefineSprite_63_EnemyHurtBox/frame_1/DoAction.as:1-14`). Sources:

* Bob-omb explosion: 35×50 or 30×30, 6 frames
* ExplodeBomb-omb: 30×30, 6 frames
* sliding Koopa shell: 15×15, 1 frame
* Mario's Invincibility star: 60×100, 3 frames, every frame while `_root.Invincible` (`frame_4/DoAction.as:1301-1304`)
* Gold Bill, Kamek's triangle attack and some others (not covered here)

**`_root.MarioHit(a,b,c,d,e,f,g)`** (`frame_3/DoAction_3.as:8-`):

* **Guard.** Nothing happens unless `Char.blink <= 0`, `!Invincible`, `!Invisible`,
  `CharHP >= 1` and `!playpause`. The guard also contains an always-true
  sub-clause `!(attack && attackFrame=="Fall" && attackFrame=="Respawn" …)`,
  which reads unqualified `attack` and `attackFrame`, so it has no effect.
  Metal Mario is *not* exempt.
* **Damage.** `a` is subtracted from HP and `b` becomes `blink` (invulnerability frames).
  * If `a > 0`: Mario's speed is halved and `divewaitcount = 7`. Then either
    `g==true` (add `c,d` now, animation `hurt2`/`hurt3`) or set
    `setYspeed=c`/`setXspeed=d` with animation `hurt1`.
  * If `a == 0`: `c,d` are just added to Mario's speed, which gives a pure shove.
* **Stun.** `e` becomes `StunTime`.
* **Sound.** If `f` is `""` or undefined, a random "Doh"/"Uh" plays. If `f` is a
  name, that sound plays. If `f` is `"none"`, there is no sound.

Typical enemy contact is `MarioHit(1,90,-5,±7,7,"")`: 1 HP, 90 frames of blink, and a knock of (±7, -5).

### 1.6 Spawning, coins, removal and respawn

**Coin slot.** On init, each coin-giving object (Goomba, Bob-omb, Shy Guy,
Cheep Cheep, 1-up, and also breakable boxes) increments
`_root.Course.coincountnum` and takes it as `coinnum`. This is skipped when
`attached == true`. The flag `_root["coindata"+playingcourse][coinnum] == 1`
means "already collected". The coin is dropped once by attaching `GoldCoin`
(`bounce:true`) to `_root.Course.BackGFX` at the enemy's position minus 12
(Cheep: minus 4), and then setting the flag. Defeated enemies therefore never
drop a second coin, even after they respawn. Hypothesis: the slot index is
stable only because objects are instantiated in the same order every visit.

**Death and removal.** A defeated enemy shows its death label. The death
animation's last frame calls `_parent._parent.removeMovieClip(...)` in only
three places: Goomba in `battleArena` (`DefineSprite_2403/frame_13/DoAction.as:3-7`)
and the Bob-omb explosions (`DefineSprite_3320/frame_13/DoAction.as:3`,
`DefineSprite_3335/frame_15/DoAction.as:3`). Hypothesis: `removeMovieClip` has no
effect on timeline-placed instances (negative depth), so in normal levels the
corpse just stops.

**Respawn.** When the enemy is off-screen, `deadcount` and the spawn point are
checked, and `restartvars()` moves the enemy back to `saveX/saveY`:

* Goomba: off-screen and (`deadcount > 30` or spawn point off-screen) (`…GoombaCode/frame_3/DoAction.as:441-453`)
* Shy Guy, Koopa, Bob-omb, Bully: (`deadcount > 30` or self off-screen) **and** spawn point off-screen

Respawn never happens in `battleArena`.

---------------------------------------------------------------------------

## 2. Per-object notes

### 2.1 Goomba — `DefineSprite_2412_GoombaCode`
Scripts: `frame_1/DoAction.as` (init), `frame_1/DoAction_2.as` (Moveright/Moveleft), `frame_3/DoAction.as` (loop).
Children:

* `clip` = 2406, with labels Idle/jump/Walkright/Walkleft/Squish/tumble
* `body`/`head` = 921
* `eye` = 2411

**Defaults** (`frame_1/DoAction.as:1-28`):

* `scale` 1, `walkspeed` 0.5, `WalkDistance` 100, random starting `movedirection`
* hit box `wide = 10*scale`, `tall = 25*scale` (`:39-40`)

**Movement:**

* Moveright/Moveleft do `xspeed ±= walkspeed` when ground is ahead.
* Friction is `groundFriction(xspeed,0.3,1.1)` (`frame_3/DoAction.as:416-419`), which gives a steady walk speed of about 2 px/f (derived).
* Clamps: |x| ≤ 15 and -10 ≤ y ≤ 10. Above 7, y speed is damped ×0.9 (`:407-414`).
* Gravity is +1 then ×0.98 (`:195-198`).

**AI:**

* **Patrol.** `randomnum++`. The direction flips when `randomnum > WalkDistance` (`:332-355`). A cliff or wall also flips it (`frame_1/DoAction_2.as:108-120`, `frame_3/DoAction.as:247-282`).
* **First sight.** Plays "Goomba-Attention" and hops (`yspeed=-5`) (`:41-52`, `:356-367`).
* **While seeing.** Walks toward Mario if |dx| > 20 (`:317-331`).

**Damage and knock-back:**

* **Contact:** `MarioHit(1,90,-5,±7,7,"")` (`:170-180`).
* **Stomp** (`:181-187`): Mario `yspeed=0`, `hurt=bounce=true`, and the frame becomes `Squish` (sprite 2403). Sound "Goomba-Stomped".
* **Tumble** (§1.5 sources). `powerhit` is set when |xspeed/(scale/2)| exceeds a threshold:
  * Dive: 17
  * Turbo ram: 25
  * spray: 9
  * one-sided hurt box: 10
  * two-sided hurt box: |yspeed/(scale/2)| > 5
* **Tumble resolution** (`:211-241`). When landing with |y| + |x/2| > 11, or once |x| < 2, `tumble` ends. A `powerhit` tumble then dies (`hurt=true`). A wall hit at >7 px/f with `powerhit` also kills it, with ±90° rotation (`:252-281`). Rotation follows `tumblerot += xspeed*3`.
* **Water or lava** at the origin kills it (`:188-192`, `:291-297`).

**Squish sequence** (sprite 2403):

* **Frame 1.** Forces Mario into `attackFrame="EJump"` and pins him on top of the Goomba (`DefineSprite_2403/frame_1/DoAction.as:1-47`).
* **Frames 4/6/8.** Holding UP sets `Char.landtime=2`.
* **Frame 8.** Plays "Goomba-Die".
* **Frame 9.** Launches Mario (`DefineSprite_2403/frame_9/DoAction.as:14-33`) with `yspeed -= 8`. This is 10 if UP was held at the stomp (`landtime 1`) and 12 if UP was pressed during the squish (`landtime 2`). If Mario was not in EJump, it is 9.
* **Frame 12.** Drops the coin (`DefineSprite_2403/frame_12/DoAction.as:1-8`).
* **Frame 13.** Stops. In battle arenas it increments `BackGFX.defeatedcount` and removes itself.

The squish only launches Mario when `bounce` is true. A lava, water or powerhit death has no bounce.

**Animation helpers:**

* 2370 (jump) advances to the falling pose when `yspeed > 0`.
* 2386/2395 (walk) are pause-aware and play "Goomba-Walk" or "Goomba-Walk2" at frames 4/5 when `distancevolume > 60` or `> 30`.
* 2405 and 2406 are `stop()`.

### 2.2 Bob-omb — `DefineSprite_3337_BombombCode`
Scripts: `frame_1/DoAction.as`, `frame_1/DoAction_2.as`, `frame_3/DoAction.as`.

Children:

* `clip` = 3336, with labels Walkleft/Walkright/tumble/explode/explode2
* `eye` = 2411
* `body` = 921

There is no `head`, so the stomp test does not exist. References to `this.head` resolve to undefined.

**Defaults** are as for the Goomba, plus `explodetimer=0`, `exploding=false` and `coinappear` (`frame_1/DoAction.as:1-65`).

Because of `if(tumble == false && attached !== true)`, `saveX` and `restartvars` are defined only for normal spawns (`:66-107`). A Bob-omb placed with `tumble=true` has no respawn function. Several level instances are placed with `tumble/exploding` already set.

**Edge probe** differences (`frame_1/DoAction_2.as`):

* It scans down to y = 100 with step +2, instead of 30.
* With `AiGround == false && exploding`, it keeps walking off ledges (`:37`, `:91`).
* While lit, it adds an extra `walkspeed/3`.

**AI:**

* **Fuse.** When the eye first sees Mario, `exploding=true` and "fuse-lite" plays, then "fuse-loop" repeats (`frame_3/DoAction.as:372-384`, `:458-467`). It chases like a Goomba while it sees Mario.
* **Timer.** `explodetimer++` each frame. The colour shifts toward red with a `sin(t³/700)` blink (`:468-475`). At `explodetimer >= 96` (3 s) it explodes:
  * "Explosion" sound
  * `EnemyHurtBox` 30×30 at `(_X, _Y-15)` for 6 frames
  * `frame = explode`, or `explode2` if airborne (`:476-501`)
* **Death by `hurt`.** A powerhit landing or wall hit (`:250-293`, including a floor push-out at |x| > 3) or water (`:195-199`) sets `hurt`, which explodes it immediately with a 35×50 box at `(_X, _Y-25)` (`:303-333`). Lava sets `frame="explode"` directly, with no hurt box (`:513-516`).
* **Contact while unlit-or-lit.** A shove only, `MarioHit(0,0,0,±3,0,"none")`. The Bob-omb itself is pushed by Mario's x speed / 3 (`:182-194`).
* **Explosion hurts Mario.** If the `explode` hit box inside the explode animation (char 921 named `explode` in sprite 3320) overlaps Mario: `MarioHit(2,90,-7,±5,10,"Mario-Squish",true)` (`:517-527`).
  * Hypothesis: `explode2` (sprite 3335) has no `frame`-named child, so the airborne explosion never damages Mario directly, only through the hurt box.
* **Coin.** Dropped when `frame` is explode/explode2 and `coinappear`. In a battle arena it counts `defeatedcount` (`:35-50`).
* **Clamps.** -12 ≤ y ≤ 9, |x| ≤ 10 (`:436-439`).
* **Cleanup.** After the explosion, `deadcount >= 30` → reset (`:529-539`). The explode animations remove the clip on their last frame (3320 f13, 3335 f15).

Fuse visuals:

* 3306 and 3282 skip a frame while `exploding`.
* 3291 shows the fuse length, with `gotoAndStop(round(explodetimer/10))`.

### 2.3 ExplodeBomb-omb (thrown bomb) — `DefineSprite_4699_ExplodeBomb-ombCode`
Script: `frame_1/DoAction.as`. Children: `clip` = 4698 (tumble, Explode) and `body` = 921.

**Spawners:**

* `DefineSprite_4677/frame_51/DoAction.as:3` with `xspeed 10..14, yspeed -2..-5`
* `DefineSprite_4677/frame_145/DoAction.as:3`
* `DefineSprite_6687/frame_179/DoAction.as` and `frame_426/DoAction.as` (rain from above)

Hypothesis: these are boss attacks.

**Flight:**

* It spins at `xspeed/2` deg/frame and falls with `yspeed += gravity` (damped ×0.9 above 7).
* It moves in up to 6 sub-steps of `(|x|+|y|)/5 + 1` (`:126-179`).

**Triggers.** It explodes (`explode=true`) on any of these (`:32-47`, `:142-177`):

* touching Platforms ahead in its direction of travel (8 px below/above, 7 px sideways)
* a push-out from Platforms, Lava or Water (sets `rotation` 0/±90/180 for the blast orientation)
* `explodetimer >= 96` (`:116-125`)

The enemy reactions (hurt box, FLUDD, Turbo ram) only redirect it.

**Explosion** (`:181-219`):

* "Explosion" sound
* `EnemyHurtBox` 30×30, 6 frames
* the same Mario damage as Bob-omb, `MarioHit(2,90,-7,±5,10,"Mario-Squish",true)`
* sprite 3320 removes the clip at frame 13

It has no coin and no respawn.

### 2.4 Shy Guy — `DefineSprite_3377_ShyGuyCode`
Scripts: `frame_1/DoAction.as`, `frame_1/DoAction_2.as`, `frame_3/DoAction.as`. `clip` = 3376 (Idle/Walk/Jump/Tumble/Flying/Squish).

**Defaults** (`frame_1/DoAction.as:1-53`):

* `State` "Walk" (saved as `savestate`), `walkspeed` 2, `airspeed` 1
* `WalkDistance` 75, `IdleTime` 50, `randomWalkDistance` 3, `randomIdleTime` 2
* `wide = 7*scale`, `tall = 25*scale`

**States:**

* **Walk** (`frame_3/DoAction.as:20-62`). It alternates walking and idling:
  * Walking: `randomnum += random*3+1` per frame; when it exceeds 75 the Shy Guy goes idle.
  * Idling: friction `(0.5,1.2)` and `randomnum += random*2+1`; past 50 it turns and walks.
  * Movement is `xspeed += (±walkspeed - xspeed)/5` (`frame_1/DoAction_2.as:37-41`), then `xspeed *= 0.95` (`frame_3/DoAction.as:89-92`). This settles at about 1.58 px/f (derived).
  * Walls flip the direction (`:288-319`).
* **Flying** (`:63-88`): `xspeed += (±airspeed - xspeed)/5`, and the direction flips every `WalkDistance` frames. No gravity is applied in this state (`:258-287` only handles Walk/Tumble).
* **Tumble.** Entered on:
  * Dive or Turbo ram: thresholds 17 (flying), 23 (walking) and 14 (already tumbling) (`:95-129`)
  * FLUDD or Spin: threshold 21 (`:130-174`)
  * any `Enemyhurt`, which always sets `powerhit` (`:213-245`)

  On ground it uses x ×0.9. A landing with `yspeed > 3 && powerhit` gives Squish. Once |x| < 3 it returns to Walk (`:262-273`). A wall at |x| > 3 with powerhit gives Squish, with rot ±90 (`:298-318`).
* **Squish.** Water or lava when not flying (`:246-257`). Also a stomp on a walking Shy Guy (`:185-190`, sets `bounce`).

**Stomping a flying Shy Guy** (`:175-184`):

* Mario: `yspeed = yspeed/2 - 15`, `xspeed /= 2`, `attackFrame = "Spin"`, `charClip.speed = 20`.
* The Shy Guy becomes `Walk`, so it falls.

**Contact.** `MarioHit(1,90,-5,±7,7,"")` (`:191-212`). The walk branch also requires `Char.frame !== ""`.

**Squish sprite 3375** follows the same EJump launch protocol as the Goomba, with pin height `count=12`:

* Launch: -7 default, -10 or -12 with UP, -9 if Mario was not in EJump (`DefineSprite_3375/frame_10/DoAction.as`).
* Sound "Shy-Guy" at frame 6.
* Coin at frame 13 (no battleArena handling).
* Frame 15 stops.

**Clamps** (`:367-370`): |y| ≤ 12, |x| ≤ 7.

**Respawn** (`:381-390`): `deadcount > 30` or self far, *and* spawn far.

Notes:

* The edge code sets `frame="Turn"` only if `air == false && !frame == "Shell"`. `!frame` is a boolean, so this test is always false (`frame_1/DoAction_2.as:45`, `:95`). The clip has no "Turn" label anyway, and the Shy Guy does not reverse at cliffs. It only stops accelerating.
* One level instance uses the misspelled `airsped = 1.5` (`DefineSprite_6431_8-E5-1BackGFX/frame_1/PlaceObject2_3377_ShyGuyCode_598/CLIPACTIONRECORD onClipEvent(load).as`), so it keeps the default airspeed.

### 2.5 Koopa — `DefineSprite_3429_KoopaCode`
Scripts: `frame_1/DoAction.as`, `frame_1/DoAction_2.as`, `frame_3/DoAction.as`. `clip` = 3428 (Walk/Turn/Flying/Shell).

**Defaults** (`frame_1/DoAction.as:1-57`):

* `State` "Walk", `walkspeed` 3, `WalkDistance` 100
* `shellspeed` 10 (never read)
* `underwater` false
* `wide = 7*scale`, `tall = 25*scale`

**States:**

* **Walk.** While grounded it calls Move*, with `xspeed += (±3 - x)/5` then ×0.95, which settles at about 2.4 px/f (derived). It turns after 100 frames, or at a cliff, wall, water (unless `underwater`) or lava (`frame_1/DoAction_2.as:28-41`, `frame_3/DoAction.as:18-52`, `:286-315`).
  * During `frame=="Turn"`, x is forced to ∓0.857 (6/7) px/f.
  * The Turn animation (sprite 3403) drifts its graphic by the same amount and, on its last frame (15), flips `movedirection` and sets `frame="Walk"` (`DefineSprite_3403/frame_15/DoAction.as`).
* **Flying.** The state block is empty (`frame_3/DoAction.as:15-17`). No gravity is applied (`:271` covers only Walk/Shell). A flying Koopa hovers in place unless hit (code shows no motion).
* **Shell.**
  * Friction is ×0.99.
  * It bounces off walls at ×0.7 (`:296-313`).
  * It floats in water: the code samples up to 7 px of depth, then `yspeed = yspeed*0.9 - count/7` and x ×0.85 (`:246-270`).
  * Lava pushes it up (`:346-355`; `_Y - 3;` there is a no-op statement).
  * While |x| > 1 it emits a 15×15, 1-frame `EnemyHurtBox` at `(_X, _Y-7)` (`:364-371`). The shell therefore kills other enemies.
  * The animation speed follows |xspeed| (sprite 3427).

**Transitions:**

* Flying → Walk on stomp: Mario `yspeed = y/2 - 15`, sound "flippers" (`:125-134`).
* Walk → Shell on stomp: Mario `y/2 - 12`, the shell stops (`:135-145`).
* Walk → Shell on a Dive or Turbo ram (`:65-71`), on FLUDD or Spin (`:84-124`), on `Enemyhurt` (±5 push, `:208-234`), on water (if not `underwater`), or on lava.

**Shell interaction:**

* Stomping a shell bounces Mario (`y/4 - 12`) and kicks the shell by `±Char.yspeed/1.5 + Char.xspeed/2` (`:146-167`).
* Walking into it on the ground (or hitting it with the head in the air) kicks it with `x += (Mario.x - x)/2 ± 3` (`:190-207`).
* The shell never damages Mario.

**Contact damage** in Walk/Flying: `MarioHit(1,90,-5,±7,7,"")` (`:168-189`).

The Koopa never dies and drops no coin. It resets when both it and its spawn point are more than 600 px from the camera (`:378-383`). Clamp: |x| ≤ 12.

### 2.6 Penguin — `DefineSprite_3479_PenguinCode`
Scripts: `frame_1/DoAction.as`, `frame_1/DoAction_2.as`, `frame_3/DoAction.as`. `clip` = 3478 (Idle/Walk/Jump/Tumble/Slide/FlyingD/FlyingU/Turn).

**Defaults** (`frame_1/DoAction.as:1-71`):

* `walkspeed` 1.5, `WalkDistance` 50, `IdleTime` 50
* `randomIdleTime` 3, `randomWalkDistance` 5, `randomturncount` 50
* `wide = 12*scale`, `tall = 25*scale`
* `startY` saved for flying

**AI:**

* **Walk.** A walk/idle cycle. While idle it turns randomly (`turncount += random(5)+2` > `randomturncount`). On resuming it re-randomises `IdleTime` (80–199), `randomturncount` (50–99) and `WalkDistance` (80–199) (`frame_3/DoAction.as:6-58`).
* **Flying.** `yspeed = cos(wave)*0.75` with `wave += 0.1`. It homes to `startY` at 1/50 per frame. It flaps with `xspeed ±= walkspeed/6` then ×0.7. When idle it brakes ×0.8 and turns after 8 frames (`:59-125`). Level designer and most placed Flying Penguins have `walkspeed 0`, so they just bob.

**The Penguin is harmless and indestructible:**

* There is no `MarioHit` call and no `Enemyhurt` test.
* Walking into it plays "MarioImpact" and pushes Mario `xspeed = -0.5x ± 7` and `yspeed = (y - 5)*0.5` (`:214-242`).
* A stomp bounces Mario `y*-0.5 - 5`, unless he has an active Invincibility star (`:243-251`).
* A Turbo ram or an active star sends it into `tumble` and turns a flyer into a walker (`:200-213`).
* Only a Spin's `water` overlap pushes it (`:179-199`). Plain FLUDD spray has no effect.

Note: `HitTest()` in `frame_1/DoAction_2.as:119-126` ORs in `BPlatforms.hitTest(_X,_Y)` at the clip origin instead of at `(X,Y)`. Cheep Cheep has the same bug (`DefineSprite_2259_CheepCheepCode/frame_1/DoAction.as:59-66`).

### 2.7 Bully — `DefineSprite_4170_BullyCode`
Scripts: `frame_1/DoAction.as`, `frame_1/DoAction_2.as`, `frame_3/DoAction.as`.

Children:

* `clip` = 4169 (idle/run/hurt/dead)
* `body`/`head` = 921
* `eye` = 2411, at 50% width

**Init** (`frame_1/DoAction.as:1-17`):

* `wide = 15*scale`, `tall = 25*scale`, `stun = 0`
* `saveX/saveY` are **never assigned**, so the respawn at `frame_3/DoAction.as:321-326` moves it to undefined coordinates.

**Charge** (`frame_3/DoAction.as:59-88`). On ground, not hurt, `stun==0`, the eye sees Mario and |dx| < 300: it faces him and accelerates with `xspeed -= min((x-7)/13,0)*scale`, but only while `Moveright()`/`Moveleft()` report ground ahead. With `AiGround=false` these always return true, so it runs off edges. Ground friction is `(0.1,1.05)`.

The Moveright/Moveleft probe here scans `Xspot2 = 5..<25` in steps of 7 and returns true or false (`frame_1/DoAction_2.as:1-86`).

**Bumps** (no HP damage to Mario anywhere):

* **Head stomp** (`Char.yspeed > 1`, not attacking) (`:227-249`):
  * "thwomp-1/2" sound (`MakeSound`, `frame_1/DoAction_2.as:87-94`), `stun = 15`
  * the Bully slides away
  * Mario bounces `y/2 - (9 + |bully x|/2)` and his x is reflected ×-0.5 plus bully x ×0.7
* **Body contact** with `stun <= 0` (`:250-272`):
  * `MarioHit(0,0,5,x±3+x/2,13,"none")`: a shove with 13 frames of stun
  * the Bully recoils `x = -0.3x + 0.3*Mario.x`, `y -= 3`, `frame = "hurt"`, `stun = 3`
  * while `hurt`, further contact only nudges (`MarioHit(0,0,0,±1,0,"none")`, `:273-285`)
* **Dive** (|x| > 5): Bully `stun 15` and knocked with `(Mario.x/1.5 - x/1.5)*5/scale`. Mario's x is halved ±3 (`:114-135`).
* **FLUDD / Spin**: pushes of 2–5 /scale, `stun` 7–15 (`:136-226`).
* **Enemyhurt**: ±6 push or a random pop (`:93-113`).

**Death.** Lava only: `frame = "dead"` (`:305-308`). The dead animation (4168, 49 frames, ends in `stop()`) plays. There is no coin. The reset comes after `deadcount >= 30` (`:317-326`).

### 2.8 Big Bully — `DefineSprite_4090_BigBullyCode`
Scripts: `frame_1/DoAction.as`, `frame_1/DoAction_2.as`, `frame_3/DoAction.as` (boss intro), `frame_4/DoAction.as` (loop). `clip` = 4089 (idle/run/hurt/dead/Hurt).

**Init** (`frame_1/DoAction.as:1-30`):

* `scale` 2, `Direction` 1, drawn at `scale*50`%
* `HP = 3`, `jumpy = -19`
* `wide = 15*scale`, `tall = 25*scale`
* `restartvars()` also re-saves `saveX/saveY` at the current position
* typo: `if(jumpy == udefined)` behaves like `undefined`

The probe is longer than the Bully's: `Xspot2 5..<55`, offset `xspeed*12`. There is no `AiGround` (`frame_1/DoAction_2.as`).

**Boss intro** (`frame_3/DoAction.as:1-50`) runs when `restart == false`:

1. Stop and wait until Mario stands on the `box` child.
2. `attackFrame = "bosscinema"` and `playpause = true`.
3. Centre the camera, stop the BGM and `PlayMessage(Message)`.
4. On Z, `StopMessage`, `StartBoss64Music`, lock `Course.Edge`/`CamEdge` to frame 2 (hypothesis: closes the arena), then `nextFrame()`.

It positions itself at `startX/startY`, which the placed instances observed do not set. Placed bosses: 2-4 (message about a Shine Sprite) and level 9-10.

**Loop.** The same as the Bully (`frame_4/DoAction.as`), with a different lava rule (`:303-329`). Each lava touch costs 1 `HP` and bounces it out with `yspeed = jumpy`. The bounce aims horizontally back toward `saveX`, or `bounceto` if set, with `x = -(X - target)/10` clamped to ±7. It dies at HP 0.

Level 9-10's instance sets `bounceto` every frame to Mario's x (`DefineSprite_6797_9-10BackGFX/frame_1/PlaceObject2_4090_BigBullyCode_576/CLIPACTIONRECORD onClipEvent(enterFrame).as`). Level 2-4 clamps its `_X` to [-1980, -1415] every frame (`DefineSprite_4093_2-4BackGFX/frame_1/PlaceObject3_4090_BigBullyCode_537/CLIPACTIONRECORD onClipEvent(enterFrame).as`).

If a boss (`restart == false`) leaves the 500/600 window alive, it resets, goes `prevFrame()` back to the intro and restores the level song (`frame_4/DoAction.as:336-343`). The dead boss stays dead (`:349-357`). No reward is spawned by this sprite. Hypothesis: the Shine is handled by the level.

### 2.9 Cheep Cheep — `DefineSprite_2259_CheepCheepCode`
Scripts: `frame_1/DoAction.as`, `frame_3/DoAction.as`. `clip` = 2258 (swim/chase/turn/jump/spin/gone).

**Defaults:**

* `turncount` 96, `idlespeed` 2, `chasespeed` 0.5, `hungry` true
* `wide = 9`, `tall = 8`
* random phase `count = 1..96`
* `HitTest(ground,X,Y)` helper (`frame_1/DoAction.as:1-66`)

**In water** (`frame_3/DoAction.as:13-89`):

* **Idle swim.** Swims toward `±idlespeed` with a factor of 1/7 and turns every `turncount` frames (Turn animation 2245 resets `frame` to swim).
* **Chase.** Starts when `distance < 80*scale`, `hungry` and `stopchasing <= 0`. It turns its `_rotation` toward Mario by 1/3 of the error per frame and thrusts `chasespeed` along its heading. It gives up beyond `100*scale` or during cut-scenes.
* Speeds are damped ×0.7 per frame.

**Out of water** (`:90-101`):

* If it left the water while chasing, it leaps: `x*2`, `yspeed = -11`, frame `jump`.
* Gravity applies.
* On hitting ground outside water it flops: `yspeed = -4`, x reversed ×0.5 plus random (`:212-240`).

**Damage:**

* **Contact.** `MarioHit(1,90,-5,±7,7,"")` and `stopchasing = 32` (`:181-191`).
* **Defeat.** A Dive or Turbo ram (`:104-111`), `Enemyhurt` (±5, `:112-137`) or any FLUDD/Spin overlap (`:138-180`) sends it to `spin`. After 16 frames of spin (×0.85 damping), `gone` (`:195-205`) plays sprite 2257, which drops a coin on frame 5 (y−4, battleArena aware).
* **Respawn.** Only from `gone`, once both it and its spawn point are more than 600 px off camera (`:269-276`). A similar test at `:206-211` sits inside the on-camera branch (`:4`), so it can only fire in `battleArena`.

### 2.10 Boo — `DefineSprite_939_GhostCode`
Script: `frame_3/DoAction.as` (init and loop). `clip` = 938 (Chase/Hide/Idle), `body`/`head` = 921. It is always active.

**Behaviour** (`:14-60`), within `distance < 500` and `|dy| < 300` and `|dy| < 2|dx|`:

* If Mario is more than 10 px away horizontally, faces **away** from the Boo, and the Boo faces him: **Chase**. `x ±= 0.5` and `y += clamp(dy/30, ±0.3)`, both damped ×0.7 (terminal ≈ 1.17 px/f, derived).
* If Mario faces the Boo: **Hide**, fading alpha by 5 per frame to 30.
* Otherwise: **Idle**. It drifts `±0.3` and flips facing when `count += 1..3` exceeds 300 (`:117-133`).
* The body bobs `sin(rotmovement)*10` (`:154-162`).

**Defeat:**

* stomp: Mario `y/2 - 13`, "MarioImpact" (`:61-72`)
* Dive (`:73-78`)
* Turbo ram (`:79-84`)
* FLUDD/Spin (`:85-90`)

Each sets `frame = "Die"`, unless the Boo is hiding.

**Contact.** `MarioHit(1,90,-5,±7,7,"")`. The "Boo" laugh plays only if this hit actually landed, that is, if `blink` went from ≤0 to >0 (`:91-116`).

**"Die" is not permanent.** The clip has no "Die" label, so the graphic freezes. The ghost spins, alpha drops by 10 per frame, and once it is ≤30 the state returns to Idle. Alpha is clamped at 0 and the Idle branch fades it back in by 5 per frame (`:134-153`). The Boo gives no coin and is never removed. Scale variants are set by the Level Designer (65) and by placed instances (0.5–4).

### 2.11 Goonie — `DefineSprite_2331_GoonieCode`
Scripts: `frame_1/DoAction.as` (init and loop), `frame_2/DoAction.as:1-5` (random wing phase). Timeline labels: 2 fly (`clip` = 2326), 3 ride (2327), 4 dive (`clip` = 2330).

**Defaults:**

* `speedY = -0.7 - rand*0.25` (always rising)
* `speedX = ∓(2 + rand*0.5)`, opposite to the sign of `_xscale`
* `moveup` 250, `movedown` 45 (`frame_1/DoAction.as:1-26`)

On init it attaches a `GooniePL` (char 53, a script-less platform shape) into `_root.Course.BPlatforms` (`:27-28`), so Mario can stand on it.

**Loop:**

* **fly.** `upcount++`. When it exceeds `moveup` and the wing is at a down-stroke (`clip.wingdive`, which sprite 2326 sets true on frames 7 and 15), the state becomes `dive`.
* **dive.** The platform moves with `gravity*1.5` and x ×1.5. After `movedown` frames, `clip.play()` lets sprite 2330 reach frame 4, which sets `_parent.frame = "fly"` (`:33-52`).
* **Riding.** The code runs inside `tellTarget(GooniePL)` (`:53-130`). If Mario's origin is inside the platform, he is moved with the Goonie, his x gets friction `(0.3,1.1)`, and `frame = "ride"` makes the Goonie sink at `gravity/1.5`. On leaving, the platform speed is added to Mario.
* **Wrapping.** Both the platform and the Goonie wrap around the `CamEdge` bounds with a 5 px margin, so they loop across the level.

The Goonie is harmless and cannot be killed (no Mario/enemy damage code).

`this.` inside `tellTarget` refers to the Goonie, not the platform. The Pendulum's `this.angle` usage confirms this.

### 2.12 Skeleton Goonie (Skelegoon) — `DefineSprite_4658_SkeletonGoonieCode`
Scripts: `frame_1/DoAction.as`, `frame_3/DoAction.as`. `clip` = 4657 (flying/run/gone; frame 4 holds a bone).

**Defaults** (`frame_1/DoAction.as:1-46`):

* `frame` "flying"
* `flyxspeed` 1.5–2.0, `flyyspeed` -0.1 to -0.3, `runspeed` 2–3.5
* `wide = 10`, `tall = 7`

Motion is `_X += xspeed * (-_xscale)/100`, so the sprite always moves the way it faces (`frame_3/DoAction.as:229`). It wraps around `CamEdge` like the Goonie (`:210-228`).

**Flying** (`:8-105`):

* It flies straight.
* Contact: `MarioHit(1,90,-3,±5,7,"")`.
* Stomp: Mario `y/2.5 - 12`, "flippers", 8 `SkeletonGoonieBone`s, the state becomes `run`, `blink = 10`.
* FLUDD water, or `Enemyhurt` (with a push of 0/±4 and `y -4`), also loses the wings.

**Run** (`:106-205`):

* It falls with gravity, runs at `runspeed` on ground and turns at walls.
* Only while `blink <= 0`:
  * stomp → `gone` (Mario `y/2.5 - 9`)
  * contact → `MarioHit(1,90,-2,±4,7,"")` and `blink = 7`
  * `Enemyhurt` → `gone`
  * FLUDD water: re-emits 8 bones per frame but stays `run` (`:154-163`). Hypothesis: the intended kill is missing.

**Lava** → `gone` (`:206-209`). The `gone` animation (4653) spawns 5 more bones on frame 3. There is no coin.

**Respawn** when both it and its spawn point are more than 1000 px off camera (`:233-236`).

**Bones** (`DefineSprite_4656_SkeletonGoonieBone/frame_1/DoAction.as`):

* random `x ±2`, `y -3.5..-0.5`, spin
* gravity 0.15
* after 18 frames alpha −20 per frame
* `swapDepths(0)` + `removeMovieClip()` when alpha < 10

### 2.13 Thwomp — `DefineSprite_5383_ThwompClip`
Scripts: `frame_1/DoAction.as` (init), `frame_3/DoAction.as` (loop). Frame 2 shows the exported `ThwompGround` (5380) and `ThwompPlatform` (5382) symbols (display list).

**Defaults** (`frame_1/DoAction.as:1-40`):

* `waittime` = 3 s (`framerate*3`), `groundwaittime` = 0.5 s
* `fallspeed` 7, `fallaccel` 1, `Xrange` 30, `mariowait` false

**Rise parameters are overridden.** `riseaccel = 0.1` and `risespeed = 3` are assigned unconditionally after the defaults (`:41-42`). The rest height is `ycutoff` ≈ Σ(3 − 0.1k) for k = 1…29 ≈ 43.5 px (`:43-50`), which is the deceleration distance.

On init it attaches a `ThwompGround` into `Course.Platforms` (the solid body) and a `ThwompPlatform` into `Course.BPlatforms` (the top) (`:51-54`).

**Loop** (`frame_3/DoAction.as`; the window is 600 and it is paused during cut-scenes):

* **Waiting** (`:6-23`).
  * `mariowait`: counting starts only after Mario has been below it within `|dx| < Xrange`.
  * Otherwise: it counts continuously in `idle` and `ground`.
  * Operator precedence makes `startcounting && frame=="idle" || frame=="ground"` count in `ground` regardless.
* **Fall** (`:23-52`). Once `count > waittime`, it accelerates by `fallaccel` up to `fallspeed`. On touching Platforms or BPlatforms it becomes `ground` and plays a positional "thwomp-1/2".
* **Rise** (`:55-69`). After `groundwaittime` it rises at up to `risespeed`, decelerating to stop exactly at `startY` (using `ycutoff`), then returns to `idle`.
* **Collision** (`:73-112`). It is pushed up out of BPlatforms/Platforms (at most 6 px for Platforms). It moves in `|y|/5 + 1` sub-steps, and each sub-step syncs both helper clips.
* **Carrying Mario** (`:116-147`). Inside `tellTarget(ThwompPlatform)`: if Mario stands on the top, he rises with it. On leaving, he inherits its `yspeed`.

**Damage.** The Thwomp itself never calls `MarioHit`. Crushing comes from Mario's own squish check: Platforms overlapping Mario's head while he is grounded shrink his `_yscale`. Below 70%, `CharHP -= 2` and `attackFrame = "Squish"` (`frame_4/DoAction.as:965-982`).

### 2.14 Flame Tower — `DefineSprite_3544_FlameTowerClip`
Scripts: `frame_1` (defaults), `frame_3` (on phase), `frame_10` (off phase), `frame_22` (loop back to 3). Child 3543 is the flame animation and `body` = 921 (frames 3, 6, 11, 14, 19; display list).

**Defaults** (`frame_1/DoAction.as`):

* `OnWait` 64, `OffWait` 92 frames
* `graphic` false (if true, decoration only)
* `startOff` true
* `offstart` is the initial phase offset

**Cycle:**

* **Frame 3.** If `startOff`, it jumps to frame 10. Otherwise `count += offstart`. It stays lit (`stop`) for `OnWait` frames, or forever if `OnWait == "endless"`, then plays the extinguish frames 4–9 (`frame_3/DoAction.as:1-73`).
* **Frame 10.** It waits `OffWait` frames, adding `offstart` once, then plays the ignition frames 11–21 and reaches frame 22, which goes back to 3 (`frame_10/DoAction.as:1-65`, `frame_22/DoAction.as:1`).

**Damage.** This is checked only while waiting on frame 3 and during ignition. During the extinguish frames 4–9 the handler only plays, so there is no damage. Off-camera (600) the clip is hidden.

Damage applies if `body` hits Mario and Mario is not protected by Metal/Invincible with `PowerTimer > 0`, and `blink <= 0`:

* `MarioHit(2,90,0,±3,20,"none")`
* then `yspeed = min(-16, yspeed)` and `attackFrame = "Lava"` (the lava-burn jump)
* or `"Faint"` if HP is exhausted

### 2.15 Pendulum (clock) — `DefineSprite_3205_PendulumCode`
Script: `frame_1/DoAction.as`. Children `arm` (2420), `bell` (3202) and `base` (3204).

**Defaults** (`:1-34`):

* `distance` 150, `angle` 70
* `thickness` 20, `bellsize` 50, `basesize` 30
* `speed` 800
* `offstart` 0, `graphic` false

**Physics.** The angle follows `rotspeed += -angle/speed; angle += rotspeed` each frame. This is a harmonic oscillator with period ≈ 2π√speed ≈ 178 frames at the default (derived). `offstart` pre-advances it that many frames (`:40-46`). Placed clocks scale `speed` by `_parent.clockspeed`.

**Platform.** Unless `graphic`, a `"Pendelum Ground"` platform is attached into `Course.Platforms` and moved to the bell each frame. Mario standing on it (origin +3 px) is carried by the bell's `diffx` and `rotspeed*bellsize/100` (`:79-109`).

Bug: `this.diffY` (capital Y, `:90`) is never set, because the variable is `diffy`. Vertical carry therefore adds `undefined`. Hypothesis: the effect is a NaN that the player ignores.

### 2.16 Butterfly — `DefineSprite_2350_ButterflyCode`
Script: `frame_1/DoAction.as`. This is decoration:

* random colour frame 1–6 (frame 7 on LOW quality)
* scale 80–119%
* `maxxspeed = diff/5 + 0.4`, where `diff` is 0–4
* reverses every 50–74 frames, with a sinusoidal bob of 5 px
* the wing animation (2349) skips `diff` frames on frames 5 and 14

There is no interaction.

### 2.17 1-up mushroom — `DefineSprite_2234_1UpCode`
Scripts: `frame_1/DoAction.as` (coin-slot registration; if the slot is already collected it goes to "end"), `frame_2/PlaceObject2_864_5/CLIPACTIONRECORD onClipEvent(load).as` (hides `box`), `frame_3/DoAction.as`, `frame_4/DoAction.as` ("collect"), `frame_21/DoAction.as` ("end").

* **Collect** (`frame_3/DoAction.as:2-19`). Within 1000 px it is visible. If `box` touches Mario's body or the point 15 px above his origin: `_root.CharLives += 1` and the "collect" animation plays.
* **Frame 4.** Plays "1up" and sets the coin slot to 1, so it is gone permanently.
* **Glow sprite 2232** rotates `light` by 3°/frame depending on `_root.BGquality`.

### 2.18 Caps — `DefineSprite_2302_CapWingCode`, `2303_CapMetalCode`, `2304_CapStarmanCode`, `2305_CapInvisCode`

Each has one `onClipEvent(load)` on its child 2301 (`frame_1/PlaceObject*_2301_1/CLIPACTIONRECORD onClipEvent(load).as`). It defines `starfunction()`:

* start the cap music with `StartNewMusicAndIntroNoVar("WingCap - Intro","WingCap - Repeat")`. All four use the WingCap track.
* `PowerTimer = Time*32` (`Time` defaults to 30 s)
* set one flag: `_root.WingCap`, `_root.Metal`, `_root.Invincible` (Starman) or `_root.Invisible`

The cap box sprite 2301 tests itself against Mario's body or the point 15 px above him on frame 3. On contact it calls `starfunction()` and plays frames 4–60, and frame 60 returns to 3 (`DefineSprite_2301/frame_3/DoAction.as`, `frame_60/DoAction.as`). The box is therefore **reusable**, and nothing is consumed.

`PowerTimer` decrements once per frame in Mario's loop, which clears the flags at 0 (`frame_4/DoAction.as:1305-1312`).

### 2.19 EnemyHurtBox — `DefineSprite_63_EnemyHurtBox`

See §1.5. The default `time` is 1. It removes itself on the first `onEnterFrame` with `count >= time` (`count` starts at 0 and increments after the test), so it lives for about `time`+1 frames.

---------------------------------------------------------------------------

## 3. Child animation sprites (role summary)

The "pause-aware" helper is
`onEnterFrame = function(){ if(_root.PauseGame==false) play(); else stop(); }`.

| Sprite | Owner / label | Role |
|---|---|---|
| 2406, 2405 | Goomba `clip`, tumble | `stop()` |
| 2370 | Goomba jump | at frame 3, go to the fall pose when `yspeed > 0` |
| 2386, 2395 | Goomba Walkright/left | pause-aware; footstep sound by distance |
| 2403 | Goomba Squish | EJump pin/launch, coin, battle removal (§2.1) |
| 2411 | `eye` (Goomba, Bob-omb, Bully, Big Bully) | vision cone (§1.4) |
| 3336 | Bob-omb `clip` | `stop()` |
| 3306, 3282 | Bob-omb walk / fuse | pause-aware; skip a frame while `exploding`. 3306 f20/f21 loop to "end" |
| 3291 | Bob-omb fuse | frame = `explodetimer/10` |
| 3320, 3335 | Bob-omb explode / explode2 | pause-aware; remove the owner at f13/f15 |
| 3376 | Shy Guy `clip` | `stop()` |
| 3351, 3371, 3370 | Shy Guy walk / flying / propeller | pause-aware |
| 3356 | Shy Guy jump | rising/falling pose at `yspeed` 3 |
| 3375 | Shy Guy Squish | EJump pin/launch and coin (§2.4) |
| 3428 | Koopa `clip` | `stop()` |
| 3393, 3422 | Koopa walk / flying | pause-aware |
| 3403 | Koopa Turn | drift −6/7 px/f; flip direction at f15 |
| 3427 | Koopa Shell | spin frame advances by |xspeed| (mod 20) |
| 3478 | Penguin `clip` | `stop()` |
| 3461 | Penguin jump | pose by `yspeed` sign |
| 4169, 4089 | Bully / Big Bully `clip` | `stop()` |
| 4164 | Bully run | frame advances by `round(|x|/2)+3`, mod 40 |
| 4168, 4088 | Bully / Big Bully dead | `stop()` at the last frame (49 / 61) |
| 2258 | Cheep `clip` | `stop()` |
| 2241, 2242 | Cheep swim / chase | pause-aware |
| 2245 | Cheep turn | at f4 sets `frame = "swim"` |
| 2254 | Cheep jump | holds the last pose (`prevFrame` at f24) |
| 2257 | Cheep gone | coin at f5, stop at f8 |
| 938 | Boo `clip` | `stop()` |
| 2326 | Goonie fly | `wingdive` true on f7 and f15 |
| 2327 | Goonie ride | pause-aware |
| 2330 | Goonie dive | f4 sets `_parent.frame = "fly"` |
| 4657 | Skelegoon `clip` | `stop()` |
| 4642 | Skelegoon wings | pause-aware |
| 4651 | Skelegoon run | waits for landing, then loops 3–6 |
| 4653 | Skelegoon gone | 5 bones at f3 |
| 3543 | Flame Tower flame | pause-aware |
| 2349 | Butterfly wings | skip `diff` frames |
| 2232 | 1-up glow | quality-dependent spin |
| 2301 | Cap box | pickup trigger (§2.18) |

---------------------------------------------------------------------------

## 4. Open questions

1. **Load order.** *Resolved: `load` runs first (Ruffle measurement + O'Reilly; see level-objects.md §10 Q1). The Thwomp's frame 1 then resets `riseaccel = 0.1` / `risespeed = 3` unconditionally (`DefineSprite_5383_ThwompClip/frame_1/DoAction.as:41-42`), so instance overrides of those two are lost.* Original question: does `onClipEvent(load)` run before or after frame-1 `DoAction` for timeline-placed instances in FP8? This matters for computed values: Thwomp `ycutoff` with overridden `riseaccel`/`risespeed`, Pendulum `offstart`, and Goonie `speedX` passed to `GooniePL`.
2. **Big Bully `startX/startY`.** Where are these set for `restart == false` bosses? The 2-4 and 9-10 load events do not set them. Who spawns the Shine Sprite after the 2-4 Big Bully dies?
3. **Bully `saveX/saveY`.** *Resolved in Ruffle (session 3, ingame-probe remove-and-undefined-x):* `_X = undefined` and `_X = NaN` are ignored (the clip stays where it is); same in Ruffle 0.8.0 and the 2023-07-16 nightly. So a Bully with undefined `saveX/saveY` respawns where it died. Adobe Flash Player not checked. Original question: these are undefined, so what does `_X = undefined` do on respawn?
4. **`removeMovieClip` on timeline instances.** *Resolved (session 3):* `removeMovieClip()` does nothing to a timeline-placed clip (negative depth) unless it is first moved with `swapDepths` to a positive depth (measured in Ruffle 0.8.0 and the 2023-07-16 nightly: ingame-probe remove-and-undefined-x; this is also the documented Flash rule). The Bob-omb explode animations (3320 f13, 3335 f15) call `_parent._parent.removeMovieClip()` with no swap, so **placed** Bob-ombs are never removed: they stay, dead, and the `deadcount` reset respawns them. **Attached** Bob-ombs (positive depth, e.g. Kamek's rain) are removed. GoombaCode has no remove call at all; battle-arena Goombas (attached, `battleArena == true`) are excluded from the respawn test, so they stay dead where they fell. Original question: are Bob-ombs, and battle-arena Goombas, ever really removed?
5. **Coin-slot alignment.** `coincountnum` is shared with breakable boxes, gold coins and 1-ups, and is skipped for `attached` objects. Is the ordering stable across visits when enemies are conditionally placed?
6. **Mario's `water` child.** Which `charClip` child carries the `water` hit area during a Spin, as opposed to FLUDD spray? The enemy code relies on both through the same name (Mario sprite, not covered here).
7. **Flying Koopa.** *Resolved in Ruffle (session 3, ingame-probe flying-koopa):* static. The `State == "Flying"` branch is empty (`DefineSprite_3429_KoopaCode/frame_3/DoAction.as:15-17`) and gravity is skipped for it (`:316`). A Flying Koopa in 1-3, with Mario next to it so its AI runs, kept `_x`/`_y` and its body hit-box fixed for 300 frames on clip frame 3 (`Flying` art). The 230 placed Flying Koopas (level data) hover in place; stomping one makes it a walking Koopa (`:125-129`). Original question: it has no motion code; does it move through tweens of the parent, or is it intentionally static?
8. **Ghost "Die" label.** It is missing from `clip` 938 (labels: `Chase`, `Hide`, `Idle`). *Behaviour settled (session 3):* `gotoAndStop` with an unknown label leaves the clip on its current frame (measured in Ruffle 0.8.0 and the 2023-07-16 nightly, ingame-probe goto-string), so the art freezes while the ghost spins and fades. Whether that was intended cannot be told from the code.
9. **Out-of-scope related objects.** Bullet Bill launcher (2363), Gold Bill (2418), Kamek triangle attack (6751), the 5-4 volcano fire sprites and Bowser fire. They use the same `Enemyhurt` and `MarioHit` conventions and should be documented with the boss and level notes.
