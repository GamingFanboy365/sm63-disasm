# Boot, preloader, context menu, save system and menu flow

Scope: root frames 1–2 and 6–17, the preloader sprite tree (2111), the site-check
sprite (2126), the Newgrounds ad sprite (2124), the title sprite (9339), the
main/file-select menu sprite (9536, instance `m`), the course-select star clips
(9548/9645) and the LD menu sprite (9749, navigation only). Frames 3–5 (engine,
level designer) are only referenced where boot/menu code calls into them.

All paths are relative to `src/as/`. Character placements (which sprite sits on
which frame/depth) were read from the SWF tag stream with the same parser as
`tools/swfindex.py`; they are not visible in `data/root_timeline.md` when the
instance is unnamed. Text-field variable bindings come from DefineEditText tags.

## 1. Overview

```
frame 1  (stop)  preloader 2111 + site check 2126 + NG ad 2124, context menu, deepObjectCopy
   | 2111 finishes coin game (or Skip)  -> _root.play()
frame 2          save system + LD save + star names + Restartcoins; places exported menu clips
frame 3-5        engine / LD code (out of scope), no stop()
frame 6  (stop)  splash sprite 9280 (341 frames) -> _root.nextFrame()
frame 7  "Title" title sprite 9339; click 9298 -> TitleScreenTransition -> gotoAndStop("File Select")
frame 8  "File Select" start file-select music, nextFrame() immediately
frame 9          LoadFile(); main menu sprite 9536 ("m"): Start/Story/Extras/Options/Credits/Cheat
   | Play a file -> MenuBlackTrans -> _root.nextFrame()
frame 10         decide start point: Intro (new file) / Castle / 8-E3-1 -> "Courseframe"
frame 11 "CourseSelect", 12 "MiniCourseSelect" (reached from paintings via gotoCourseSelect)
frame 15 "LDMenu" (from Extras), 16 "GameOver", 17 unlabelled attract loop (unreachable?)
```

The root timeline has 25 frames at 32 fps (`data/root_timeline.md`). Navigation is
by `_root.gotoAndStop(label)`; menus are driven by `onEnterFrame`/`onMouseDown`
handlers on MovieClips rather than Button objects (only 7 scripted DefineButton2s
exist in the whole SWF).

AS2 semantics that matter here: `_root.X = function(){}` is an ordinary assignment
executed in statement order, and calling an undefined function is a silent no-op.
Several boot-time calls rely on (or are neutralised by) this, see §4.6.

## 2. Boot sequence, frame by frame

### Frame 1 (`frame_1/DoAction.as`, `DoAction_2.as`, `DoAction_3.as`)

Placed characters: shape 2091 (d1), `preloader` = sprite 2111 (d2), sprite 2124
NG-ad holder (d22), sprite 2126 site check (d37), shape 2127 (d39).

1. Defines context-menu handlers (`frame_1/DoAction.as:1-68`) — see §3.
2. `stop()` (`frame_1/DoAction.as:69`). Root stays on frame 1 until the preloader
   calls `_root.play()`.
3. `System.security.allowDomain("*")` and
   `System.security.loadPolicyFile("http://runouw.com/crossdomain.xml")`
   (`frame_1/DoAction.as:70-71`).
4. Builds and installs the custom context menu on `_root` (`:72-82`).
5. Initialises preloader state on `_root`: `block1..3=false`, `block3count=0`,
   `TotalCoins=0` (`:83-87`).
6. Installs `_root.onEnterFrame` computing
   `percentloaded = round(getBytesLoaded/getBytesTotal*100)` and copying it to
   `percenttext` (`:88-92`). This handler stays active until something else
   assigns `_root.onEnterFrame` (frame 10 / `StartChar` paths do). No text field
   is bound to `percenttext` (only `_root.TotalCoins`, edit-text 2095, is shown in
   the preloader), so `percenttext` appears unused.
7. `function deepObjectCopy(obj)` (`frame_1/DoAction_2.as:1-48`): recursive clone
   used by every save/load routine. Primitives are returned as-is; boxed
   Boolean/Number/String are re-boxed; objects with `__constructor__` use
   `clone()` if it returns the same prototype, else `new obj.__constructor__()`;
   Arrays → `[]`; other objects → `{}`; own properties copied recursively via
   `arguments.callee`. Bug: the guard tests `object instanceof Button/TextField/
   MovieClip` where `object` is an undefined identifier (should be `obj`), so the
   MovieClip/TextField exclusion never triggers (`:3`).
8. `NewgroundsAPI.connectMovie(8160)` (`frame_1/DoAction_3.as:1`). The SWF has no
   DoInitAction tags and no `__Packages` scripts (`data/tag_stats.csv`), so
   `NewgroundsAPI` is undefined in this build and this call, the ad loader in
   sprite 2124 and the NG buttons 2117/2122 are all no-ops (hypothesis: the NG API
   class was stripped from this copy).

### Frames 1→2 transition
Driven by the preloader sprite (§7): either 2111 reaches its frame 49
(`DefineSprite_2111/frame_49/DoAction.as:1` → `_root.play()`), or the Skip button
calls `Skip()` → `_root.play()` (`DefineSprite_2111/frame_1/DoAction.as:20-28`).

### Frame 2 (`frame_2/DoAction.as`; `frame_2/DoAction_2.as` = input/math helpers, out of scope)
Order of execution in `frame_2/DoAction.as`:

| Lines | Action |
|---|---|
| 1 | `_root.File = "A"` (current save slot) |
| 2-257 | define `SaveFile`, `LoadFile`, `DeleteFile`, `DeleteHighScores`, `SaveHighScores`, `CopyFile` |
| 258-286 | open SharedObject, first-run initialisation or partial preload (§4.6) |
| 287 | `_root.LoadLDCourse(0)` — **before** it is defined at :395, so a no-op at boot |
| 288-371 | define `CalculateStars`, `CalculateStarCoins`, `CalculateFilesInfo` |
| 372-439 | define `SaveLDCourse`, `LoadLDCourse` (§5) |
| 440-571 | `StarNameArray[0..64]`, `StarDescArray[0..64]` (star titles shown in course select) |
| 572-701 | define and call `Restartcoins()` (resets per-level coin/powerup state) |
| 702-708 | define `RestartFludd()` |

