# NPC dialogue: per-instance ToadNPC scripts

Scope: the 87 `onClipEvent(load)` handlers on `ToadNPC` (#2543) placements. These hold the dialogue
and behaviour of every talking NPC: the castle Toads, Eddie, Henry and the Toads inside courses. The
engine they plug into is described in [level-objects.md §8.2](../../engine/level-objects.md). This note
covers what each placement does with it.

How to read this note:
- Coordinates are layer-local pixels (BackGFX) from `data/level_objects.csv`. They match the course
  manifests (`docs/levels/<course>.md`).
- The game runs at 32 fps, so 32 frames = 1 s.
- **Citations.** `T:<lines>` is the engine script `src/as/DefineSprite_2543/frame_1/DoAction.as`.
  `<sprite>/f<frame>/d<depth>:<lines>` is a placement handler, i.e.
  `src/as/DefineSprite_<sprite>_<course>BackGFX/frame_<frame>/PlaceObject2_2543_<depth>/CLIPACTIONRECORD onClipEvent(load).as`.
  The layer sprite of each course is given in its section heading.
- Dialogue is paraphrased. The full text is in the source.
- "(hypothesis)" marks guesses.

---------------------------------------------------------------------------

## 1. The per-instance scripting pattern

### 1.1 What a handler sets

Every handler runs once when the Toad is placed (each time the room is entered: `StartChar`
re-attaches `<course>BackGFX`, `src/as/frame_3/DoAction.as:50`). It sets variables on the Toad clip
that the engine reads:

| Variable | Use | Engine |
|---|---|---|
| `staramount` | star gate. If `_root.TotalStars < staramount` and `CheatCastleUnlock !== true`, the Toad removes itself | `T:217-222` |
| `Mood` | resting face; restored when a conversation ends | `T:75`, `T:106` |
| `frame` | body label `idle` or `walk` (the walk cycle plays in place; movement needs `OEF`/`OEF2`) | `T:76`, `T:208` |
| `M<n>Txt` | text of line `n`. The first `n` with no text ends the conversation | `T:101-109` |
| `M<n>Moo` | face for line `n` (a label of head sprite 2524) | `T:137`, `T:209-212` |
| `M<n>Fra` | body label for line `n` (optional) | `T:138-141` |
| `M<n>Sta()` | start test. Must return exactly `true` (`== true`) | `T:133` |
| `M<n>End()` | end test. Also needs the HUD box to show the whole text and its "next" arrow | `T:166` |
| `M<n>F()` | side-effect hook, run once when line `n` opens | `T:142-145` |
| `OEF()` | per-frame hook, run first in the loop | `T:100` |
| `OEF2()` | per-frame hook, run last in the loop (after the camera code) | `T:214` |
| `standnext` | `false` lets line 1 start without Mario standing at the prompt (scripted auto-talk) | `T:85-88`, `T:133` |
| `count2`, `speed`, `Y`, `sin` | private counters for the hooks | per handler |

`BP()` (`T:67-74`) is true only on the first frame Z is held (`z == 2`, `T:118-132`). Almost every
line uses `M1Sta = BP()` (Mario must press Z at the prompt) and, from line 2 on, `M<n>Sta = true`
with `M<n>End = BP()`. In practice the first Z press reveals the rest of the typed text (HUD box
sprite 186, `src/as/DefineSprite_186/frame_1/DoAction.as:47-58`) and a later press, once the box's
"next" arrow has faded in, closes the line. The next line opens on the following frame
(`T:133`, `Phase !== 1`).

Head faces used by the handlers: `Talk` (175 lines), `Mad`, `Happy`, `Crazy`, `Sad`, `Shocked`,
`Confused`, `Smile`, `Sleep`, `ShadowBall`. Sprite 2524 also has `WakeUp`
(`data/frame_labels.csv`). Three lines use names that are not labels; see §4.

### 1.2 How message sets are chosen

The handlers pick a dialogue (or hide the Toad) at load time with ordinary `if` tests. Nothing is
re-evaluated later, except by hooks that rewrite `M<n>` variables during a conversation.

| Selector | Meaning | Example |
|---|---|---|
| `staramount` | star gate, applied by the engine after the handler | most castle Toads |
| `_root.TotalStars` | branch on the star count, or print it in the text | `2565/f1/d289:24-59`, `2894/f1/d41:131-192` |
| `_root.Star[n]` | a given star: `Star[1]` (King Bob-omb), `Star[36]` (first star of course 8, Bowser), `Star[39]` (tutorial star) | `2653/f3/d60:3`, `2894/f1/d41:2,167` |
| `_root.lastStarnamenum` | the star collected most recently (`DefineSprite_1002_ShineSpriteClip/frame_1/DoAction.as:57`) | `2653/f1/d60:3` |
| `_root.newstar` | set by a star pickup; Eddie in C-1 only appears when it is not `true` | `2565/f1/d399:2` |
| `_root.Starnum` | the star chosen at course select (1–5) | `4875/f1/d63:2,79,106` |
| `_root.StarCoin[61]` | the C-2-2 Star Coin | `2844/f1/d392:2`, `d403:2` |
| `_root.BowserKey2`, `_root.CheatCastleUnlock` | second Bowser key, or the castle-unlock cheat | `2565/f1/d385:2`, `3115/f1/d220:11` |
| `random(n)` | 1-in-n chance to hide the Toad or pick a dialogue | many |
| `_parent.toaddisp<N>`, `_parent.toadmove4` | a value shared through the room's BackGFX so that two Toads are exclusive | see below |
| layer frame | the course's BackGFX frame (chosen by star or key) holds a different Toad | 5-1, C-2 |

**Hiding.** A hidden Toad is not removed. It is moved out of view (`_y = 400`, `500` or `2000`)
and keeps running. A Toad hidden this way without any `M1Moo` gets the engine default "Hello, I am
a Toad." line. That line can never start (`T:18-21` returns the function `BP`, and a function is not
`== true`; in Ruffle 0.8.0 `function == true` gives `false`). Only `2565/f1/d322` and the star gate
really remove the clip (`swapDepths(0)` + `removeMovieClip()`).

**Exclusive pairs.** Two patterns share a random roll through the room's BackGFX:

