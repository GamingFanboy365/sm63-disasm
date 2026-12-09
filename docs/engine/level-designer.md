# Level Designer and level-code format

Scope: the in-game Level Designer (LD). That covers the editor, the text "level code", the local save slots,
the online level browser, and how an LD level is built when it is played. Unless stated otherwise,
line citations point into `src/as/frame_5/DoAction.as` (written below as `f5:<line>`). The window sprite
`DefineSprite_8971` is written `W/frame_N`.

## 1. Overview

* **Entry points.** The title-screen LD button (`DefineSprite_9479/frame_1/DoAction.as:179-185`) sets
  `_root.LDMenuFrame = "nosong"` and goes to root label `LDMenu` (frame 15). From a castle object,
  `_root.StartLevelDesigner` (`frame_3/DoAction_3.as:1354-1358`, called from `DefineSprite_2890/frame_100`)
  also goes to `LDMenu`. Root frame 15 (`frame_15/DoAction.as:1-24`) starts the FileSelect song unless
  `LDMenuFrame=="nosong"`.
* **LD main menu** is sprite 9749 (labels `1:view 2:Lev 4:Sha`). Its navigation function `N(fr)` is at
  `DefineSprite_9749/frame_1/DoAction.as:1-34`:
  * `"LD"`: `LDMenuFrame=1; EraseLevel(); CreateLevelDesigner()` (new level).
  * `"Lev"`: go to the online level page.
  * `"TS"`: back to the title.
  * `"Sha"`: share page (no script).
* **Editor state** (all `_root`):
  * `TileArray[x][y]`: tile ids, column-major.
  * `GridXSize`, `GridYSize`.
  * `LDItemArray[i]`: array of fields; `LDItemNum` is its length.
  * `LDMusic` (1..18), `LDCourseBG` (1..15), `LDCourseName`.
  * Editor-only: `PlaceMode`, `PlacingTile`, `PlacingItem`, `BlankTile="100"`, `Zoom`, `ScrollSpeed`.
* **Editor runtime.** `CreateLevelDesigner` (f5:120-873) goes to root label `LevelDesigner` (frame 14). It
  creates `_root.Scene2` (items) and `_root.Scene` (tile viewport made of `LDTile` clips), then attaches
  the `LDMenu` UI as `_root.M`. A root `onEnterFrame` (f5:199-860) does scrolling, zoom, painting, item
  placement, selection and dragging.
* **Play-test.** `TestLevel` (f5:1179-1209) calls `PlayLevelDesignerLevel` (f5:1210-1568). That function
  copies the editor arrays into `LevelTiles`/`LevelItems`, starts course `"LevelDesigner"` through
  `StartChar`, and builds the level with `LDAttachTile` (f5:2102-2410) and `LDAttachItems` (f5:1569-2101).
  * Backspace returns to the editor (f5:1517-1523).
  * Death also returns to the editor (`frame_3/DoAction_3.as:1298-1337`), and so does any "return to
    castle" (`frame_3/DoAction_3.as:443-491`).

## 2. Level code string (complete format)

The level code is produced by `GetCode` (f5:1090-1111) and parsed by `LoadCourseFromCode` (f5:1112-1138).
`PlayLevelFromCode` (`DefineSprite_9749/frame_3/DoAction.as:1-25`) parses it the same way.

```
<W>x<H> ~ <tiles> ~ <items> ~ <music> ~ <bg> ~ <escaped name>
```

The code has six fields separated by `~`. There are no spaces in a real code; they are added above for
readability.

| # | Field | Writer (f5) | Reader (f5) | Notes |
|---|---|---|---|---|
| 0 | `W x H` | `String(GridXSize)+"x"+String(GridYSize)` :1093 | `Number(split("x")[0/1])` :1122-1123 | grid size in tiles |
| 1 | tiles | `CompactNumbers(TileArray)` :1094 | `ExpandNumbers(code[1])` :1127 | see 2.1 |
| 2 | items | items joined by `|`; each item uses `Array.toString` (comma-joined) :1096-1105 | `split("|")`, then each `split(",")` :1128-1134 | see 2.2 |
| 3 | music | `_root.LDMusic` :1106 | `Number(code[3])` :1124 | index into the song tables (section 5) |
| 4 | background | `_root.LDCourseBG` :1107 | `Number(code[4])` :1125 | 1..15 (section 5) |
| 5 | name | `escape(LDCourseName)` :1108 | `unescape(String(code[5]))` :1126 | URL-escaped |

* **Reader order matters.** The reader sets `GridXSize`/`GridYSize` before calling `ExpandNumbers`,
  because the tile decoder splits columns using `_root.GridYSize`.
* **Load sequence.** `LoadCourseFromCode` first calls `RemoveLevelDesigner` and ends by calling
  `CreateLevelDesigner` (f5:1115, 1137).
* **Cleanup when typing or pasting a code.** In the Load→Text window, `LoadCourse("code")` deletes every
  space and every CR (charCode 13) from the typed or pasted text first (`W/frame_8:14-36`, button
  `DefineSprite_8663`).
* **Number formatting.** Item fields that are numbers are formatted with AS2 `Number→String`: for example
  `0.5`, `0.1`, `-70`.
* **Booleans** are stored as `Number(bool)`, so as 0 or 1 (for example f5:529, f5:556, `W/frame_23:45`).

### 2.1 Tile grid encoding (`CompactNumbers` / `ExpandNumbers`)

**Flattening.** `TileArray` is flattened column by column: x is the outer loop and y the inner loop, top
to bottom (f5:951-963). So the stream is `T[0][0], T[0][1], …, T[0][H-1], T[1][0], …`.

**Token alphabet.**

* **Empty tile.** The string `"100"` is written as the single character `0` (f5:988-990).
* **Any other tile value v.** It is written as two characters (f5:972-976):
  * `c1 = chr(floor(v/75) + 49)`
  * `c2 = chr(v mod 75 + 49)`
  * So the alphabet is chars 49..123 (`1`..`{`), and the value is `v = (ord(c1)-49)*75 + (ord(c2)-49)`
    (f5:1057).
  * Every real tile id (101..758) gives a `c1` in `2`..`;`.
  * The alphabet never contains `0`, `*`, `,`, `|` or `~`, so tokens cannot collide with the separators.
* **Run length.** When a value repeats, only one token is emitted, followed by `*N*`. N is the total run
  length in decimal and is at least 2 (f5:974-985, 988-999). A run is cut when
  `String(a[i]) !== String(a[i+1])`, so the numeric value 101 and the string "101" count as equal.
* **Runs cross columns.** Runs ignore column boundaries; the whole flattened stream is one sequence.
* **Dead code.** The block after the loop (f5:1004-1016) never runs. The last element is always flushed
  inside the loop, because `String(undefined)` differs from every value, so the counter is 0 when the loop
  ends.