Frame 2 also places many exported clips (MenuTransition 2133, MenuRedTrans 2152,
MenuBlackTrans 2153, MenuGreenTrans 2154, MenuMessage 2157, TitleScreenTransition
2162, HighscoresScreen 7536, StarcoinMessage 7555, SaveMessage 7556, …). Each of
these has a frame-1 guard `if(trans == true) … else { swapDepths(0);
removeMovieClip(); }` (e.g. `DefineSprite_2153_MenuBlackTrans/frame_1/DoAction.as:16-20`),
so the timeline instances delete themselves immediately (hypothesis: placed only so
the assets load before use / are instantiated once).

### Frames 3–5
Engine and level-designer function definitions plus global defaults
(e.g. `frame_3/DoAction_2.as:425-460` sets `BgVolume=100`, `MuteBGMusic=false`,
`AutoQuality=true`, `BGquality="MEDIUM"`, `CurrentPlayer="Mario"`, `WiiMode=false`,
`screensizeX/Y=450/300`, cheat flags `false`). No `stop()`, so the head runs on.

### Frame 6 (`frame_6/DoAction.as:1`)
`stop()`. Places sprite 9280 (341-frame splash). 9280 frame 64 holds for 64 ticks
then resumes (`DefineSprite_9280/frame_64/DoAction.as:1-12`); frame 341 calls
`_root.nextFrame()` (`DefineSprite_9280/frame_341/DoAction.as:2`) → Title. Button
9239 (placed on 9280 frame 158) opens `http://runouw.com`
(`DefineButton2_9239/BUTTONCONDACTION on(release).as:2`).

## 3. Context menu (`frame_1/DoAction.as`)

`new ContextMenu(menuHandler)`, `hideBuiltInItems()`, assigned to `this.menu` on
`_root` (`:72-82`). Items (index = `customItems[i]`):

| i | Initial caption | Handler | Effect |
|---|---|---|---|
| 0 | Runouw's Website | `ContextHomepage` | `getURL("http://www.runouw.com","_blank")` (`:26-29`) |
| 1 | Turn Auto Quality On | `ContextAutoQuality` | `_root.AutoQuality = !AutoQuality` (`:33-36`) |
| 2 | Mute Background Music | `ContextMuteBGMusic` | toggles `_root.MuteBGMusic`; true → `_root.StopBGsong()`, false → `_root.PlayMusicAndIntro()` (`:37-48`) |
| 3 | Low Quality | `ContextQualityLow` | `_quality="LOW"`, `BGquality="LOW"` (`:49-53`) |
| 4 | Medium Quality | `ContextQualityMedium` | `"MEDIUM"`/`"MEDIUM"` (`:54-58`) |
| 5 | High Quality | `ContextQualityHigh` | `"HIGH"`/`"HIGH"` (`:59-63`) |
| 6 | Best Quality | `ContextQualityBest` | `_quality="BEST"`, `BGquality="HIGH"` (`:64-68`) |