- `if(_parent.toaddispN == undefined) _parent.toaddispN = random(2);` and then
  `if(_parent.toaddispN == 0)` on one Toad, `== 1` on the other. Exactly one of the two is shown
  (before the star gate, which can still remove the chosen one).
- C-1's `"top"`/`"bottom"` variant: the first Toad shows with 50 % and claims its slot; the second
  shows with 50 % only if the first did not. This gives 50 % / 25 % / 25 % (neither), assuming the
  load handlers run in tag (depth) order (hypothesis).

The BackGFX instance is new on every room entry, so all rolls are re-done each time.

### 1.3 What callbacks do besides talking

- Turn the Toad (`_xscale`), or run a turn-around-three-times `OEF` chain (the "staring" template,
  `3131/f1/d121:60-92`).
- Walk: `OEF2` moving `_X` by ±2 px per frame and flipping every 33–61 frames
  (`2565/f1/d300:10-20`); diagonal stair walk (`2565/f1/d311:7-18`); underwater bob
  (`3115/f1/d176:8-18`).
- Play a reaction on Mario's talk clip `Course.Char.charClip.frame` (sprites 1528 Mario /
  1979 Luigi, labels `talk`, `no`, `yes`, `noo`, `returnstar`; `gotoAndPlay(1)` resets it).
- Move the camera: `OEF2` setting `_root.Camcenter`, or the Toad itself moving while talking
  (the engine centres the camera on the Toad, `T:174`). Some hooks also change `_root.CameraZoom`.
- Change the room: `_root.Course.BackGFX.gotoAndStop(4)` (8-6), attach `InvertWave` effects (C-12),
  ask the room to save (`_parent.SaveGame`, C-4).
- Leave: run off-screen or fade out and remove themselves. These hooks clear `ToadMessage`,
  `playpause` and `Char.attack` themselves.
- Re-write later conversations: set `M1Txt`/`M1Sta` to a short repeat line and clear `M2Txt`, so the
  next talk is a single line (`3131/f1/d121:195-215`, `2844/f1/d403:166-185`, Eddie).

No NPC script gives Mario an item, coins, a star or a key directly. The only progress effect is
indirect: Eddie's C-4 line 3 plays Mario's `returnstar` animation, whose frames set `Star[39]`
(§2.20).

### 1.4 The "staring" template

`3131/f1/d121` (C-4H) has a 13-line conversation: a short opener, then "Why are you staring at me?"
(three turn-arounds), "Are you trying to annoy me?" (Mario shakes his head, `no`), a rant ending in
"DESTROYED IT" (Mario `noo`), and "Gee, thanks for ruining my life". The last hook turns the Toad away,
makes it permanently `Mad` (`StartMood`) and sets the next conversation to a one-line "Go away!!".
Lines 5–13 of this template were copied into many other Toads (and a "Hungry ×n" filler into
others). In all of those copies a line number is missing before the template starts, so the copied
lines can never be shown. Only C-4H d121 plays the template in full. See §4, item 7.

---------------------------------------------------------------------------

## 2. Placements by course

Order as in [docs/levels/README.md](../README.md). "Lines" = the reachable lines; "dead" = lines
defined after a gap.

### 2.1 2-1 (layer sprite 3969)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 824 | Toad | 891.85, -275.4 | always | 1: amazed at the huge Snowman | none |

`3969/f1/d824:1-14`.

### 2.2 2-2 (3999)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 694 | Toad by his snowed-in house | 1500.05, -59.65 | always | 1–6: "Not again", his house is buried in snow, sighs; startled by Mario; points to the Sling Star up into the mountains, or right towards the giant Snowman | `M1F`–`M3F` face right, `M4F` faces left (`3999/f1/d694:14-59`). The `M1F` turn is overwritten by the engine (§4, item 8) |

### 2.3 2-2A (4024)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 424 | Toad | 130.45, -82.45 | always | 1–2: you can see the Iceblock Maze from here. Dead: 4–6 (the 2-2 "you scared me" / Sling Star lines) | none. Line 2 starts on `BP()` instead of `true`, so it needs its own Z press (`4024/f1/d424:14-23`) |

### 2.4 2-4 (4093)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 1351 | Toad | -627.5, -257.45 | always | 1–3: the Iceblock Maze is huge; be careful, it is an icy maze. Dead: 5–6 (copied from 2-2) | `M1F`–`M3F` face right (`4093/f1/d1351:14-45`) |

### 2.5 5-1 (4678)

The BackGFX frame is `Starnum + 2` (`src/as/DefineSprite_4678_5-1BackGFX/frame_3/DoAction.as:65`).
The layer has 7 frames, so star 1 → frame 3 (war), star 2 → frame 4 (war just ended),
stars 3–5 → frames 5–7. Frame 4 replaces the Toads at depths 1254, 1265, 1276 and removes 1287.
Frame 5 replaces 1254 and only moves 1265 and 1276 (to 939.4, -79.4 and 510.5, -141.9). Frames 6–7
change nothing (PlaceObject records read from the SWF). For stars 3–5 the frame-4 handlers of 1265 and
1276 therefore still apply (hypothesis: a direct `gotoAndStop(5..7)` from frame 3 builds those two
from their frame-4 records). No 5-1 Toad sets `staramount` (default 0).

| Frame/Depth | Speaker | Position | Lines | Effects |
|---|---|---|---|---|
| f3 d1254 | guard | 303.45, 148.1 | 1–2: we are at war; talk to our General inside the Fortress | none |
| f3 d1265 | soldier | 897.4, 148.1 | 1–3: panics, the left flank was hit by a Bob-omb | walks ±2 px/f, turns every 61 f (`4678/f3/d1265:4-14`) |
| f3 d1276 | cannon Toad | 967.4, -79.4 | 1–3: asks if Mario is a recruit; sends him to General Todd; "you're distracting me" | none |
| f3 d1287 | soldier | 410.5, -141.9 | 1: shouts at the "evil Bullies" | walks like d1265 (`4678/f3/d1287:4-14`) |
| f4 d1254 | guard | 303.45, 148.1 | 1: go the other way, something is up at the Volcano | faces left |
| f4 d1265 | cannon Toad | 967.4, -79.4 (f5+: 939.4) | 1–3: out of a job now the war is over; asks Mario to start another war | none |
| f4 d1276 | Toad | 410.5, -141.9 (f5+: 510.5) | 1: happy the war is over | none |
| f5 d1254 | Toad | 353.45, 148.1 | 1: since the Bully-Toad War ended the place is returning to normal | none |