* **Quirk with a numeric 100.** The empty test is `array[i] !== "100"` (f5:970). A *numeric* 100 would
  therefore be encoded as `2J`, not as `0`. The editor always uses the string `"100"` for empty cells:
  * `BlankTile` (f5:139)
  * `EraseLevel` (f5:16)
  * `ExpandNumbers` (f5:1031)
  * grid resizing (`DefineSprite_8596`)

**Decoder (`ExpandNumbers`, f5:1019-1089).** It scans left to right:

* **`0` token.** Push `"100"`. If the next char is `*`, read the digits up to the closing `*` and push
  N-1 more `"100"`. The token is 1 char, or 3+len(N) chars with a run.
* **Any other token.** Push the numeric value of 2 chars. If the next char is `*`, read N and push N-1
  more copies.
* **Column split.** Before every extra run element and after every token, if the current column has
  reached `GridYSize`, a new column starts (f5:1044-1048, 1070-1074, 1081-1085).
* **Element types.** Decoded non-empty tiles are **Numbers**; empty tiles are the **String** `"100"`.
* **Trailing empty column.** The decoder always leaves one trailing empty column `[]`, because the split
  check runs after the last push. So `TileArray.length == GridXSize+1` after a load. The extra column
  encodes to nothing in `CompactNumbers`. (Hypothesis) After a grid-size "add row" it gains a stray cell,
  because `DefineSprite_8596/frame_1/DoAction.as:72-76` unshifts into every column.
* **No validation.** The decoder does not check that the tile count equals W*H.

**Coordinate convention.** Tile (x,y) covers the world rectangle `[32x-32, 32x] × [32y-32, 32y]` and its
graphic is centred at `(32x-16, 32y-16)`. Evidence: `LDAttachTile` fill rectangles (for example
f5:2116-2120) and the attach positions (f5:2402). Items use the same world coordinates (f5:1155-1156,
2058-2059).

### 2.2 Item list encoding

Field 2 is `item0|item1|…`. Each item is `id,x,y[,extra…]`. After parsing, every field is a String.

* `id` is the item id from section 3, stored as a string (f5:449, 479, 487).
* `x` and `y` are integer world coordinates, `Math.round(mouse*Zoom - view)` (f5:487). With Ctrl held,
  they snap to multiples of 8 (f5:494-498).
* Free text (sign text, course name) is `escape()`d, so it cannot contain `,` `|` `~`:
  * Sign text: `W/frame_22:5,8`.
  * The *initial* sign default `"This is a sign..."` is stored unescaped (f5:625). It contains no
    separators.
* There is always exactly one start item `id 1`:
  * `EraseLevel` creates it (f5:8).
  * Placing another `1` moves the existing one (f5:441-454).
  * Deletion refuses id `"1"` (f5:702, 710, 844).
* Decoders must tolerate trailing fields being absent. A start item that has been re-placed is first
  written with 3 fields and then filled to 6 (f5:449, 511-516).
* Generic per-item fields (f5:502-510):
  * **Rotatable** items get `[3]=1` (scale flag, 1 = normal, 0 = mirrored) and `[4]=0` (rotation in
    degrees).
  * **Flippable** items get `[3]=1` (facing flag).
* Item-specific defaults are set at placement (f5:511-634). They are listed in section 3.2.

### 2.3 Worked example

Constructed code (a 4×3 level):

```
4x3~0*2*2K0*2*2K0322K0*2*2K~1,16,32,0,0,Right|2,80,32|73,112,64,Hi%20there~2~5~Tiny%20Test
```

* `4x3`: `GridXSize=4`, `GridYSize=3`.
* Tiles, tokenised: `0*2*` `2K` | `0*2*` `2K` | `0` `32` `2K` | `0*2*` `2K`.
  * `2K` = (50-49)*75 + (75-49) = **101**, Jungle tile top (solid).
  * `32` = (51-49)*75 + (50-49) = **151**, a breakable block with 0 coins.
  * The resulting columns, after the decoder's split every 3 cells:

    ```
            x=0    x=1    x=2    x=3
    y=0     100    100    100    100
    y=1     100    100    151    100
    y=2     101    101    101    101
    ```

    The decoder then appends one trailing `[]`.
* Items:
  * `["1","16","32","0","0","Right"]`: start position with initial speed 0,0, facing right.
  * `["2","80","32"]`: a yellow coin.
  * `["73","112","64","Hi%20there"]`: a sign that shows "Hi there" (unescaped at f5:1939).
* Music `2` is "Bombomb Battlefield"; background `5` is `3-BG` + `3-farBG`; the name is "Tiny Test".

Default new level, which is exactly what `EraseLevel` (f5:1-38) produces: the tile string is 50 copies
of `0*28*2K2M`. Each column holds 28 empties, then 101, then 103 (`2M`).

```
50x30~0*28*2K2M0*28*2K2M…(50×)…~1,64,832,0,0,Right~1~1~My%20Level
```

The encoder and decoder above were re-implemented and round-trip-tested against these two examples.

## 3. Item IDs

**Palette.** The item palette (`DefineSprite_8429/frame_1/DoAction.as:1-31`) has 3 tabs with
`ItemCountArray=[45,34,45]`. Item id = `slot + 50*tab`, so the valid ids are **1–45, 51–84, 101–145**.
* Clicking a palette entry sets `PlacingItem=String(id)` and `PlaceMode="Item"`
  (`DefineSprite_7662_LDSBItem/frame_1/DoAction.as:26-33`).
* Editor graphics: the item is shown as frame `id` of `LDItem` (sprite 7748, 175 frames; f5:167). The
  palette uses frame `id` of `LDSBItem`.
* Names come from `_root.ItemNameArray[id]` (`DefineSprite_8972_LDMenu/frame_1/DoAction.as:250-264`).
  Indices 46–49, 85–99 and 146–149 are stale or blank entries that the palette never offers.

**Flags.** These are the editor predicates (f5:39-119); the play-time `LDAttachItems` uses them as well.

| Flag | Meaning |
|---|---|
| R | `ItemNumRotatable` (f5:57-65): id ≥ 28 and not in {38, 39, 40, 43, 44, 45, 50–87} |
| F | `ItemNumFlippable` (f5:66-74): {18, 19, 37, 51–70, 72} |
| S | `ItemNumRotScale` (f5:75-83): id 45. `[3]` is rotation, `[4]` is xscale, `[5]` is yscale |
| P | `ItemPlatform` (f5:84-92): {40, 41, 42, 129–137}. Also attaches `LDItemPlatforms` frame `id` as solid ground (f5:2053-2075) |
| B | `ItemBPlatform` (f5:93-101): {10, 28–36, 112, 113, 121, 122, 138, 139}. Also attaches `LDItemBPlatforms` frame `id` to `BPlatforms` (f5:2076-2097). (Hypothesis) Pass-through / one-way platforms |
| FG / FGb | `ItemFrontGFX` 140–143 (front layer, top depth) / `ItemFrontGFXBack` {28–36, 102–105, 108, 110–118, 121, 122, 124, 125, 128–137, 144, 145} (front layer, lowest depths) (f5:102-119, 2002-2030) |