`menuHandler` (on right-click, `:1-25`) relabels item 1 ("Turn Auto Quality
Off/On") and item 2 ("Unmute/Mute Background Music") from current state, puts
separators before items 1 and 3, and sets `enabled=true` on items 4–7 (index 7 does
not exist). `ContextEmail` (`:30-32`) and `showItem` (`:74`) are defined but unused.
`StopBGsong`/`PlayMusicAndIntro` are defined in frame 3
(`frame_3/DoAction_3.as:173`, `:209`), so the mute item does nothing useful while
still in the preloader.

## 4. Save system (`frame_2/DoAction.as`)

### 4.1 SharedObjects

| SO name (`SharedObject.getLocal`) | Root alias | Used for | Evidence |
|---|---|---|---|
| `SuperMarioSunshine128SavedFile` | `_root.savedfiles` | 4 game save slots + coin high scores | `:5, :81, :214, :240, :258` |
| `SuperMario63LDSavedFile` | `_root.LDsavedfiles` | 3 level-designer slots | `:374, :397` |

No `localPath` argument is given, so the Flash Player default path (derived from
the SWF URL) applies. The main SO name is inherited from Runouw's earlier
"Super Mario Sunshine 128" (hypothesis based on the name only). Only two explicit
`flush()` calls exist in the entire SWF: in `SaveFile` (`:76`) and `LoadFile`
(`:136`). `SaveHighScores`, `DeleteHighScores` and `SaveLDCourse` only modify
`.data`; they persist at the next `SaveFile`/`LoadFile` flush or the player's
implicit flush when the movie unloads.

### 4.2 Keys in `SuperMarioSunshine128SavedFile.data`

`X` ∈ {A,B,C,D} (slot letter; loops map i=0..3 → "A".."D", e.g. `:7-24`).

| Key | Type / size | Default (from `DeleteFile`) | Meaning |
|---|---|---|---|
| `FileExists` | Boolean | absent until first `SaveFile` (`:75`) | "SO initialised" marker |
| `File{X}Star` | Array, 65 entries | `[""` + 64×`false]` (`:153-156`, `:194`) | Shine Sprite flags; index 1..64 = `StarNameArray[1..64]`; [0] is a `""` pad |
| `File{X}Fludd` | Array, 12 entries | `[""` + 11×`["",false,false,false]]` (`:157-160`, `:195`) | per-course FLUDD nozzle unlocks, `[course][1]`=Hover, `[2]`=Rocket, `[3]`=Turbo |
| `File{X}StarCoin` | Array, 65 entries | `[""` + 64×`false]` (`:161-164`, `:196`) | Star Coin flags, index 1..64 |
| `File{X}BowserKey1` / `2` / `3` | Boolean | `false` (`:168-179`, `:197-199`) | Bowser keys |
| `File{X}DoorOpenedArray` | Array, 14 entries | 14×`false` (`:180-190`, `:200-206`) | unlocked doors, index 0..13 |
| `RecordCoin1` … `RecordCoin11` | Number | `0` (`DeleteHighScores`, `:212-237`) | best coin count per course; **global, not per slot** |

Total: 28 per-slot keys + `FileExists` + 11 high-score keys = 40 keys.

Index evidence for the arrays (writers are outside this scope):
- `Star[n]=true` from the Shine Sprite clip (`DefineSprite_1002_ShineSpriteClip/frame_1/DoAction.as:48`),
  `Star[39]` (tutorial, `DefineSprite_1528/frame_117/DoAction.as:2`), `Star[36]`
  (final battle, `DefineSprite_10706/frame_1/DoAction.as:3`).
- Course select reads main-course stars as `Star[(L-1)*5 + s]`, s=1..5, L=1..7 →
  indices 1..35 (`frame_11/DoAction.as:31`, `DefineSprite_9548/frame_1/DoAction.as:4`),
  and mini-course stars as `Star[N*3 + 51 + s]`, s=1..3, N=1..3 → 55..63
  (`frame_12/DoAction.as:31`, `DefineSprite_9645/frame_1/DoAction.as:4`). This
  matches `StarNameArray[1..35]` (7 courses × 5) and `[55..63]` (Pyramid, Wet-Dry,
  Clock) in `frame_2/DoAction.as:444-569`.
- `StarCoin[k]`, k=1..64 (`StarCoinNum` values 1..64 in placed
  `DefineSprite_2841` instances; write at `DefineSprite_2841/frame_1/DoAction.as:14`).
  Course select counts `StarCoin[(L-1)*6 + i]`, i=1..6 (→1..42) for main courses
  (`frame_11/DoAction.as:9`) and `StarCoin[N*3-3+i+49]`, i=1..3 (→50..58) for minis — **bug:** the coins placed in M1–M3 are numbered 43–51 (`data/level_objects.csv`, `StarCoinNum`), so this count is off by 7 and misses M1's coins (see `docs/engine/hud-ui.md`)
  (`frame_12/DoAction.as:9`).
- `FluddArray[_root.Playinglevel][1|2|3] = true` set by Hover/Rocket/Turbo nozzle
  boxes (`DefineSprite_997_HoverFluddBox/frame_2/DoAction.as:1`,
  `DefineSprite_2344_RocketNozzleBox/frame_2/DoAction.as:1`,
  `DefineSprite_2338_TurboNozzleBox/frame_2/DoAction.as:1`); read by
  `_root.ChangeFludd` (`frame_2/DoAction_2.as:291-327`). 11 course slots match
  `Playinglevel` 1..11 (mini courses use `Playinglevel = N+8`,
  `frame_3/DoAction_3.as:568`).
- `DoorOpenedArray[dooropenarray] = true` in door clips
  (`DefineSprite_966_MainDoorClip/frame_3/DoAction.as:18`).
- `RecordCoin{lastPlayinglevel}` updated from `_root.TotalCoins` on the
  high-score screen (`DefineSprite_7536_HighscoresScreen/frame_1/DoAction.as:54-57`).
  Main courses use 1..7, minis 9..11 (`frame_11/DoAction.as:2`,
  `frame_12/DoAction.as:2`); the high-score list sprite shows 1–7 and 9–11, skipping 8
  (`DefineSprite_762/frame_1/DoAction.as:1-10`).

### 4.3 Live state vs. slot mirrors

Three layers exist: (a) live progress `_root.Star`, `FluddArray`, `StarCoin`,
`BowserKey1..3`, `DoorOpenedArray`; (b) per-slot mirrors `_root.File{X}Star`,
`File{X}Fludd`, `File{X}StarCoin`, `File{X}BowserKey1..3`, `File{X}DoorOpenedArray`;
(c) `savedfiles.data.*`. `_root.File` selects which slot (a) belongs to.

### 4.4 Functions

- **`SaveFile()`** (`:2-78`): for each slot, mirror ← deep copy of live state if
  it is the current slot, else ← deep copy of SO data (`:25-44`); then SO ← deep
  copy of all mirrors (`:47-74`); `FileExists=true`; `flush()`;
  `CalculateFilesInfo()`. RecordCoin is not written here. Callers: star-get
  sequences (`DefineSprite_1157/frame_52/DoAction.as:14`,
  `DefineSprite_1830/frame_53/DoAction.as:14`), tutorial/ending
  (`DefineSprite_1528/frame_117`, `DefineSprite_1979/frame_117`,
  `DefineSprite_10706/frame_1`), save prompts (`DefineSprite_7536_HighscoresScreen/frame_1/DoAction.as:53,90`,
  `DefineSprite_7556_SaveMessage/frame_1/DoAction.as:3`,
  `DefineSprite_7555_StarcoinMessage/frame_1/DoAction.as:64`), `CopyFile`.
- **`LoadFile()`** (`:79-137`): all mirrors ← SO; live state ← current slot's
  mirrors; if `DoorOpenedArray` is undefined, create 14×`false` (`:117-126`,
  hypothesis: compatibility with saves predating doors; Star/Fludd/StarCoin get no
  such default); `CalculateStars()`, `CalculateStarCoins()`, `CalculateFilesInfo()`;
  `_root.RecordCoin1..11` ← SO (`:130-135`); `flush()`.
  Called on entering the menu (`frame_9/DoAction.as:1`), when a slot is chosen
  (`DefineSprite_9422/frame_1/DoAction.as:64-65`), and by Delete/Copy.
- **`DeleteFile(file)`** (`:138-211`): calls `LoadFile()` first. With `file ==
  undefined` (first run) it resets live `Star`/`FluddArray`/`BowserKey1..3`/
  `DoorOpenedArray`, root mirrors `File{A..D}Star`/`Fludd`, and every SO key of
  every slot to defaults (all four `File{X}DoorOpenedArray` SO keys receive the
  same array object, `:187-190`). With a letter, only that slot's SO keys are reset
  (`:194-206`). Then `_root.m.Message("File X was Succesfully Deleted.")`,
  `LoadFile()` (this is where the reset is flushed), `CalculateFilesInfo()`.
  `_root.File` is not changed. Called by the delete animation
  (`DefineSprite_9404/frame_34/DoAction.as:1`).
- **`DeleteHighScores()`** (`:212-237`): SO and root `RecordCoin1..11 = 0`.
- **`SaveHighScores()`** (`:238-247`): SO `RecordCoin1..11` ← root values (no flush).
- **`CopyFile(file1, file2)`** (`:248-257`): `File=file2; LoadFile(); File=file1;
  SaveFile()` — i.e. copies slot *file2* into slot *file1*; green message
  "File file1 is now a duplicate of File file2."; `LoadFile()` again (current slot
  is now file1).
- **`CalculateStars()`** (`:288-304`) / **`CalculateStarCoins()`** (`:305-321`):
  count `true` entries from index 1 until the first `undefined` into
  `_root.TotalStars` / `_root.TotalStarCoins`; `CheatAllShines==true` forces 64.
- **`CalculateFilesInfo()`** (`:322-371`): per slot `_root.File{X}TotalStars` and
  `_root.File{X}TotalStarCoins` from the root mirrors; `_root.MaxStarCoins` = max
  star coins over slots (read by the Extras LD button, `DefineSprite_9479/frame_1/DoAction.as:6`,
  where the lock is disabled by `&& false`).

### 4.5 Slot statistics used by the menu
`File{X}TotalStars` gates Copy ("Can't Copy an Empty File!",
`DefineSprite_9427/frame_1/DoAction.as:64-75`), Delete ("Can't Delete an Empty
File", `DefineSprite_9430/frame_1/DoAction.as:63-74`), copy target must be empty
(`DefineSprite_9415/frame_1/DoAction.as:87-97`), and the empty-slot overlay
(`DefineSprite_9404/frame_1/DoAction.as:1-4`).

### 4.6 Boot-time initialisation (`:258-287`)
```
savedfiles = getLocal("SuperMarioSunshine128SavedFile")
if (data.FileExists == undefined && data.FileExists !== true)   // == "undefined"
    DeleteFile(); DeleteHighScores();
else
    File{A..D}Star, File{A..D}BowserKey{1..3} <- deep copies of SO   (Fludd/StarCoin/Doors not copied)
    if (data.RecordCoin1 == undefined) DeleteHighScores();
LoadLDCourse(0)      // not yet defined -> no-op
```
On a first run `DeleteFile()` → `LoadFile()` calls `CalculateStars`,
`CalculateStarCoins`, `CalculateFilesInfo` before their definitions (`:288-371`),
and `_root.m` does not exist yet, so those calls and the "deleted" message are
no-ops. `FileExists` is not set by `DeleteFile`, so the first-run reset repeats on
every boot until something calls `SaveFile()`. Full state is (re)built by
`LoadFile()` on frame 9.

## 5. Level-designer save (`SuperMario63LDSavedFile`)

Keys `level{n}{Tiles,GridX,GridY,Items,BG,Music,Name}`, n = 1..3 (21 keys), mirrored
on `_root.level{n}*`. Live editor vars: `TileArray`, `GridXSize`, `GridYSize`,
`LDItemArray`, `LDCourseBG`, `LDMusic`, `LDCourseName` (`:375-381`).
- `SaveLDCourse(num)` (`:372-394`): live → `_root.level{num}*`, then all three
  slots' root mirrors → SO. No flush.
- `LoadLDCourse(num)` (`:395-439`): SO → root mirrors for n=1..3. If `num≠0`, slot
  → live vars and `_root.EraseLevel()` if `TileArray` undefined or `GridXSize`
  non-numeric (`:410-422`). If `num==0`, empty/invalid slots get display defaults
  `Name="Untitled n"`, `GridX=0`, `GridY=0`, `BG=1` (`:426-437`).
- Callers: LD save window `DefineSprite_8971/frame_5/DoAction.as:4,14-15`,
  `DefineSprite_8971/frame_8/DoAction.as:4`, `frame_5/DoAction.as:1141`.

## 6. Global `_root` variables initialised in scope

| Name | Initial value | Where | Meaning |
|---|---|---|---|
| `percentloaded`, `percenttext` | 0..100 each frame | `frame_1/DoAction.as:88-92` | load percentage (`percenttext` unused) |
| `block1`,`block2`,`block3` | false | `frame_1/DoAction.as:83-85` | preloader ? blocks hit |
| `block3count` | 0 | `:86` | extra hits on block 3 (max 10) |
| `TotalCoins` | 0 | `:87` | preloader coin counter; the same name is later the in-level coin total used for `RecordCoin` (`DefineSprite_7536_HighscoresScreen/frame_1/DoAction.as:54`) |
| `newMenu`, `showItem` | ContextMenu, true | `:72-74` | context menu (`showItem` unused) |
| `deepObjectCopy` | function | `frame_1/DoAction_2.as:1` | clone helper |
| `File` | "A" | `frame_2/DoAction.as:1` | current save slot letter |
| `savedfiles`, `LDsavedfiles` | SharedObject | `:258`, `:374` | SO handles |
| `Star`, `FluddArray`, `StarCoin`, `BowserKey1..3`, `DoorOpenedArray` | from slot / defaults | `:110-126`, `:143-190` | live progress |
| `File{X}Star/Fludd/StarCoin/BowserKey{1..3}/DoorOpenedArray` | from SO | `:101-107`, `:266-281` | slot mirrors |
| `File{X}TotalStars`, `File{X}TotalStarCoins`, `MaxStarCoins` | computed | `:322-371` | menu statistics |
| `TotalStars`, `TotalStarCoins` | computed | `:288-321` | totals for current slot |
| `RecordCoin1..11` | from SO / 0 | `:130-135`, `:212-237` | coin high scores |
| `level{1..3}{Tiles,GridX,GridY,Items,BG,Music,Name}` | from LD SO | `:395-439` | LD slot mirrors |
| `StarNameArray`, `StarDescArray` | 65 strings each | `:440-571` | star names/descriptions, index 0 = "No Star Selected" / castle grounds |
| `coindata<level>` (≈100 keys incl. `coindataLevelDesigner[-n..n]`) | `[""]` | `:574-683` | per-area collected-coin lists (reset) |
| `hpcoincount`,`coincount`,`Coins`,`RedCoins`,`SilverStars`,`PowerTimer` | 0 | `:685-694` | level counters |
| `Invincible`,`Metal`,`Invisible`,`WingCap`,`SaveFluddH/R/T` | false | `:690-697` | power-ups / temporary nozzles |
| `CharHP`, `WaterHP` | 8 | `:698-699`, `frame_16/DoAction.as:2-3` | health / water |
| `Fluddpow` | "" | `:707` (RestartFludd), `frame_11/DoAction.as:25` | current nozzle |
| `CharLives` | 4 | `frame_7/DoAction.as:6` | lives |
| `PauseGame`, `playpause` | false | `frame_7/DoAction.as:8-9` | pause flags |
| `CurrentPlayer` | "Mario" | `frame_9/DoAction.as:2`; Luigi/Mario buttons `DefineButton2_9435`, `9436` | character |
| `WiiMode` | true/false | `DefineButton2_9340`, `9341` | Wii-pointer input mode for `_root.Key*` |
| `PlayingLevelDesigner` | false | `frame_10/DoAction.as:1` | LD play flag |
| `CheatCastleRestore` | true if 0 stars else false | `frame_10/DoAction.as:7,12` | read by castle clips (e.g. `DefineSprite_833/frame_1/DoAction.as:10`) |
| `CharXscale` | -100 | `frame_10/DoAction.as:23` | Mario faces left at castle spawn |
| `Selected`,`StartCourse`,`Starnum`,`Starnamenum` | 1/false/… | `frame_11/DoAction.as:26-38,153` | course-select state |
| `sta`,`coi`,`starcount`,`starname`,`stardescription` | computed | `frame_11/DoAction.as:2-24` | bound to text fields 9625-9636 / 9653-9664 |
| `FluddH`,`FluddR`,`FluddT` | true (every frame) | `frame_11/DoAction.as:130-132` | (purpose unknown) |
| `kingBombdefeated`; `kingBoodefeated`,`lvl4GreenSwitch`,`lvl4YellowSwitch`,`lvl4BooMessage`,`lvl4keyA`,`lvl4keyB`; `L5VolErupt`,`L5VolStar` | false | `frame_11/DoAction.as:40-57` | per-course event flags reset on entry (courses 1, 4, 5) |
| `M2-1WaterLevel` | -200 | `frame_12/DoAction.as:139-142` | Wet-Dry World water reset |
| `LDMenuFrame` | "nosong"→1 / 1 / 2 | `DefineSprite_9479/frame_1/DoAction.as:39`, `frame_15/DoAction.as:2-5` | LD menu sub-page |
| `SongIntro`,`SongRepeat` | FileSelectSong-Intro/-Repeat | `frame_15/DoAction.as:8-9` | music resumed by `PlayMusicAndIntro` |
| `AutoQuality`,`MuteBGMusic`,`BGquality`,`_quality` | toggled | §3, `DefineSprite_794`, `798`, `809`, `808`, `9516` | options |
| `CheatCastleUnlock`,`CheatStarToggle` | toggled | `DefineSprite_9532`, `9535` | cheat menu |
| `nullCam` | true each frame | `frame_16/DoAction.as:7` | GameOver camera |
| `coursescale` | 100 | `frame_17/DoAction.as:3` | attract-loop zoom |

## 7. Preloader (sprite 2111, instance `preloader`) and site check

Children: `mario` (2093, d2), `block1..3` (2102, d9/12/15), Skip button (2107, d19),
text field 2095 bound to `_root.TotalCoins`.

- **Coin spawner** (`DefineSprite_2111/frame_1/DoAction.as:4-19`): every ≥2 frames,
  while `percent < _root.percentloaded` and `percent < 87`, `percent++` and attach
  `PreloaderCoin` (sprite 24) at (500,210). At most 87 coins spawn.
- **PreloaderCoin** (`DefineSprite_24_PreloaderCoin/frame_1/DoAction.as:2-15`): moves
  −3 px/frame, wraps at −20→500; when within 5 px of `mario` (x<450, Mario not in
  frames 23–25) → `_root.TotalCoins++`, plays out and removes itself (frame 8).
- **Mario** (clip actions in `DefineSprite_2111/frame_1/PlaceObject2_2093_2/`): walks +4 px/frame
  wrapping 500→−50; jumps into block1 at x 80–100 when `TotalCoins≥25`, block2 at
  205–225 when ≥50, block3 at 330–350 when ≥75; once ≥90 he steers to x=350, goes
  to label "end", and re-hits block3 while `percentloaded − TotalCoins ≥ 0` and
  `block3count < 10` (`DefineSprite_2111/frame_1/PlaceObject2_2093_2/CLIPACTIONRECORD onClipEvent(enterFrame).as:1-46`).
  Sprite 2093 itself loops its walk (frame 17 → 1) and jump (frame 31 → 1) cycles
  (`DefineSprite_2093/frame_17/DoAction.as:1`, `DefineSprite_2093/frame_31/DoAction.as:1`).
- **Blocks** (2102): frame 10 `_root.TotalCoins += 1` (`DefineSprite_2102/frame_10/DoAction.as:1`);
  frame 15 goes to "end" (used-block) when `block` is true (`DefineSprite_2102/frame_15/DoAction.as:1-8`);
  `block` set from `_root.block1`, `block2`, `block3count>=10` by the placement
  handlers.
- **Completion**: when `percentloaded ≥ 100 && TotalCoins ≥ 100`, the spawner stops
  and the sprite `play()`s to frame 49 → `_root.play()`. Derived: 87 coins + 3 block
  hits + 10 extra block-3 hits = 100, i.e. the coin game is tuned so the counter
  reaches exactly 100.
- **Skip** (sprite 2107, `DefineSprite_2107/frame_1/DoAction.as:1-40`): invisible
  until `percentloaded≥100`, then alpha 25 / 100 on hover; click → `_parent.Skip()`
  which, if loaded, nulls the spawner and calls `_root.play()` directly.
  (Sprite 9750 reuses the same pattern elsewhere, `DefineSprite_9750/frame_1/DoAction.as:21-32`.)

**Site check (sprite 2126)** (`DefineSprite_2126/frame_1/DoAction.as:1-18`): splits
`_root._url` on "."; if any component (lower-cased) equals `"ungrounded"` →
`passed = "Newgrounds.com Version."`; if `_url.charAt(8)` is `"c"` (e.g. the drive
letter in `file:///C:/…`) → `"Running off of computer. Originally obtained from
Newgrounds.com"`; default `"Originally obtained from Newgrounds.com"`. The result
is only displayed (edit-text 2125 bound to `passed`) and traced. **There is no
site lock**: nothing else reads `passed` or `_url`, and no branch stops the game.

**NG ad holder (sprite 2124)** (`DefineSprite_2124/frame_1/DoAction.as:1-32`):
`startAd(url)` whitelists ad hosts (70.87.128.99, ads.shizmoo.com,
www.cpmstar.com, server.cpmstar.com) and loads the ad redirect XML into `ng_ad`;
triggered by `NewgroundsAPI.getAdURL()`/`onAdsApproved`, which are unavailable
(§2, frame 1 item 8).

## 8. Menu screens

### 8.1 Title (frame 7, sprite 9339 `Title`, 2387 frames)
`frame_7/DoAction.as:1-9`: `stop()`, clears power-ups, `CharLives=4`,
`bgsong.stop()`, unpause. 9339 frame 2 starts `TitleScreenTheme` at volume 100
(ignores `MuteBGMusic`) and keeps the clip in sync with the song: target frame =
`position/duration × 1106`, advancing with `nextFrame()` (`DefineSprite_9339/frame_2/DoAction.as:1-36`).
Labels: 82 "repeat", 584 "hazy", 844 "many cool zoom throughs", 1105 "back to title
just listen to the music now", 1174 "spinning" (`data/frame_labels.csv`). At frames
341/584/844/884/915/944/973/1002/1022 it swaps in background fly-throughs via
`_root.StartCreditsCourse(<level>)` ("1-1","3-1","M1-1","9-05","9-04","5-1","6-6",
"5-5","BC-2") and `swapDepths(_root.getNextHighestDepth())`; 1036/1174 call
`RemoveCreditsCourse()`. Frames 1105 and 2387 loop to "repeat" and restart the theme
at 2.58 s (`DefineSprite_9339/frame_1105/DoAction.as`, `DefineSprite_9339/frame_2387/DoAction.as`). Sprite 9309 is
the camera that writes `_root.CreditsCourseX/Y/ScaleX/ScaleY/Rot`
(`DefineSprite_9309/frame_1/DoAction.as:1-43`).
Start: sprite 9298 (placed at 9339 frame 65) pulses; clicking it attaches
`TitleScreenTransition` (`DefineSprite_9298/frame_1/DoAction.as:47-54`), whose
frame 20 does `_root.gotoAndStop("File Select")`
(`DefineSprite_2162_TitleScreenTransition/frame_20/DoAction.as:1`).

### 8.2 File Select (frame 8)
`frame_8/DoAction.as:1-15`: `stop()`, start `FileSelectSong-Intro` then loop
`-Repeat` 999× (no `MuteBGMusic` check), `nextFrame()`, `RemoveCreditsCourse()`,
`Title.removeMovieClip()` (needed because 9339 moved itself to a dynamic depth).
Buttons 9340/9341 on this frame set `WiiMode` true/false and `nextFrame()`, but the
frame script already advanced, so this prompt is effectively bypassed (hypothesis:
vestigial Wii-remote option; `WiiMode` stays at its frame-3 default `false`).

### 8.3 Main menu (frame 9, sprite 9536, renamed `m`)
`frame_9/DoAction.as:1-2`: `LoadFile()`, `CurrentPlayer="Mario"`. 9536 labels:
1 Start, 2 Story, 3 Extras, 4 Options, 5 Credits, 6 Refresh, 8 Cheat.
`m` API (`DefineSprite_9536/frame_1/DoAction.as`):
- `TransitionF(f)` (`:2-24`): "Delete" → attach `MenuRedTrans`; "Play" → attach
  `MenuBlackTrans` (fade, `StopBGsong()`, `_root.nextFrame()` → frame 10,
  `DefineSprite_2153_MenuBlackTrans/frame_1/DoAction.as:4-14`); otherwise attach
  `MenuTransition` that scrolls up and calls `GSF()` → `gotoAndStop(f)`,
  `clicked=false` (`DefineSprite_2133_MenuTransition/frame_1/DoAction.as:6-18`).
- `SpecialDeleteFile(file)` (`:25-29`): starts slot `file`'s `em` delete animation.
- `Message(text, color, important)` (`:30-46`): attaches `MenuMessage`; non-important
  (`important===false`) messages are capped at 3 on screen. Bug: default
  `color = red` uses an undefined identifier; `MenuMessage` falls back to "red"
  anyway (`DefineSprite_2157_MenuMessage/frame_1/DoAction.as:1-4`).

Start page: buttons 9377 → "Story", 9380 → "Options", 9383 → "Extras"
(`DefineSprite_9377/frame_1/DoAction.as:57` etc.); 9384 is a key listener — typing
`cheat` → `TransitionF("Cheat")` (`DefineSprite_9384/frame_1/DoAction.as:1-31`).
9374 + 9350/9351/9372 are a scrolling background with random non-repeating frames
(`DefineSprite_9374/frame_1/DoAction.as:4-23`).

Story page (file select): `filem` (9434) holds four slot clips 9415 with
`file="A".."D"`, `frame=1..4` (`DefineSprite_9434/frame_1/PlaceObject2_9415_*`).
Clicking a slot sets `filem.HL=file`; 9434 then plays its 23-frame open animation
and hides `bach` (the back button 9418, which calls `TransitionF("Start")`). In
the opened view (9434 frame ≥20/22):
- 9422 **Play**: `_root.File=HL; LoadFile(); TransitionF("Play")` (`DefineSprite_9422/frame_1/DoAction.as:55-69`).
- 9427 **Copy**: requires `File{HL}TotalStars>0`, sets `Mode="copying"`; then clicking
  an empty other slot attaches `MenuGreenTrans{file1:target,file2:HL}` which runs
  `gotoAndStop("Refresh")`, `CopyFile(file1,file2)`, `gotoAndStop("Story")`
  (`DefineSprite_9415/frame_1/DoAction.as:85-97`, `DefineSprite_2154_MenuGreenTrans/frame_1/DoAction.as:10-12`).
- 9430 **Delete**: requires non-empty slot; `Mode="deleting"`, `TransitionF("Delete")`
  → `MenuRedTrans` confirmation "Are you sure you want to Delete File X?"; Yes →
  `SpecialDeleteFile` → slot overlay `em` (9404) animates, frame 34 calls
  `_root.DeleteFile(file)`; No → back to Story (`DefineSprite_2152_MenuRedTrans/frame_1/DoAction.as:19-60`,
  `DefineSprite_9404/frame_34/DoAction.as:1-4`).
- 9433 **Back**: `HL=undefined` (closes the slot view).
- Buttons 9435/9436 select Luigi/Mario.
The "Refresh" frame is used as a jump target so that returning to "Story"
re-creates the slot clips (hypothesis).

Extras page: 9470 jukebox — 27 songs with intro/repeat linkage names, display name
and credit (`DefineSprite_9470/frame_1/DoAction.as:1-104`); play (9459) →
`_root.StartNewMusicAndIntroNoVar(intro,repeat)`, stop (9463) → `StopBGsong()`,
arrows 9469 change `Songnum` within 1..26 (song 27 "Credits" is unreachable via the
arrows, `DefineSprite_9469/frame_1/DoAction.as:33`). 9479 → Level Designer menu:
`LDMenuFrame="nosong"; _root.gotoAndStop("LDMenu")` (lock on `MaxStarCoins<5` is
disabled by `&& false`, `DefineSprite_9479/frame_1/DoAction.as:6,39-40`). 9482 →
`TransitionF("Credits")`. 9487 is decorative.

Options page: 794 Auto-quality On/Off (writes `_root.AutoQuality` every frame),
798 Music mute (On → `MuteBGMusic=true`, `StopBGsong()`; Off → `PlayMusicAndIntro()`),
809/808 background quality LOW/MEDIUM/HIGH (`_root.BGquality`; default "MEDIUM" if
undefined, `DefineSprite_808/frame_1/DoAction.as:51-54`), 9517 sub-panel: 9497
"Quality" opens a chooser where 9516 previews `_root._quality=qual` on hover and
commits on click (`DefineSprite_9516/frame_1/DoAction.as:1-27`). 787/791 are the
shared OFF/ON sub-buttons.

Cheat page: 9532 toggles `_root.CheatCastleUnlock` (castle doors/nozzles unlocked,
e.g. `DefineSprite_2344_RocketNozzleBox/frame_1/DoAction.as:1`), 9535 toggles
`_root.CheatStarToggle` (enables click-to-toggle of `Star[n]`/`StarCoin[n]` icons in
sprites 711/760, `DefineSprite_711/frame_1/DoAction.as:13-19`). `CheatAllShines`
(read in `CalculateStars`) has no setter in this scope.

### 8.4 Game start (frame 10)
`frame_10/DoAction.as:1-30`: `PlayingLevelDesigner=false`, `bgsong.stop()`,
`gotoAndStop("Courseframe")`. If `TotalStars==0` → `CurrentPlayer="Mario"`,
`CheatCastleRestore=true`, `gotoAndStop("Intro")`. Else `CheatCastleRestore=false`
and: if `Star[41]==false && BowserKey1==true` → `StartChar("8-E3-1",0,0,0,0,100,
CurrentPlayer,"","StarIn",true)`; otherwise `CharXscale=-100`,
`StartChar("Castle",-1100,100,-1100,100,100,…,"StarIn")`; then
`onEnterFrame = CharCode`.

### 8.5 CourseSelect (frame 11) and MiniCourseSelect (frame 12)
Entered via `_root.gotoCourseSelect(L)` (L=1..7) / `gotoMiniCourseSelect(N)`
(N=1..3, sets `Playinglevel=N+8`) (`frame_3/DoAction_3.as:551-578`), which also play
"Star Swish".
Common logic (`frame_11/DoAction.as`, `frame_12/DoAction.as`; base index
B=(L−1)×5 or N×3+51, star count S=5 or 3):
- `Restartcoins()`; `coi = RecordCoin[L]` / `RecordCoin[N+8]`; `sta` = collected
  star coins of the course (6 or 3); `starcount` counts `Star[B+0..B+S]` — note the
  loop starts at i=0, so it also counts the previous course's last star (off-by-one,
  `frame_11/DoAction.as:16-24`); 9546 shows frame `starcount+1`.
- `Selected` = first uncollected star (clamped to S).
- A star s is selectable if s==1 or `Star[B+s]` or `Star[B+s−1]` (next unlocked
  star). Arrow keys (37/39, 15-frame repeat lock) move between selectable stars when
  `starcount≥1`; hovering a selectable star clip (9548/9645) selects it and writes
  `_root.starname`/`stardescription` from `StarNameArray[B+s]`.
- Confirm: click, Space (32), `KeyZ()` or `KeyX()` on the selected star →
  `Starnum=s`, `StartCourse=true` (`DefineSprite_9548/frame_1/DoAction.as:33-43`).
  The frame script then plays "Mario-LetsGo"/"Luigi - Okey", attaches "Whiteout",
  waits 33 frames, sets `Starnamenum=B+Starnum`, `Restartcoins()` and calls
  `_root.StartNewCourse(L+"-1"` or `"M"+N+"-1", false, "Fromwhite")`. Sprite 9624
  plays the Mario/Luigi run-in animation when `StartCourse` becomes true.
- Course-specific resets on entry: L=1 `kingBombdefeated`; L=4 Big Boo/switch/key
  flags; L=5 volcano flags (`frame_11/DoAction.as:40-57`); N=2 sets
  `M2-1WaterLevel=-200` before starting (`frame_12/DoAction.as:139-142`).
- Clip 864 on both frames: `onClipEvent(mouseDown)` hit → `Fluddpow=""`.

### 8.6 LDMenu (frame 15, sprite 9749)
`frame_15/DoAction.as:1-24`: `stop()`; if `LDMenuFrame=="nosong"` (came from Extras,
file-select music already playing) set it to 1, else restart the file-select song
(respecting `MuteBGMusic`) and set `SongIntro/SongRepeat`. 9749 (labels 1 view,
2 Lev, 4 Sha) jumps to `_root.LDMenuFrame` on first run and provides `N(fr)`:
"LD" → `EraseLevel(); CreateLevelDesigner()` (→ root "LevelDesigner"), "Lev" →
page 2, "TS" → `_root.gotoAndStop("Title")`, "Sha" → page 4
(`DefineSprite_9749/frame_1/DoAction.as:1-48`). Pages 2–3 (level list
`LDResults`, `PlayLevelFromCode`, `LoadCourseFromCode(_root.LoadedCode)`) belong to
the level-designer subsystem and are only identified here. Returns to LDMenu come
from LD code (`DefineSprite_8971/frame_11/DoAction.as:28`, `DefineSprite_8970/frame_1/DoAction.as:18`).

### 8.7 GameOver (frame 16) and frame 17
Frame 16: `stop()`, `CharHP=WaterHP=8`, `StartChar("GameOver",0,0,0,0,100,…,"StarIn")`,
`onEnterFrame` sets `nullCam=true` and runs `CharCode()` (`frame_16/DoAction.as:1-9`).
No `_root.gotoAndStop("GameOver")` exists; the engine's game-over path instead sets
`LastItemGot="GameOver"` and `ReturnToCastle()` (`frame_3/DoAction_3.as:1313-1319`),
and the `gotoAndStop("GameOver")` calls in sprites 1707/2072 target their own
timelines. Frame 17 calls `StartCourseNochar(...)`/`CourseCodeNoChar()`, which are
defined nowhere in the SWF, zooms out and returns to "Title" when `speedX < -72`
(`frame_17/DoAction.as:1-22`); no navigation to frame 17 was found. Both frames are
unreachable (confirmed from code; see `input-flow-audio.md` §8 Q1 for the full
list of root gotos and `nextFrame()` callers). Even if frame 17 were reached, its
two calls would do nothing, because neither function exists.

## 9. Open questions

1. *(Resolved: dead)* Nothing reaches root frame 16 "GameOver". No root goto names
   it or frame 16, and no `nextFrame()` caller can run while the root is on frame 15
   (details in `input-flow-audio.md` §8 Q1).
2. *(Resolved: dead)* Frame 17 is unreachable for the same reason. The strings
   `"StartCourseNochar"` and `"CourseCodeNoChar"` occur only in its own P-code
   (`src/asm/frame_17/DoAction.asm`), so no definition or built-up name exists. Whether
   it was an attract mode in an older build can't be told from this SWF.
3. Is the NewgroundsAPI class really absent (no DoInitAction), or loaded at runtime
   from elsewhere? If absent, NG ads/medals never worked in this build.
4. Why is `RecordCoin8` allocated but never shown (`DefineSprite_762` skips it)?
   Which `lastPlayinglevel` values map to 8?
5. What do the root mirror arrays `File{X}Fludd`, `File{X}StarCoin`,
   `File{X}DoorOpenedArray` miss at boot (only Star/BowserKey are preloaded in the
   else-branch at `frame_2/DoAction.as:266-281`)? Harmless because frame 9 calls
   `LoadFile()`, but confirm nothing reads them before that.
6. Meaning of `_root.FluddH/R/T = true` set every frame on the course-select screens.
7. Who sets `CheatAllShines` (out-of-scope frames only initialise it to false)?
8. Exact content of the frame-8 Wii prompt (DefineText 9343/9344/9347/9348) and
   whether any path lets the player see it.
9. Purpose of shape 2127 placed at high depths on frame 1, frame 6 and inside 9339
   (overlay/mask?).