### 2.6 5-2 (4717)

| Depth | Speaker | Position | Lines | Effects |
|---|---|---|---|---|
| 222 | Toad (shouting) | 703.5, -8.45 | 1–5: shouts hello, pretends he can't hear over the Lava Wheel, then "just kidding" | faces left at load |
| 233 | Lava Wheel Toad | 883.5, -8.45 | 1–5: the Lava Wheel makes power; 5 Silver Stars got trapped in it since Bowser came; Mario may keep them; warning that the lava means instant death | none |

`4717/f1/d222:1-54`, `d233:1-53`. Neither sets `staramount`.

### 2.7 5-7 Toad Fortress (4875)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 41 | gate Toad | -127.45, 23.1 | always | 1–4: two silent lines, then welcome to the Toad Fortress, a safe haven since the Bully-Toad War | none |
| 52 | Toad on the wall | 52.5, -267.3 | always | 1–4: brags about making water ignore gravity; annoyed Mario isn't impressed | none |
| 63 | the General (hypothesis: "General Todd", named by 5-1 f3 d1276) | 44.75, -488.3 | always; text by `Starnum` | star 1 (`:2-78`): 7 lines. Bullies and Toads lived in peace until the 5 Shine Sprites arrived; the Bully-Toad War; a squadron found the Bully Tower key and unlocked the Bully's door; Mario should end the war and keep the Shine. Star 2 (`:79-105`): check the Volcano. Star 5 (`:106-142`): a secret passage in the fortress whose location was lost. Stars 3–4 (`:143-159`): nothing to help with | faces left. No item: the key and door are only told |
| 80 | "platypus" | -265.15, -247.7 | always | 1–3: greets the player by name, swimming is great exercise, "how can I talk underwater?". Line 4 is explicitly `undefined` (`:50`), so 5–7 (the platypus reveal copied from C-8) are dead | bobs ±5 px (sine) and turns every 33 f (`:7-17`) |
| 91 | swimming Toad | 261.5, -145.6 | only on star 5; otherwise moved to `_y = 2000` (`:2-5`) | 1: the secret is not on this wall. Line 2 is `undefined` (`:34`); 3–7 dead | bobs like d80. `Y` is captured after the move, so the hidden copy bobs at y 2000 |

### 2.8 8-6 Bowser's Secret Lab (5448)

| Depth | Speaker | Position | Appears |
|---|---|---|---|
| 323 | captive Toad | 872.3, 926.0 | always |

Lines (`5448/f1/d323`):
1. Cheers (walk pose).
2–4. He was held in Bowser's Secret Lab for 3 years and was about to be experimented on; he asks
   for some of Mario's Invisibility Cap to pass through the bars.
5. Too much invisibility. `M5F` (`:58-68`): Mario plays `talk`; `OEF` fades the Toad out (−2 alpha/f).
6. He can still get out. `M6F` (`:80-92`): Mario's clip reset; Toad `_visible = false`, `_X += 70`,
   then walks right 1 px/f up to x 1600. The camera follows him (`T:174`).
7. "Before I forget". `M7F` (`:104-114`): same walk.
8. There was an invisible platform here all along. `M8F` (`:126-132`):
   `_root.Course.BackGFX.gotoAndStop(4)` (frame 4 holds the extra platform placements); the Toad
   jumps to (1535, 920), which moves the camera there.
9. `"blah"` is never shown. `M9F` (`:144-159`) clears `ToadMessage`, resets zoom, `playpause`
   and `Char.attack`, writes `_parent.toaddisp1 = true` (nothing reads it), sets `Phase = 9000` and
   removes the Toad. See §4, item 1: the engine re-freezes Mario right after this hook returns.

The layer stops on frame 3 (`src/as/DefineSprite_5448_8-6BackGFX/frame_3/DoAction.as:1`); frame 4
is reached only from this hook.

### 2.9 8-E1-1 tutorial (6280)

| Depth | Speaker | Position | Lines | Effects |
|---|---|---|---|---|
| 268 | Toad | 689.45, 71.85 | 1: you can talk to Toads with Z. Line 2 is `undefined` (`6280/f1/d268:15`); 3–6 (the C-1 Final Fantasy rant) dead | none |

### 2.10 8-E1-2 (6322)

| Depth | Speaker | Position | Lines | Effects |
|---|---|---|---|---|
| 99 | Toad | 810.95, -33.95 | 1–2: he keeps pressing Up but can't jump; blames the developer. Line 3 is `undefined` (`6322/f1/d99:27`); 4–6 dead | faces left, `frame = "walk"` without movement (walks on the spot) |

### 2.11 8-E1-2-2 (6339)

| Depth | Speaker | Position | Lines | Effects |
|---|---|---|---|---|
| 388 | Toad on a cloud | -911.4, -824.4 | 1–4: greets the player by name; realises they are both on a cloud high above the ground. Line 5 is `undefined` (`6339/f1/d388:45`); 6 dead | none |

### 2.12 C-1 Main Hall (2565)