The play-time version `LDItemNumRotatable` (f5:39-47) differs in one place: it does **not** exclude 43.

### 3.1 Table

"Runtime" is what `LDAttachItems` attaches (linkage name, layer, and the parameters passed). "Generic"
means the `LDItem` clip at frame `id`. It goes on FrontGFX if FG/FGb, otherwise on BackGFX
(f5:2002-2052), and gets xscale and rotation from `[3]`/`[4]` when R/F.

| id | Name (ItemNameArray) | Flags | Runtime (f5 line) |
|---|---|---|---|
| 1 | Start Position | – | not attached. Sets Mario's start x, y, xspeed `[3]`, yspeed `[4]` and facing `[5]` (f5:1187-1200; speed applied on frame 6, f5:1497-1501) |
| 2 | Yellow Coin | – | `GoldCoin` BackGFX :1589 |
| 3 | Red Coin | – | `RedCoin` :1593. Counted into `LDRedCoin` (:1224-1227) |
| 4 | Blue Coin | – | `BlueCoin` :1597 |
| 5 | Silver Star | – | `SilverStar` :1601. Counted into `LDSilverStar` (:1228-1231) |
| 6 | Shine Sprite | – | `ShineSpriteClip {LevelDesigner:true}` :1605. Hidden while red coins or silver stars exist, until all of one kind are collected (`DefineSprite_1002_ShineSpriteClip/frame_1:12-19`, `frame_3:8-20`) |
| 7 | Moving Green Platform | – | `MovingGreenPlatform`, or `TouchMovingGreenPlatform` if `[13]` is set :1607-1617 |
| 8 | Circle Platform | – | `[4]`× `GreenCirclePlatform` with angles spaced 360/`[4]` apart :1618-1626 |
| 9 | Rotating Block | – | `RotatingBlockPlat` :1629 |
| 10 | Log | B | generic plus BPlatforms |
| 11 | Falling Log | – | `FallingLog` :1633 |
| 12–15 | Tipping Log Small / Medium / Large / Extra Large | – | `TippingLog` with scale 1/2/3/4 :1635-1650 |
| 16, 17 | Floating Platform, Floating Platform Large | – | `WaterPLclip` FrontGFX (17: `Scale:2`) :1651-1658 |
| 18, 19 | Flipping Platform, Flipping Platform Large | F | `FlippingPL` with speed `[3]`, rotation `[4]` (19: scale 2) :1659-1666 |
| 20, 21 | clock | – | `PendulumCode` (21: angle -70) :1667-1674 |
| 22, 23 | clock | – | `PendulumArrow` (23: speed -0.8) :1675-1682 |
| 24–27 | triangle | – | `RotatingTriangle`. 25: rotdirection Right; 26: rotwait 0; 27: both :1683-1698 |
| 28 | Bone Platform | R B FGb | generic |
| 29, 30 | Metal Platform, Metal Platform Large | R B FGb | generic |
| 31–34 | Cloud Small / Medium / Large / Extra Large | R B FGb | generic |
| 35 | Bridge | R B FGb | generic |
| 36 | Snowy Platform (array text "6 Snowy Platform") | R B FGb | generic |
| 37 | Sling Star | R F | `SlingStarBackGFX`. `xblast=-cos(rot+90°)*[3]`, `yblast=-sin(rot+90°)*[3]-[3]/4`, `_rotation=[4]` :1699-1702 |
| 38 | Water | – | `LDWater` in `Course.Water` at (x, y-16) with `_rotation=[3]`, `WaterLength=[4]`, `WaterDeepness=[5]` :1703-1706 |
| 39 | Door | – | `MainDoorClip {walk:"warppipe", doorplace:"XY", placeX:[3], placeY:[4], doortype:[5]}` at y-16 :1707-1711 |
| 40 | Warp Pipe Top | P | `InvisibleDoor {placeX:[3], placeY:[4]}` plus an `LDItem` graphic on FrontGFX :1712-1720 |
| 41 | Warp Pipe Base | R P | `LDItem` on FrontGFX with flag and rotation :1721-1736 |
| 42 | Warp Pipe Top (no warp) | R P | same as 41 :1737-1752 |
| 43 | Horizontal Level Transition | (R*) | splits the level into segments (section 4.3). A generic graphic is also attached |
| 44 | Thwomp | – | `ThwompClip` FrontGFX. Fields `[3]..[11]` set count, waittime, groundwaittime, fallspeed, fallaccel, riseaccel, risespeed, Xrange, mariowait :1753-1774 |
| 45 | Flame Tower | S | `FlameTowerClip`. On BackGFX with `graphic=true` if `[8]` is set, else on FrontGFX with `graphic=false`. OnWait=`[6]` (-1 means "endless"), OffWait=`[7]`, offstart=`[9]`, startOff=`[10]` :1775-1833 |
| 51 | Goomba | F | `GoombaCode` :1836 |
| 52 | Huge Goomba | F | `GoombaCode scale 2` :1840 |
| 53 | Mini Goomba | F | `GoombaCode scale 0.5` :1844 |
| 54 | Shy-guy | F | `ShyGuyCode` :1848 |
| 55 | Flying Shy-guy | F | `ShyGuyCode State:"Flying"` :1852 |
| 56 | Koopa | F | `KoopaCode underwater:true` :1856 |
| 57 | Flying Koopa | F | `KoopaCode underwater:true, State:"Flying"` :1860 |
| 58 | Koopa Shell | F | `KoopaCode underwater:true, State:"Shell"` :1864 |
| 59 | Bob-omb | F | `BombombCode` :1868 |
| 60 | Bully | F | `BullyCode` :1872 |
| 61 | Big Bully | F | `BigBullyCode restart:true, scale:2` :1876 |
| 62 | Cheep Cheep | F | `CheepCheepCode` :1880 |
| 63 | Mega Cheep Cheep | F | `CheepCheepCode scale 2, chasespeed 0.7, idlespeed 3` :1884 |
| 64 | Boo | F | `GhostCode` FrontGFX :1888 |
| 65 | Big Boo | F | `GhostCode scale 2` FrontGFX :1892 |
| 66 | Penguin | F | `PenguinCode` :1896 |
| 67 | Flying Penguin | F | `PenguinCode State:"Flying", WalkDistance 0, walkspeed 0` :1900 |
| 68 | Goonie | F | `GoonieCode` FrontGFX :1904 |
| 69 | Skelegoon | F | `SkeletonGoonieCode` FrontGFX :1908 |
| 70 | Wingless Skelegoonie | F | `SkeletonGoonieCode frame:"run", runspeed 3` :1912 |
| 71 | Bullet Bill Base | – | `BulletBillLauncher`: side `[3]` ∈ {Left, Right, Both}, `_rotation:[4]`, speed `[5]`, waittime `[6]`, offset `[7]`, frame `[8]`, chase = eat = `[9]` :1914-1932 |
| 72 | Butterfly | F | `ButterflyCode` :1935 |
| 73 | Sign | – | `CodedSign signmessage:unescape([3])` :1939 |
| 74 | Orange Block Switch | – | `SwitchClip`, `Tduration=[3]`. When hit, `OrangeBlockPLCount = 32*Tduration` frames :1941-1961 |
| 75 | Water Bottle | – | `SmallWaterBottle` :1964 |
| 76 | Mega Water Bottle | – | `WaterBottle` :1968 |
| 77 | 1-up Mushroom | – | `1UpCode` :1972 |
| 78 | Wing Cap | – | `CapWingCode Time:[3]` :1976 |
| 79 | Invisibility Cap | – | `CapInvisCode Time:[3]` :1980 |
| 80 | Metal Power-up | – | `CapMetalCode Time:[3]` :1984 |
| 81 | Invincibility Power-up | – | `CapStarmanCode Time:[3]` :1988 |
| 82–84 | Hover / Rocket / Turbo Fludd | – | `HoverFluddBox` / `RocketNozzleBox` / `TurboNozzleBox` :1990-2001. The Rocket and Turbo boxes are enabled when `PlayingLevelDesigner` (`DefineSprite_2344_RocketNozzleBox/frame_1:1`, `DefineSprite_2338_TurboNozzleBox/frame_1:1`) |
| 101 | Tree 64 | R | generic (BackGFX) |
| 102–105 | Mega Tree 64, Cactus Tree, Bushy Tree Tall, Bushy Tree | R FGb | generic |
| 106, 107 | Bushes, Mega Bushes | R | generic |
| 108 | Tree | R FGb | generic |
| 109 | Small Tree | R | generic |
| 110, 111 | Flowery Tree, Tall Leafy Tree | R FGb | generic |
| 112, 113 | Moss Log, Mushroom Top | R B FGb | generic plus BPlatforms |
| 114–118 | Mushroom Body, Mushrooom Curve, Twisted Tree Top / Body / Base | R FGb | generic |
| 119, 120 | Vine End, Vine Body | R | generic |
| 121, 122 | Cave Spore, Cave Spore Mini | R B FGb | generic plus BPlatforms |
| 123 | Cave Plant | R | generic |
| 124, 125 | Tall Cave Tree, Cave Tree | R FGb | generic |
| 126, 127 | Unblossomed Cave Tree, Snowy Tree | R | generic |
| 128 | Large Snowy Tree | R FGb | generic |
| 129–137 | Large Grey Rock, Grey Rock, Flat Grey Rock, Square Grey Rock, Small Square Rock, Flat Brown Rock, Brown Rock, Large Brown Rock, Mossy Rock | R P FGb | generic plus solid `LDItemPlatforms` |
| 138, 139 | Tall Mountain Rock, Wide Mountain Rock | R B | generic plus BPlatforms |
| 140–143 | Arrow, Moving Arrow, Invisibility Arrow, Metal Arrow | R FG | generic (FrontGFX, top depth) |
| 144, 145 | Fence, Long Fence | R FGb | generic |

**Facing convention for flippable enemies** (51–70, 72):

* In the editor, a truthy `[3]` means `_xscale=100` (f5:173-180).
* At play time, a truthy `[3]` means `xscale=-100` (f5:1574-1583).
* (Hypothesis) The enemy clips face the opposite way from the `LDItem` frames, so both show the same
  direction.

### 3.2 Extra fields per item (defaults at placement, f5:502-634; edited in windows `W/frame_14..29`)

| id | Fields `[3]…` (default) | Editor window |
|---|---|---|
| 1 | xspeed (0), yspeed (0), facing "Right"/"Left" ("Right") | `ItemView0` (f5:780-783); `W/frame_24` |
| R items | scale flag (1), rotation (0) | `ItemView2` (`W/frame_15`). Rotation buttons ±5° (`DefineSprite_8700`/`8703`); flag toggle (`DefineSprite_8707`) |
| F items | facing flag (1) | `ItemView3` (`W/frame_16`) |
| 7 | speedX 3, speedY 0, distanceX 30, distanceY 0, Xoffstart 0, Yoffstart 0, DirectionX "Right", DirectionY "none", accel 0.5 (used for X and Y), scale 1, touch-and-go 0, disappear count 25 | `GreenPLView` (`W/frame_25`). Direction cyclers: `DefineSprite_8795` cycles Right→Left→none, `DefineSprite_8798` cycles Up→Down→none. Size buttons `DefineSprite_8827`; preview `PlayF` |
| 8 | speed 2, platform count 2, radius 50, angle offset 0, scale 1 | `GreenPLView2` (`W/frame_26`) |
| 9 | speedX 0, speedY 0, distX 0, distY 0, xoff 0, yoff 0, "Right", "none", accel 0.5, scale 80, blocktype 1 (1..31, `DefineSprite_8864`), rotdirection "Left", rotspeed 3, rotwait 72, quake 1 | `BlockView` (`W/frame_27`) |
| 18, 19 | rotation speed 2, start rotation 0 | `ItemFlippingPL` (`W/frame_17`) |
| 37 | launch power 15, rotation 0 | `ItemFlippingPL` (f5:796-799) |
| 38 | rotation 0, length 500, depth 400 | `ItemWater` (`W/frame_18`). Length and depth are applied on Apply |
| 39 | target x (=own x), target y (=own y), door type 1 | `ItemDoor` (`W/frame_19`) |
| 40 | target x, target y (=own position) | `ItemPipe` (`W/frame_21`). The editor draws a line to the target (`DefineSprite_7748_LDItem/frame_40`) |
| 44 | count 0, waittime 12, groundwaittime 16, fallspeed 7, fallaccel 1, riseaccel 0.1, risespeed 3, Xrange 30, mariowait "1" | `thwompView` (`W/frame_28`) |
| 45 | rotation 0, xscale 100, yscale 100, OnWait 64, OffWait 92, graphic-only "0" (window variable `disabled`), offstart 0, startOff "0" | `flameTowerView` (`W/frame_29`) |
| 71 | side "Both", rotation 0, speed 3, waittime 100, offset 0, frame 1, chase 0 | `ItemBill` (`W/frame_23`). Side buttons `DefineSprite_8770`; chase toggle `DefineSprite_8773`; frame 1..9 (`DefineSprite_8762`). Sprite 8763 has labels Red…Brown, so (hypothesis) frame = bill colour |
| 73 | text "This is a sign..." | `ItemSign` (`W/frame_22`) |
| 74 | duration 20 (seconds; timer is 32×dur frames at 32 fps) | `ItemSwitch` (`W/frame_20`) |
| 78–81 | Time 30 | `ItemSwitch` (f5:828-831) |