All 11 are on frame 1, the only frame with Toads.

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 267 | Toad (ground floor) | -425.95, -30.8 | 50 %; claims `toaddisp2 = "bottom"`, else sets `"top"` and hides (`:2-32`). Gate 4 stars | 1–2: hello + player name; a secret passage near the Snowman's Land painting | none |
| 278 | Toad | 345.95, -30.8 | gate 5 | 1–4: X does a Spin Attack; it throws enemies and breaks blocks; hold it in the air to glide | none |
| 289 | Toad | -343.85, -30.8 | gate 3 | 1–2: hello; Toads return as the Shines return. Then if `TotalStars < 20` (`:24-46`): the hall used to be full, now it is empty; else (`:47-59`): it feels lively again | none |
| 300 | messenger | 245.0, -30.85 | gate 15. 50 % of entries moved upstairs to y -172 (`toadmove4`, `:2-6`) | 1–4: must deliver a letter to General Pepper of Corneria, has no idea what Corneria is; only hint is "do a barrel roll" | walks ±2 px/f, turns every 61 f (`:10-20`) |
| 311 | jogger | -281.4, -67.9 | 50 % (`toaddisp3`), gate 18; else hidden at y 500 (`:42-46`) | 1–2: panting; running stairs is great exercise | diagonal walk (x +2, y −2 per frame, reverses every 33 f; `:7-18`). Line 2 mood `"Talking"` (§4, item 2) |
| 322 | Toad (upper floor) | 150.5, -172.15 | 50 % (`toaddisp1`), gate 8; else removed (`:27-33`) | same two lines as d267 | none |
| 337 | Toad (upper floor) | -350.4, -172.15 | 50 % if d267 did not claim the slot (`toaddisp2`), gate 4 | 1–4: the HP pie; POWER letters light up per coin; all 5 heal 1 HP | none |
| 348 | gamer Toad (ground) | -225.95, -30.8 | 50 %, claims `toaddisp8 = "bottom"`; gate 12 | 1–7: bought the "2898th" Final Fantasy game; a long hyphenated rant about the name; still enjoys it | none |
| 359 | Toad (upper) | -120.4, -172.15 | 50 % if d348 did not show (`toaddisp8`), gate 12 | 1–4: repeats Mario's star count (`TotalStars` in the text, `:8`), "O RLY?", "NO WAI!!!", "Wow" | `M3F` Mario nods (`yes`), `M4F` resets Mario's clip (`:37-54`) |
| 385 | panicking Toad | -240.5, -171.85 | 1-in-3 when `BowserKey2` or the cheat (`:2`); no gate | 1–2: screams that the apocalypse is coming (walk pose). Dead: 4–5 (copied from d289) | none |
| 399 | **Eddie** | -43.5, -204.35 | only while `TotalStars <= 0`, `Star[39] == false` and `newstar !== true` (`:2`); else hidden | 1: it's so dark in here. 2: just go through this door. Dead: 4 | auto-talk: `standnext = false`, `M1Sta` fires after 6 polled frames (`:8-21`). `M2F` makes `M1Sta` return `false`, so he talks once per room entry (`:32-38`) |

### 2.13 C-10 Upper Hallway (3171)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 240 | "James Bond" Toad | 70.55, -9.65 | gate 10 | 1–8: introduces himself as Bond; looks for a secret passage whose entrance is above some staircase; keeps forgetting where it is; forgets who Mario is | none |
| 251 | Toad | -384.45, -9.65 | gate 10; `_X -= random(50)` | 1–6: the Toad near the Tall Tall Mountain painting pretends to be James Bond; insists there is no secret passage in the castle | none |
| 262 | singer | -559.95, -26.65 | 50 % (`toaddisp1`, used only here); else y 500 | 1–2: sings "Spider-Toad" (walk pose on line 2) | none |
| 273 | Toad | 441.9, -9.55; `_X -= random(50)` | always; 50/50 dialogue (`:3-154`) | (a) gate 30, faces left: 11 lines about wanting to be a Super Smash Bros. Brawl fighter, with a Princess Peach shield move. (b) no gate, `_x -= 90`: the castle is full of secrets; maybe a passage above the Hazy Maze Cave painting | none |
| 284 | joke Toad | 262.45, -9.65; `_X += random(30)` | `toaddisp10 == 1`, gate 21 | 1–7: entered 10 jokes in a contest; "no pun in ten did"; "why aren't you laughing?". Dead: 9–13 | `M6F` Mario shakes his head (`no`, `:71-74`) |
| 295 | burnt Toad | -255.0, -9.55 | `toaddisp10 == 0`, gate 15 | 1–2: touched a flame and can't stop running | walks ±2 px/f (`:11-21`) |
| 306 | broke Toad | -90.45, -10.55; `_X += random(20)` | 50 %, gate 2 | 1–4: lost his money in the 2008 crash. Dead: 6–8 (copied from d240) | none |

### 2.14 C-11 (3190)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 56 | Toad | 144.85, -9.9 | 50 %, gate 1 | 1–2: loves the panoramic window. Dead: 4–6 ("Hungry" filler) and 9–13 (template) | none |
| 67 | Toad | 457.8, -9.9 | 50 %, gate 1 | 1–2: a powerful Sling Star; where does it aim? Dead: same as d56 | none |

### 2.15 C-12 Star Room (3221)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 62 | clock Toad | 241.2, -15.35; `_X += random(30)` | `toaddisp10 == 0`, gate 21 | 1–3: the big clock was imported from a magical place; a whole world inside it. Dead: 5–13 | none |
| 73 | exercising Toad | -337.25, -15.3 | `toaddisp20 == 0`, gate 15 | 1–3: training to run to Bowser's castle when the meteor hits, in case Mario fails | walks ±2 px/f (`:11-21`) |
| 84 | Toad playing **Mewtwo** | -563.0, -14.35 | gate 27, always otherwise | 13 lines, below | see below |
| 95 | hungry Toad | 325.9, -152.9; `_X += random(30)` | `toaddisp10 == 0` (same as d62), gate 27 | 1–6: "Hungry" ×1 … ×6. Dead: 9–13 | `OEF` turns at random intervals (`:11-19`) |
| 106 | Rick-roll Toad | -459.55, -99.6 | `toaddisp20 == 1`, gate 15 | 1–6: three silent lines, sings two Rick Astley lines (walk pose), silence | none |
| 117 | Toad | -131.5, -215.9 | 50 %, gate 27 | 1–2: mocks the "giant spooky staircase". Dead: 4–13 | none |
| 128 | Toad | -98.5, -15.35 | 50 %, gate 1 | 1–2: has waited 12 hours but the room is always night. Dead: 4 | none |
| 139 | Toad | 184.45, -260.85 | 50 %, gate 2 | 1–2: loves leaning over railings. Dead: 4–13 | none |
| 150 | Toad | -395.55, -152.9 | 50 %, gate 27 | 1–3: the Endless Stairs; 32 Shine Sprites break the spell. Dead: 5–13 | none |
| 161 | Toad | 369.45, -14.4 | 50 %, no gate; faces left | 1–3: stomping under a painting of clouds opens a secret course, but which painting? Dead: 5–13 | none |