* **Other items** use the `ItemView` window (`W/frame_14`). It shows the position and has a Delete
  button.
* **Restart.** Placing ids 7–27 or 37 calls `RestartItems()`, which rebuilds every editor clip
  (f5:654-657).

## 4. Tiles

### 4.1 IDs

**Tile ids are frame numbers of `LDTile`** (sprite 9133, 758 frames). Frame 757 is labelled `Blank`, and
frame 758 is labelled `Bounds`: it is drawn outside the grid (f5:320, f5:375). Id **100 means empty**.

The palette (`DefineSprite_7752/frame_1/DoAction.as:1-32` with `DefineSprite_8517_LDSBTile/frame_1:1,28`)
has 12 tabs:

```
TileCountArray = [45,32,50,48,45,47,44,41,49,48,50,94]
tile id = 100 + 50*tab + slot     (slot 1..count)
name    = _root.TileNameArray<tab>[slot]
```

The name arrays are at `DefineSprite_8972_LDMenu/frame_1/DoAction.as:185-249`.

| Tab | Ids | Contents (from the name arrays) | Unlock (MaxStarCoins ≥) |
|---|---|---|---|
| 0 | 101–145 | Jungle ground/slopes/ceilings | 0 |
| 1 | 151–182 | 151–180 breakable blocks; 181 Cannon; 182 Switch Controlled Block (array entries 33–45 are stale Jungle names) | 0 |
| 2 | 201–250 | Blue / Green brick, Wall tile, Grey / Dark grey / Brown brick | 0 |
| 3 | 251–298 | Red / Large / Faded / Indented brick, Dark / Smooth stone, statues, metal, rocks, Bowser texture | 0 |
| 4 | 301–345 | Grass (same layout as Jungle) | 10 |
| 5 | 351–397 | Cave | 13 |
| 6 | 401–444 | Snow | 21 |
| 7 | 451–491 | Snow ledges, ice, alternate snow, cabin | 21 |
| 8 | 501–549 | Volcano, plateau, hot rock, lava | 25 |
| 9 | 551–598 | Sand, ancient / pyramid / desert brick, checkerboard | 28 |
| 10 | 601–650 | Evil brick, castle, hex brick, carpet, pillars, mosaics | 38 |
| 11 | 651–744 | Misc (castle-night mosaics, mansion, lego, battery, yellow brick, gravel, rock, underwater, clock, checker) | 43 |

* **Unlock thresholds** come from the tab-button sprite `DefineSprite_7795/frame_1/DoAction.as:12-37`.
  `array=[0,10,13,21,25,28,38,43]` is indexed by `tab-3` for tabs 4–6 and by `tab-4` for tabs 7–11. A
  locked tab is greyed and cannot be clicked. The "Unlock" help window shows the same thresholds
  (`DefineSprite_8923`).
* **Breakable blocks** 150–180 (f5:2270-2318) attach `BreakableBox {blocknum, stuffinside}` at
  `(32x-16, 32y)`. No tile graphic is attached.
  * `blocknum` = 1 for 150–155, 2 for 156–160, 3 for 161–165, 4 for 166–170, 5 for 171–175, 6 for
    176–180. By the palette names these are Breakable, Ice, Force Field, Stone, Grey Brick and Blue Brick.
  * `stuffinside` comes from `(id-1)%5`: 0 none, 1 3coins, 2 5coins, 3 10coins, 4 30coins.

### 4.2 Play-time tile behaviour (`LDAttachTile`, f5:2102-2410)

The branches are tested in order, and the first one that matches wins. "Solid" means a green-filled
polygon drawn into `Course.Platforms`. Coordinates are relative to the cell `[L=32x-32, R=32x] ×
[T=32y-32, B=32y]`.

| Class | Ids | Collision | GFX layer |
|---|---|---|---|
| empty | 100 | none | none |
| decor-back | 219, 606–612, 627, 628, 634, 635, 639–644, 661–671, 687–689, 700, 730, 731, 735, 738 | none (:2109) | Back |
| full | 101, 103–106, 117, 118, 121, 122, 129, 130, 133–136, 201, 210, 228, 237, 246, 251, 260, 265, 270, 275, 280, 285–296 except 293, 301, 303–306, 317, 318, 321, 322, 329, 330, 333, 334, 351, 353, 354, 397, 401, 403–406, 417, 418, 421, 422, 429, 430, 433, 434, 437, 438, 443, 444, 453, 454, 459, 460, 470, 473, 476, 479, 482, 485, 486, 491, 495, 501, 514, 527, 538, 539, 551, 564, 571, 576, 581, 586, 593, 594, 601, 622, 629, 636–638, 645, 650, 651, 656, 672, 677, 682, 690, 695, 705, 706, 715, 720, 725, 732–734, 736, 737, 739, 740 | L,T→R,B square (:2113-2123) | Front |
| bottom half | 102, 202, 211, 220, 229, 238, 247, 252, 261, 266, 271, 276, 281, 302, 352, 402, 472, 475, 478, 481, 484, 487, 502, 515, 528, 540, 552, 565, 572, 577, 582, 587, 595, 602, 623, 630, 646, 652, 657, 673, 678, 683, 691, 696, 701, 707, 716, 721, 726, 741 | y from T+16 to B (:2124-2134) | Front |
| top half | 137, 203, 212, 221, 230, 239, 248, 253, 262, 267, 272, 277, 282, 337, 375, 461, 471, 474, 477, 480, 483, 488, 492, 503, 516, 529, 541, 553, 566, 573, 578, 583, 588, 596, 603, 624, 631, 647, 653, 658, 674, 679, 684, 692, 697, 702, 708, 717, 722, 727, 742 | y from T to T+16 (:2135-2145) | Front |
| right half | 107, 109, 115, 307, 309, 315, 335, 370, 407, 409, 413, 415, 547 | x from L+16 to R (:2146-2156) | Front |
| left half | 108, 110, 116, 308, 310, 316, 336, 369, 408, 410, 414, 416, 546 | x from L to R-16 (:2157-2167) | Front |
| 45° slope, solid lower-left | 204, 213, 222, 231, 240, 249, 254, 263, 268, 273, 278, 283, 436, 489, 494, 504, 517, 530, 554, 567, 570, 574, 579, 585, 597, 604, 625, 632, 648, 654, 659, 675, 680, 685, 693, 698, 703, 709, 718, 723, 728, 743 | triangle (L,T)(R,B)(L,B) (:2168-2177) | Front |
| 45° slope, solid lower-right | 205, 214, 223, 232, 241, 250, 255, 264, 269, 274, 279, 284, 435, 490, 493, 505, 518, 531, 555, 568, 569, 575, 580, 584, 598, 605, 626, 633, 649, 655, 660, 676, 681, 686, 694, 699, 704, 710, 719, 724, 729, 744 | triangle (R,T)(R,B)(L,B) (:2178-2187) | Front |
| low slope (rising to the right) | 127, 131, 206, 215, 224, 233, 242, 256, 327, 331, 358, 366, 427, 431, 506, 519, 532, 556, 711 | triangle (R,T+16)(R,B)(L,B) (:2188-2197) | Front |
| low slope (rising to the left) | 128, 132, 207, 216, 225, 234, 243, 257, 328, 332, 357, 365, 428, 432, 507, 520, 533, 557, 712 | triangle (L,T+16)(R,B)(L,B) (:2198-2207) | Front |
| high slope (rising to the right) | 123, 125, 208, 217, 226, 235, 244, 258, 323, 325, 356, 364, 423, 425, 508, 521, 534, 558, 713 | quad (L,T+16)(R,T)(R,B)(L,B) (:2208-2218) | Front |
| high slope (rising to the left) | 124, 126, 209, 218, 227, 236, 245, 259, 324, 326, 355, 363, 424, 426, 509, 522, 535, 559, 714 | quad (R,T+16)(R,B)(L,B)(L,T) (:2219-2229) | Front |
| bottom-right quarter | 111, 113, 311, 313, 544, 591 | (:2230-2240) | Front |
| bottom-left quarter | 112, 114, 312, 314, 545, 592 | (:2241-2251) | Front |
| BPlatform tile | 613–621 | `LDTilePlatforms` frame id in `BPlatforms` (:2252-2257) | Back |
| invisible ground | 293 (palette name "Metal Cage") | full square in `Platforms.invisground` (:2258-2269) | Front |
| breakable | 150–180 | `BreakableBox` (4.1) | none |
| cannon | 181 | `CannonClip {cannonsetup:true, side:"Both"}` plus bottom-half solid (:2319-2330) | Front |
| switch block | 182 | `LDTilePlatforms` in `Platforms` (:2331-2336) | Back |
| other | everything else | `LDTilePlatforms` frame id in `Platforms`, so collision is the shape drawn in sprite 9228 (:2337-2342) | Back |

**Post-overrides** (applied in this order):

* Tiles 219–227, 629–633, 678–689 and 696–699 are forced to the Back layer (:2343-2346).
* Tiles 101–149, 300–485, 500–563 and 738 are forced to Front, unless their layer is `none` (:2347-2353).
* Tiles 470–485, 435–442 and 156–160 also fill `Course.Ice`, which makes them slippery (:2354-2363).
* 536 adds a bottom-half solid plus a full `Course.Lava` square; 537 adds a full solid plus `Lava`. Both
  are the "Lava" tiles in tab 8 (:2364-2399).
* Each list in the source contains duplicates, and some ids appear in a later list too: 253 in the
  high-slope list, 260 in the high-slope list, 491 in the bottom-half list. Those later entries are
  unreachable, because the earlier class wins.

**Switch block (182).** The orange switch-block graphic `DefineSprite_8996/frame_1/DoAction.as:1-22`:

* Shows at 50% alpha while `LevelDesignerMenu`.
* In play it becomes visible only while `OrangeBlockPLCount > 0` (blinking near the end).
* (Hypothesis) This is the clip inside `LDTile`/`LDTilePlatforms` frame 182, so the collision follows
  the visibility.

### 4.3 Level frame and horizontal transitions (f5:1238-1336, 1409-1476, 1524-1566)

**Level frame.** Course `"LevelDesigner"` uses the layer sprites `LevelDesignerBackGFX`, `FrontGFX`,
`Platforms`, `BPlatforms`, `Water`, `Ice`, `Lava`, `Edge` and `CamEdge` (sprites 7559–7571, all just
`stop()`; `Ice` is invisible). `StartChar` attaches `a+"BackGFX"` and so on (`frame_3/DoAction.as:48-64`).
The LD then draws the boundaries:

* Camera-edge strips (f5:1421-1448).
* Solid walls: a ceiling strip at y ∈ [-50, -32], walls at x < -32 and x ≥ 32W-32 (f5:1449-1469).
* A kill zone (`Edge`) below y = 32H+64 (f5:1470-1476).

**Item 43 (horizontal transition).**

* **Placement (editor).** The x coordinate snaps to 32 (f5:410-411; `LDItem/frame_43`). Placement is
  refused, and the ghost is tinted red, when x < 600, x > 32W-600, or the item is closer than 600 px to
  another 43 (f5:426-429, 471-474).
* **Play.**
  * The split x values, plus 0 and 32W, are sorted. Only the segment containing startX is built: tiles
    are copied, items are shifted by -leftWidth·32, and door/pipe targets `[3]` are shifted too. Items
    more than 100 px outside the segment are dropped.
  * `playingcourse` becomes `"LevelDesigner"+startBlock` (f5:1403-1407).
  * Walking within 64 px of a segment edge plays a left/right transition, then rebuilds the neighbouring
    segment through a recursive `PlayLevelDesignerLevel` (f5:1549-1566).
  * The camera edges are offset by 96 / -64 px at internal boundaries (f5:1280-1287).

## 5. Music and background fields

**Music.** `LDMusic` indexes `LDSongIntroArray`/`LDSongRepeatArray` (f5:1177-1178; used f5:1490-1491).
The selector (`DefineSprite_8556`) covers frames 2..19, so `LDMusic` runs 1..18.

| # | Intro / Repeat |
|---|---|
| 1 | PrincessPeachesCastle-Intro / -Repeat |
| 2 | Bombomb Battlefield Intro / Repeat |
| 3 | Secret Course - Intro / Repeat |
| 4 | SuperMarioGalaxyPurpleCoin-Intro / -Repeat |
| 5 | Rainbow Ride - Intro / Repeat |
| 6 | Boos Mansion - Intro / Repeat |
| 7 | HazyMazeCave-Intro / HazyMazeCave-Rock |
| 8 | Snowmans Land - Intro / Repeat |
| 9 | Melty Molten Galaxy - Intro / Repeat |
| 10 | Gritzy Desert (SSBB) Intro / Repeat |
| 11 | BowserTrapIntro / BowserTrapRepeat |
| 12 | Boss Music 64 - Intro / Repeat |
| 13 | Boss Music / Boss Music |
| 14 | BuoyBaseGalaxy(Dry)-Intro / -Repeat |
| 15 | Airship Theme Intro / Repeat |
| 16 | Super Mario Galaxy Bowser Battle 2 - Intro / Repeat |
| 17 | Super Mario Galaxy Bowser Battle - Intro / Repeat |
| 18 | InsidetheCastleWalls / InsidetheCastleWalls |

**Background.** `LDCourseBG` sets the four parallax layer linkages (f5:1337-1400). The selector
`DefineSprite_8571` covers frames 2..16, so the value runs 1..15. The previews come from
`DefineSprite_8586`. Columns: Far = `LevelDesignerFarBackground`, BG = `…Background`, Mid = `…MidBackground`,
Close = `…CloseBackground`.