**Mewtwo (d84).** Lines 1–8 are a boast and a threat. Line 4 makes Mario shake his head, line 5
resets him, line 7 makes him nod. `M6F` (`:73-87`) is meant to slide the Toad back 8 px/f, but has a
typo (§4, item 3). Line 9 "SHADOW BALL" uses the `ShadowBall` face. `M9F` (`:126-140`): Mario plays
`noo`, an `InvertWave` clip is attached to `Course.FrontGFX` at the Toad's position, and `OEF` adds
another every 16 frames. Line 10 is a fake "fatal error" message; `M10F` stops the waves and resets
Mario. Lines 11–12: out of Pokémon power, "TELEPORT". Line 13 is a single space with
`M13Sta = M13End = true`. `M13F` (`:186-209`) fades the Toad out (−6 alpha/f) and lowers
`CameraZoom` by 9 per frame (CharCode clamps it to `Maxzoomout`, `src/as/frame_3/DoAction.as:357-358`).
At alpha 0 it resets the zoom to 100, clears `ToadMessage`, `playpause` and `Char.attack`, writes
`_parent.toaddisp1 = true` (no reader in C-12), sets `Phase = 9000` and removes itself. The removal
happens inside `OEF` at the top of the loop. The rest of that frame's loop then ends the conversation
normally (`T:101-109`), so Mario is freed (compare §4, item 1).

### 2.16 C-2 (2653)

The layer's frame-2 script goes to frame 3 when `BowserKey2` or the cheat is set
(`src/as/DefineSprite_2653_C-2BackGFX/frame_2/DoAction_2.as:1-8`). Frame 3 removes depth 60 and
places a new Toad there.

| Frame/Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| f1 d60 | fan Toad | -71.5, -6.5 | before `BowserKey2`; only when `lastStarnamenum == 1` (the last star collected was King Bob-omb's), else removed (`2653/f1/d60:3,67-72`); gate 1 | 1–6: amazed Mario beat King Bob-omb; "you're my hero" | faces left |
| f3 d60 | fan Toad | -91.5, -6.5 | after `BowserKey2`; when `Star[1]` (`2653/f3/d60:3`); gate 4 | same lines (slightly different last line) | line 3 mood `"Talking"` (§4, item 2) |

### 2.17 C-2-2 (2844)

The room has five breakable boxes and Star Coin 61 at (374.9, -72.55). Henry (d392) stands at
(402.6, -60.75), next to the coin and behind the box at (337.7, -46.75)
(hypothesis: the box seals him in).

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 392 | **Henry** | 402.6, -60.75 | `StarCoin[61] !== true` (`:2`) | 1–8: snoring (`Sleep`); wakes; the blocks are broken; trapped "over 9,000 years"; Mario saved him; "YES!!!"; runs off laughing | `M2F` turn; `M5F` turn; `M7F` faces left; `M8F` (`:103-124`) runs left 4 px/f. Below x 100 it lowers `CameraZoom` 1/f, then clears `ToadMessage`, `playpause` and `Char.attack` and removes itself. Line 2 mood `"Wake-up"` (§4, item 2) |
| 392 | Henry (rescued) | moved to (-376, 42) | `StarCoin[61] == true` (`:126-141`) | none | stands `Happy` beside his friend. Removes `bz` (the prompt), clears `M1`, `BP`, `onEnterFrame` (see §4, item 9) |
| 403 | Henry's friend | -336.45, 42.3 | before the coin (`:2-85`), gate 1 | 1–7: the room makes him sad; his best friend Henry vanished here "over 9,000 years ago" after going for ice cream in Snowman's Land | `M2F`, `M5F` turn |
| 403 | Henry's friend | same | after the coin (`:86-186`), no gate | 1–6: "HENRY!!!"; reunited; "Henry:" thanks the player (by name) for freeing him from the wall and lets him keep the Star Coin; Star Coins unlock Level Designer items | `M1F`–`M4F` turn to alternate between Henry and Mario. `M6F` (`:166-185`) makes him `Happy` for good, sets line 1 to a short "Thank you!" (walk pose) and clears line 2 |

### 2.18 C-3 (2859)

The Toad is on frames 1–5. The layer stops on frame 4 or goes to 5 (`BowserKey1 && Star[50]`, or
the cheat; `src/as/DefineSprite_2859_C-3BackGFX/frame_4/DoAction_2.as:1-8`). Frame 6, where it is
removed, is never shown.

| Depth | Speaker | Position | Lines | Effects |
|---|---|---|---|---|
| 34 | lonely Toad | 82.5, -7.75 | 1–4: glad to see someone; Bowser scared the Toads away; hopes they return as the Shines come back | faces left; line 1 walk pose, line 2 idle (`2859/f1/d34:2-46`) |

### 2.19 C-3-2 (2875)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 26 | Toad | 221.5, -6.6 | gate 3 | 1–2: recommends the Tidal Isles (beaches, sunken treasure, fish) | faces left |

### 2.20 C-4 (2894)

The layer stays on frame 1 with ≥ 5 Star Coins (or the cheat), else frame 2. Both frames hold the
Toads (`src/as/DefineSprite_2894_C-4BackGFX/frame_1/DoAction.as:2-10`).

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 41 | **Eddie** (first visit) | -779.9, -396.05 | `TotalStars <= 0 && Star[39] == false` (`:2`) | 1: "give me the Shine Sprite". 2: he will guard the Shine Sprite Orb. 3: "....". 4: every Shine collected now goes to the Orb. 5: enough Shines will break Bowser's spells. 6: next Shine is behind a door on the left of the Main Room. 7: he will guard against Kamek and Bowser | see below |
| 41 | Eddie (later) | same, faces left | otherwise (`:106-193`) | 1: "Hi Mario!" (hard-coded name). 2 by star count: 1–10 → many Shines hidden in the castle; 11–21 → quite a few collected; 22–29 → a lot, plus line 3 "still more to go"; `Star[36]` → Bowser beaten, more to do; ≥ 30 without `Star[36]` → so close to beating Bowser | none |
| 52 | Toad | 675.9, -6.5 | gate 22 | 1–2: Peach forgot to build a bathroom | walks ±2 px/f, turns every 33 f (`:5-15`) |
| 63 | Level Designer Toad | 194.45, -6.5 | always | 1–4: jump into the Level Designer, share levels, but the kingdom still needs saving | faces left |
| 74 | Toad | 384.45, -6.5 | 50 % (`:6-9`) | 1–3: humming, a scream, "I got a paper cut" | faces left |
| 85 | Toad | -191.5, -117.1 | 50 % (`:3-6`) | 1: doesn't remember this hallway. Dead: 3 | none |
| 114 | Toad | 978.45, -6.5 | always | 1: Star Coins unlock Level Designer items and these doors | faces left |

**Eddie, first visit (d41).** He auto-talks (`standnext = false`). `M1Sta` fires after 6 polled
frames and turns Mario left (`:8-16`). `M2F` (`:33-41`) turns line 1 into the "I'll guard the Orb"
line with a Z start, for later talks. `M3F` (`:52-60`) clears line 2, so later talks are one line.
It also plays Mario's `returnstar`. That animation is in sprites 1528 (Mario) and 1979 (Luigi).
Frame 97 fades in the Orb clips (`FrontGFX.st`, `FrontGFX.s`, `BackGFX.s`) and sets
`_root.Star[39] = true`. Frame 117 sets it again, then calls `CalculateStars()`, `SaveFile()` and
`Restartcoins()`. Frame 123 sets the Orb alpha from `TotalStars` and turns Mario left
(`src/as/DefineSprite_1528/frame_97/DoAction.as:1-7`, `frame_117/DoAction.as:1-5`,
`frame_123/DoAction.as:1-5`; 1979 is identical).
So the tutorial star is recorded when Mario hands it to Eddie. `M7End` (`:97-104`) sets
`_parent.SaveGame = true` on the Z press. The layer's `onEnterFrame` then attaches `SaveMessage`
(the save prompt) and holds Mario idle until `DoneWithHighScores`
(`src/as/DefineSprite_2894_C-4BackGFX/frame_1/DoAction.as:11-29`). The C-4 and C-4H front covers
(2898, 3135) also react to `Star[39]` (see worlds-1-7-castle-mini.md).

### 2.21 C-4H (3131)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 9 (`td1`) | elevator Toad | -397.4, -208 | gate 5 | 1–3: hello; elevators are fun, he could ride all day | rides a moving platform. `MovingGreenPlatform_20` writes `_parent.td1._y` each frame (`…/PlaceObject2_977_MovingGreenPlatform_20/…:14`). Empty `OEF` |
| 99 (`td2`) | elevator Toad | -337.4, -208 | gate 12 | 1–3: "WEEE… er… Wii!" | faces left; rides `MovingGreenPlatform_97` (`:14`) |
| 32 | Toad | -313.45, -180.15 | gate 2 | 1–7: the elevator was crowded, so they added the Sling Star; jump in and press X | line 7 walk pose |
| 110 | Brawl Toad | -141.5, -524.4 | 50 %, gate 13 | 1–10: wants to be a Brawl fighter; his moves; the Peach-shield joke | faces left |
| 121 | jealous Toad | 177.0, -6.8 | `toaddisp10 == 0`, gate 25 | 1–13: impressed by `TotalStars` (in the text); jealous; then the full "staring" template (§1.4) | turns, Mario `no`/`noo`/`talk` reactions, permanent `Mad` and "Go away" afterwards (`:60-215`) |
| 162 | sneezing Toad | 137.0, -6.8 | `toaddisp10 == 1`, gate 25; faces left | 1–3: a huge sneeze, apology. Dead: 5–9 | `M2F` Mario `noo`, `M3F` reset (`:31-48`) |
| 140 | panicking Toad | -170.45, -102.3 | 1-in-3 with `BowserKey2` or the cheat; no gate | 1–3: what is Bowser doing with that meteor; "we're all gonna die" (walk pose on 2). Dead: 5 | none |
| 151 | texture Toad | -221.5, -524.4 | 50 %, gate 20 | 1–4: the game reuses Super Mario 64 textures, but this room isn't in SM64. Dead: 6–10 (copied from d110) | none |
| 173 | **Eddie** (intro) | -262.45, -524.4 | `TotalStars <= 0 && Star[39] == false`; else y 400 | 1: take the Sling Star instead of the elevator. 2: it's faster, installed as a party surprise. 3: before Bowser came. 4: jump in and press X | below |

**Eddie in C-4H (d173).** Auto-talk after 6 polled frames (`:8-21`). `M2F` (`:32-42`) sets
`OEF2` to keep `_root.Camcenter` on `Course.FrontGFX.ss1` during lines 2–3. `OEF2` runs after the
engine's own `Camcenter = this`, so it wins. (Hypothesis: `ss1` is the front half of the Sling Star;
the BackGFX Sling Star has `otherstar = "ss1"`.) `M2F` also makes line 1 start on Z. `M4F`
(`:63-76`) returns the camera and swaps `M1Sta` for a counter: about 11 frames after the
conversation ends, Eddie moves to `_y = 500` and `M1Sta` becomes undefined. He leaves, and the player
follows him up the Sling Star.

### 2.22 C-7 Basement (3007)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 103 | Toad by the slide | 359.2, 42.45 | 2 in 3 (`random(3) < 1` hides, `:3-6`), gate 3 | 1–4: why build a one-way slide? | none |
| 123 | Toad | -695.3, 42.45 + `random(180) + random(2)*330` px on x | always | 1–5: a hidden door in this hallway shows only its frame outline; can't find it | `OEF` turns every 33 f (`:5-13`) |
| 134 | Toad | 166.9, 41.75 | `toaddisp10 == 0`, gate 15 | 1–3: a secret hallway that is vertical. Dead: 5–13 | none |
| 145 | scared Toad | -266.0, 42.05; `_X -= random(50)` | `toaddisp10 == 1`, gate 11 | 1–3: he is *not* entering Hazy Maze Cave, not scared, just doesn't feel like it. Dead: 5–9 | none |