| # | Far | BG | Mid | Close |
|---|---|---|---|---|
| 1 | CloudBackground | GrassandHillsBG | | |
| 2 | 1-FarBG | GrassandHillsBG | | |
| 3 | SecretLevelBG | | | |
| 4 | MovingCloudsBackground | | | |
| 5 | 3-farBG | 3-BG | | |
| 6 | 2-farBG | | | |
| 7 | 4-farBG | | | |
| 8 | 5-5FarBG | 5-5BG | 5-5MidBG | 5-5CloseBG |
| 9 | M1-Background | | M1-1MidBG | M1-1CloseBG |
| 10 | M1-Background | | | |
| 11 | 4-farBG | | 8-UpperInsideMidBG | 8-UpperInsideCloseBG |
| 12 | 4-farBG | | LD-CastleLavaCloseBG | |
| 13 | SpaceFarBG | | | |
| 14 | 4-farBG | | 8-InsideFarBG | 8-InsideCloseBG |
| 15 | LD-Black | | | |

* **Parallax offsets.** The layers are offset by `(16W, 24H)` divided by 10, 5 and 2 (f5:1478-1485).
* **Course name.** It is shown with `AreaTextClipF(name, 12+len)` on test start (f5:1486-1489). The Info
  window turns an empty name into "untitled" (`W/frame_3:4-16`).

## 6. Save slots (local SharedObject)

`SaveLDCourse(num)` and `LoadLDCourse(num)` are at `frame_2/DoAction.as:372-441`. There are 3 slots in
the SharedObject **`SuperMario63LDSavedFile`**.

**Keys.** Each slot n ∈ {1, 2, 3} stores native AMF values, not the code string:

| Key | Value |
|---|---|
| `level<n>Tiles` | the `TileArray` (array of columns) |
| `level<n>GridX` | grid width |
| `level<n>GridY` | grid height |
| `level<n>Items` | the `LDItemArray` (array of arrays) |
| `level<n>BG` | background number |
| `level<n>Music` | music number |
| `level<n>Name` | raw name, not escaped |

**Saving.** `SaveLDCourse` copies the current level into the `_root.level<n>*` mirrors, then writes all 3
slots back.

**Loading.**

* **`LoadLDCourse(0)`** refreshes only the mirrors. An empty or invalid slot shows as "Untitled n" with
  0×0 size and BG 1.
* **`LoadLDCourse(n)`** loads slot n. If `TileArray` is undefined or GridX is NaN, it falls back to
  `EraseLevel()`.
* `LoadLDCourse(0)` also runs once at boot (`frame_2/DoAction.as:287`).

**Round trip.** `LoadCourseFromSave(n)` = `LoadLDCourse(n)` followed by
`LoadCourseFromCode(GetCode())` (f5:1139-1143), so every load passes through the code format. After
saving, `FSave` re-loads the slot the same way (`W/frame_5:11-23`).

**Save and Load windows.**

* **Windows:**
  * `Save` (`W/frame_5`) and `Load` (`W/frame_8`) each have two sub-pages, chosen with `DefineSprite_8610`
    buttons: `SaveText`/`SaveCookie` and `LoadText`/`LoadCookie`.
  * Slot widgets are `DefineSprite_8650` (save) and `DefineSprite_8675` (load), with `filenum` 1..3 set by
    clip events in `W/frame_7` and `W/frame_10`. Each asks for Yes/No confirmation through 8639/8643/8647
    or 8672.
* **Text pages:**
  * The SaveText page copies `coursetext = GetCode()` to the clipboard (`System.setClipboard`,
    `DefineSprite_8621`).
  * `DefineSprite_8627` opens `System.showSettings(1)`, the Flash local-storage settings panel.
    (Hypothesis) It sits on the SaveCookie page.

## 7. Online features

All calls are `LoadVars.sendAndLoad(..., "POST")` to runouw.com. The domain's policy file is loaded at
boot (`frame_1/DoAction.as:71`). **The SWF contains no upload or submit call.** Sharing happens outside
the game: you copy the code from the Save→Text page. The `Sha` page of sprite 9749 has no script.

| URL | Sent | Received | Evidence |
|---|---|---|---|
| `http://runouw.com/levels/leveldesigner/listlevels.php` | `start=Page*8`, `length=8`, `order` | `total` (the first space-separated token is a number; pages = ceil(total/8)), `code` = rows joined by `|` (with a trailing empty row), each row comma-separated `id,name,author,score,difficulty,?,votes` | `DefineSprite_9703/frame_1/DoAction.as:11-75` |
| `http://runouw.com/levels/leveldesigner/getstats.php` | `id=LDSelectedLevel` | `votedscore, voteddiff, name, author` (escaped), `score, difficulty, votes1, votes2, code` (the level code, stored in `_root.LoadedCode`), `comment` | `DefineSprite_9745/frame_1/DoAction.as:11-42`, `frame_2:1-6` |
| `http://runouw.com/levels/leveldesigner/openlevelinbrowser.php?id=<id>` | GET via `getURL(..., "_blank")` | – | `DefineSprite_9739/frame_1/DoAction.as:18` |

**Browser controls.**

* `order` values cycle with the sort buttons:
  * `newest`/`oldest` (9679)
  * `name`/`name2` (9670)
  * `author`/`author2` (9673)
  * `best`/`worst` (9676)
* The default order is `newest`, starting at Page 0 (`DefineSprite_9749/frame_1:44-48`).
* Paging buttons:
  * ±1 page: 9691 and 9694.
  * ±10 pages: 9699 and 9702.
* All of these call `Refresh()` (`DefineSprite_9703/frame_2:42-52`), which removes the rows and re-fetches.

**List display.**

* Rows are `LDPRow` clips (sprite 9687), placed 20 px apart and clicked by y position
  (`DefineSprite_9703/frame_2:15-41`).
* The score is shown as `x.xx/5`, or as `---` when field [6] is less than 3 (votes).
* A difficulty frame is computed but never used (`DefineSprite_9703/frame_1:64-70`).

**Opening a level.**

1. Selecting a row and pressing 9715 sets `LDSelectedLevel` and calls `N("Lev")`, which sets
   `LDMenuFrame = 2`.
2. On the stats page, 9735 (`_parent._parent.nextFrame()`) goes to sprite 9749's frame 3. That frame runs
   `EraseLevel(); LoadCourseFromCode(_root.LoadedCode)` (`DefineSprite_9749/frame_3:26-27`).
3. Because `LDMenuFrame == "2"`, `CreateLevelDesigner` opens the `Otherlevel` window (f5:122-125).

(Hypothesis) The exact placement of the buttons in sprite 9749's frames comes from their behaviour; it was
not checked against the display list.

## 8. Editor UI behaviour