### 2.23 C-8 (3115)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 176 | "platypus" | 384.35, 25.05; `_X += random(400)` | always | 1–9: pretends to drown; "just kidding"; not a Toad but a platypus in a Toad costume, checking the castle water for the Aquatics Sanitary Society | sine bob ±5 px and turns every 33 f (`:3-18`); lines 6–9 switch idle/walk |
| 187 | Toad | 1082.4, 38.0 | `toaddisp10 == 0`, gate 15 | 1–3: the switches up there drain or flood the water. Dead: 5–13 | none |
| 198 | singing Toad | 873.45, 38.0 | `toaddisp10 == 1` | 1: sings "I'm standing underwater" (walk pose). Line 2 is missing, so 3–9 are dead | none |
| 209 | scared Toad | 255.95, -14.55 | `toaddisp20 == 0`, gate 17 | 1–3: paralysed with fright next to the evil painting | none. Dead: 5–13 |
| 220 | Toad | 748.95, -26.9 | `toaddisp20 == 1` | 1: Bowser is upstairs (before `BowserKey2`) / beyond this door (after, or cheat) (`:11-18`). 2: go defeat him (walk pose). Line 3 missing; 4–9 dead | none |

### 2.24 C-9 (3143)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 45 | chanting Toad | 160.45, -110.35 | 50 %, gate 1 | 1: chants "Obama!!" (walk pose). Line 2 missing; 3, 5, 6, 9–13 dead | none |

### 2.25 M1-1 Shifting Sand Land (7022)

| Depth | Speaker | Position | Appears | Lines | Effects |
|---|---|---|---|---|---|
| 426 | Toad | 430.45, 101.85 | always (see §4, item 6) | 1–2: it's so hot here | none |
| 437 | excavation Toad | 1630.4, 101.1 | always, faces left | 1–2: the excavation teams haven't dug up this temple; the sand isn't normal | `M1F`/`M2F` face left (`M1F` is overwritten, §4 item 8) |
| 448 | Toad up high | 459.5, -360.45 | 50 % (`random(2)`) | 1–2: so high up; why did he take that Sling Star | none |

---------------------------------------------------------------------------

## 3. Global variables NPC scripts read and write

| Variable | R/W | Where |
|---|---|---|
| `_root.TotalStars` | R | star gate (`T:217`); C-1 d289, d359; C-4 d41; C-4H d121, d173 |
| `_root.CheatCastleUnlock` | R | star gate (`T:217`); C-1 d385; C-4H d140; C-8 d220 (and the C-2/C-3/C-4 layer scripts that choose frames) |
| `_root.Star[1]`, `Star[36]`, `Star[39]` | R | C-2 f3 d60; C-4 d41; C-1 d399, C-4 d41, C-4H d173 |
| `_root.Star[39]` | W (indirect) | Mario/Luigi `returnstar` animation started by C-4 Eddie (§2.20) |
| `_root.lastStarnamenum`, `_root.newstar` | R | C-2 f1 d60; C-1 d399 |
| `_root.Starnum` | R | 5-7 d63, d91 (and the 5-1 layer frame) |
| `_root.StarCoin[61]` | R | C-2-2 d392, d403 |
| `_root.BowserKey2` | R | C-1 d385, C-4H d140, C-8 d220 (and the C-2 layer frame) |
| `_root.CurrentPlayer` | R | in the text: C-1 d267/289/322, C-2-2 d403, C-4H d9/d32, C-7/C-8/C-4H/… template line 8, 5-7 d80, 8-E1-2-2 |
| `_root.ToadMessage` | W | engine (`T:135`, `T:169`); hooks that leave: C-2-2 d392, C-12 d84, 8-6 d323 |
| `_root.playpause`, `Course.Char.attack` | W | engine (`T:104-105`, `T:147-151`); same leaving hooks |
| `Course.Char.attackFrame`, `xspeed`, `yspeed`, `_xscale` | W | engine (`T:148-163`); C-4 d41 `M1Sta` turns Mario |
| `Course.Char.charClip.frame` | W (`gotoAndPlay`) | reaction animations (§1.3) |
| `_root.Camcenter` | W | engine (`T:174`); C-4H d173 `OEF2` |
| `_root.CameraZoom` | W | engine (`T:186-206`); C-2-2 d392, C-12 d84, 8-6 d323 |
| `Course.BackGFX` frame | W | 8-6 d323 `gotoAndStop(4)` |
| `Course.FrontGFX` children | W | C-12 d84 attaches `InvertWave` |
| `_parent.SaveGame` | W | C-4 d41 → save prompt |
| `_parent.toaddisp1/2/3/8/10/20`, `_parent.toadmove4` | R/W | room-local exclusive picks (§1.2). `toaddisp1` is also written by C-12 d84 and 8-6 d323, where nothing reads it |
| `_parent.td1/td2` | R by platforms | C-4H elevator riders |

---------------------------------------------------------------------------

## 4. Bugs and oddities

1. **8-6: Mario would stay frozen after the captive Toad leaves, if the engine finished its
   handler.** *Checked in Ruffle (session 3): it does not freeze there.* After `M9F` removes the
   Toad, Ruffle runs none of the engine's remaining lines, so `playpause` and `Char.attack` stay
   `false` and Mario can move (`tools/research/ingame-probe/README.md`, toad-8-6). Ruffle stops a
   handler whose own clip was removed, but keeps running one that belongs to another clip; the
   ad-hoc test cited below was of the second kind. **Adobe Flash Player 32.0.0.387 behaves the
   same:** the same probe run there (`tools/research/flashplayer/`) shows no writes after `M9F`, and
   Mario walks off (x 860 → 1445). So there is no soft-lock in either player.
   Original analysis: `M9F` clears `playpause`/`Char.attack`, then removes the Toad
   (`5448/f1/d323:144-159`). The hook is called from the engine's phase-start block (`T:142-145`).
   After it returns, the same block runs `Char.attack = true`, `attackFrame = "Talk"`, zero speed and
   `_root.playpause = true` (`T:146-151`), and `_root.Camcenter = this` points at the removed clip
   (`T:172-174`). No Toad frame runs again to undo this. Only `StartChar` resets `playpause`
   (`src/as/frame_3/DoAction.as:93`). AVM1 keeps running a function after its clip is removed: in Ruffle
   0.8.0, statements after `this.removeMovieClip()` in the same `onEnterFrame` still ran
   (`tools/research/avm1-order` harness, ad-hoc script). The pause menu is not blocked by
   `playpause` (`src/as/DefineSprite_820/frame_1/DoAction.as:9-14`), so leaving the course is a way
   out (hypothesis). C-12's Mewtwo avoids this because its removal runs inside `OEF` at the top of the
   loop (§2.15).
2. **Mood names that are not head labels.** `"Talking"` (`2565/f1/d311:31`, `2653/f3/d60:26`) and
   `"Wake-up"` (`2844/f1/d392:16`). Sprite 2524's labels are `Smile, Talk, Sad, Mad, Shocked, Happy,
   Confused, Crazy, Sleep, WakeUp, ShadowBall`. `ChangeFrame` is `gotoAndPlay(Mood)`
   (`src/as/DefineSprite_2524/frame_1/DoAction.as:1-4`). With an unknown label the head keeps playing
   past the end of its current face into the next ones until the mood changes (hypothesis on the
   visible result). For `"Wake-up"` this happens to run from `Sleep` into the `WakeUp` frames.
3. **Mewtwo slide typo.** `M6F` sets `sped = 8` but its `OEF` uses `speed`, which this Toad never
   sets (`3221/f1/d84:76-86`). `_X + undefined` is `NaN`; in Ruffle setting `_x` to `NaN` leaves it
   unchanged. `NaN - 1 <= 0` is true in AVM1 (`<=` is `!(b < a)`), so the `OEF` clears itself on its
   first frame. Result: no knock-back slide.
4. **Mewtwo's first wave uses an undefined depth.** `attachMovie("InvertWave", "InvertWave" + depth,
   depth, …)` with no `depth` variable (`3221/f1/d84:129`). Later waves use `getNextHighestDepth()`
   (`:136`). Whether the first wave appears is not checked (hypothesis: NaN depth → 0 or failure).
5. **C-12 d62 and d95 test the same value.** Both show only when `toaddisp10 == 0`
   (`3221/f1/d62:8`, `d95:8`), so they appear together (50 %) or not at all. Every other pair tests 0
   and 1. Probably one should test `== 1` (hypothesis).
6. **M1-1 d426 never hides.** `if(random(false)) _Y = 500;` (`7022/f1/d426:3-6`). `random(0)` is 0
   (checked in Ruffle), so the hide branch is dead. d448 in the same room uses `random(2)`.
7. **Unreachable dialogue.** A line number is missing before copied text in 31 handlers, so the
   later lines never show. Gaps: C-1 d385 (M3), d399 (M3); C-4 d85 (M2); C-4H d140 (M4), d151 (M5),
   d162 (M4); C-7 d134, d145 (M4); C-8 d187, d209 (M4), d198 (M2), d220 (M3); C-9 d45 (M2); C-10
   d284 (M8), d306 (M5); C-11 d56, d67 (M3); C-12 d62, d150, d161 (M4), d95 (M7), d117, d128, d139
   (M3); 2-2A d424 (M3); 2-4 d1351 (M4); 5-7 d80 (M4 set `undefined`), d91 (M2 `undefined`);
   8-E1-1 d268 (M2), 8-E1-2 d99 (M3), 8-E1-2-2 d388 (M5) (all three set `undefined`). The tutorial ones
   look like deliberate truncation of the C-1 d348 copy. The rest are copy-paste leftovers.
8. **A facing set in `M1F` is overwritten.** The engine calls `M<n>F` (`T:142-145`) before its
   phase-1 face-Mario code (`T:152-164`). So `M1F` turns in 2-2 d694 (`:14-17`), 2-4 d1351
   (`:14-17`), M1-1 d437 (`:15-18`) and C-2-2 d403 (after-coin `M1F`, `:100-103`) have no effect.
   Only the `M2F`+ turns show.
9. **C-2-2 Henry's "parked" branch.** It sets `onEnterFrame = null` and `BP = null`
   (`2844/f1/d392:126-141`). If the load handler runs before the sprite's frame-1 script (which the
   defaults assume), both are undone: `null == undefined` is true (`T:92`), and `BP` is redefined
   unconditionally (`T:67`). This is harmless, because `bz` is removed and the default `M1Sta`
   cannot fire.
10. **Eddie says "Hi Mario!"** with a hard-coded name (`2894/f1/d41:111-112`), while other Toads
    use `_root.CurrentPlayer`. Cosmetic, visible when playing as Luigi.
11. **Engine default line.** `M1Sta`/`M1End` return the function `BP`, not `BP()` (`T:18-25`).
    In Ruffle 0.8.0, `function == true` is `false`, so the default line never starts. This answers
    level-objects.md §10 Q4 for Ruffle. No placement relies on it: hidden Toads without `M1Moo` are
    the only users.

---------------------------------------------------------------------------

## 5. Open questions

1. *Resolved: `load` runs before frame 1, so the star gate and the defaults work as intended (level-objects.md §10 Q1).* Load vs. frame-1 order (level-objects.md §10 Q1). The star gate (`T:217`) and the defaults
   (`T:1-59`, `if(… == undefined)`) only work as intended if the placement's `onClipEvent(load)` runs
   before the sprite's frame-1 script. Confirm with the AVM1 harness, using a placed clip with a
   clip action.
2. *(Resolved)* Item 1 of §4 (8-6 soft-lock) in Adobe Flash Player: no soft-lock there either
   (Flash Player 32.0.0.387, `tools/research/flashplayer/README.md`).
3. Are Toads parked at `_y = 400/500/2000` always off-screen and out of reach? (BackGFX floor levels
   are around −30…+150 in these rooms.)
4. 5-1 stars 3–5: does jumping from frame 3 straight to frame 5–7 really build depths 1265/1276
   from their frame-4 records? (§2.5)
5. How does the tutorial star stay unrecorded (`Star[39] == false`) until Eddie takes it, given
   that `ShineSpriteClip` sets `Star[starnum]` on pickup and 8-E1-2-2 frame 4 has a shine with
   `starnum = 39`? (Probably the intro flow never collects that clip; see bosses-cutscenes.md
   `Intro2`.)
6. What is `Course.FrontGFX.ss1` in C-4H (camera target of Eddie's `OEF2`)?