* **Menu bar** (`DefineSprite_7691`, labels File/View/Tiles/Items/Help). Each entry calls a function on
  `_root.M`:
  * File: Course Info, Reset Course, Test Course, Save Course, Load Course, Exit.
  * View: CloseWindows, Movement Settings, Toggle Layering, Re-Center Camera.
  * Tiles: Place Tiles, Eraser, Change Grid Size.
  * Items: Place Items, Select Items, Eraser.
  * Help: Unlock, Controls, Instructions.

  The menu tables are at `DefineSprite_7691/frame_1/DoAction_2.as` and `frame_2..5`. The headers are
  7692–7700, and the handlers `W*F` are in `DefineSprite_8972_LDMenu/frame_1/DoAction.as:21-184`.
* **Window.** There is one floating `Window1` (sprite 8971, 38 frames). Its frame is chosen by the
  label in `.frame` (`W/frame_1:5-14`):
  * Info, Reset, Save, Load, Exit, GridSize, TileView, ItemView*, Controls, Unlock, Inst, Otherlevel and
    others. Each frame sets the window size (`widt`, `heigh`).
  * Title-bar drag: 8523. Close button: 8525.
  * While the mouse is over the window, `_root.MenuAccess` is set, which suppresses painting.
  * New levels open `Info`; the first new level of a session opens `Inst` (the flag `LDRelayIntructions` is not saved) (f5:32-37).
* **Side panel** (sprite 8518, labels PlaceTiles/PlaceItems). It slides in when `_root.sideframe` is set
  and holds the tile palette (7752) or the item palette (8429), with tabs (7795/7801, 8452) and a
  scrollbar with mouse-wheel support (7762).
  * The mode buttons are 8428 (select: `TileSelect`/`ItemSelect`) and 8422 (eraser).
  * Name readouts are 8419 (tiles) and 8446 (items).
  * When the panel hides, `PlaceMode=""` is set.
  * Bug: `WPlaceTilesF` uses `==` where it means `=` (`LDMenu:91`).
* **Painting.** In `PlaceMode="Tile"`, holding the mouse writes `PlacingTile` into `TileArray`. Holding
  **Shift** writes `BlankTile` instead. Fast drags are interpolated in substeps (f5:282-328).
* **Items.**
  * In `Item` mode a 75%-alpha ghost follows the cursor; **Ctrl** snaps it to 8 px (f5:391-437). Click
    to place. **Shift** keeps you in Item mode; otherwise the mode drops back to `ItemSelect` (f5:650-653).
  * In `ItemSelect`, the topmost hit item nearest the cursor is highlighted (f5:661-699). Click to open
    its window; drag to move it, except id 43 (f5:720-758).
  * **Delete** removes the last clicked item, or in `ItemErase` mode the item under the cursor
    (f5:700-715, 844-851). `DeleteItem` (f5:874-913) swaps the last item into the deleted slot, so item
    order is not preserved.
* **Camera and keys** (f5:214-277, 856-859):
  * Arrow keys scroll at `ScrollSpeed` (default 15; slider 1..100 in `DefineSprite_8916`).
  * PageUp/PageDown or `+`/`-` (key codes 187/189) zoom between 0.75 and 1.5.
  * **Ctrl+Enter** tests the level.
  * `LDcentercam` centres on the start item (f5:1144-1161).
  * The view is clamped to the grid (f5:290-293).
* **Grid size** (`DefineSprite_8596/frame_1/DoAction.as:1-249`):
  * Buttons add or remove a row at the top or bottom, or a column at the left or right. Holding a button
    auto-repeats.
  * Width is limited to 25..998 and height to 17..998 (MinX 24 / MinY 16, with a strict `>Min+1` test).
  * Adding or removing at the top or left shifts all items by ±32, and door/pipe targets too.
* **Reset** (`W/frame_4`): Keep (8604) or Delete (8608). Delete fades in `LDWResetScreenFilter`
  (sprite 8598), which calls `LDDeleteF` (erase, then rebuild) once it is opaque.
* **Exit** (`W/frame_11`): Continue (8679) or Quit (8682). Quit goes to root `LDMenu`. The 8970 button
  does the same, and 8966 is a Test button.
* **Help.** The Instructions pages use `helpfra` 1..6 (8946/8956/8958).

### 8.1 Widget index

These small sprites are mostly generic hover-scale buttons; each one calls a function on its parent
window.

| Sprite | Role |
|---|---|
| 7701 | Menu bar; sets `MenuAccess` while hovered |
| 7751 | Closes the side panel (`sideframe = undefined`) |
| 7758 | Scrollbar handle (`held`) |
| 8527 | Window background sized to `widt`/`heigh` |
| 8690 | Delete button: `DeleteF` |
| 8727 | Apply button: `ApplyF` |
| 8729 | Cancel button: `CancelF` |
| 8829 | Preview button: `PlayF` |
| 8786 | Toggles `xdirection` Right/Left (item 1 facing, `W/frame_24`) |
| 8811 | Greys out and zeroes the X fields when `xdirection=="none"` |
| 8804 | Greys out and zeroes the Y fields when `ydirection=="none"` |
| 8816 | Touch-and-go toggle |
| 8820 | Touch-and-go indicator |
| 8849 | Block-type preview |
| 8860 | `rotdirection` Left/Right toggle |
| 8896 | Flame-tower `disabled` toggle |
| 8905 | Flame-tower `startOff` toggle |
| 9707 | LD menu: New level (`N("LD")`) |
| 9711 | LD menu: Share (`N("Sha")`) |
| 9719 | LD menu: Title (`N("TS")`) |
| 9726 | Back to sprite 9749 frame 1 |

**Editor previews.**

| Sprite | Previews | Used by |
|---|---|---|
| 7703 | Moving platform (`Start2`) | `LDItem` frame 7 |
| 7706 | Circle platform | `LDItem` frame 8 |
| 7714 | Rotating block, 31 block types | `LDItem` frame 9 |
| 7717 | Rotating triangle | `LDItem` frames 24–27 |

(Hypothesis) The previews are the `clip` children of those `LDItem` frames.

## 9. Open questions

1. What is field [5] in a `listlevels.php` row? It is never read.
2. Which exact `LDTilePlatforms` (sprite 9228) frame shapes back the "other" tile class? This needs a
   shape-level export.
3. The orange switch block: how are the frame-182 clip and the collision tied to `OrangeBlockPLCount`?
4. Door `doortype` (item 39 `[5]`): which window widget edits it, and what range does it take?
5. Is the flame-tower `[8]` flag ("disabled" in the window, `graphic` at runtime) really "no hazard"?
6. What does the stray cell (from the extra trailing column after a load followed by "add row") do to the
   next code? Does it shift the grid by one cell?
7. The exact character set AS2 `escape()` leaves untouched in the name and sign text. Decoders should
   accept any `%XX`.
8. Tile 293 is named "Metal Cage" but uses a separate `invisground` collision clip. Why? Is there a
   special interaction?
