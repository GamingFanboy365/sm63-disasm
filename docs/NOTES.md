# Research notes / log

A running log of what was done, what was found, and what is still open. Newest entries at
the top of each section. Subsystem write-ups are in [`engine/`](engine/).

## Background (sourced)

- *Super Mario 63* is a Flash fan game by **Runouw** (Robert Hewitt: programming; Steven:
  art). Its release date is listed as **June 10, 2009**. The last update came in **May 2012**
  and added Thwomps and Flamethrowers to the Level Designer.
  ([Runouw Wiki](https://runouw.fandom.com/wiki/Super_Mario_63),
  [Flash Gaming Wiki](https://flashgaming.fandom.com/wiki/Super_Mario_63))
- The game started out as *Super Mario Sunshine 128* and was renamed *Super Mario 63* in
  2008. ([Runouw Wiki](https://runouw.fandom.com/wiki/Super_Mario_63),
  [datahorde.org](https://datahorde.org/?p=1774))
- Fans call the 2009 release "Classic". The 2012 update ("1.5") is usually treated as
  canonical, and many mirror sites never received it.
  ([datahorde.org](https://datahorde.org/?p=1774),
  [TASVideos resources](https://tasvideos.org/GameResources/Flash/SuperMario63))

## Build identification

- File: `498969_Super_Mario_63__2009_.swf`. The `498969` matches the Newgrounds submission
  ID, and the Newgrounds listing gives the original June 2009 upload date.
- SHA-256 `b1ddb2f7ac6c09e7154771ac2335d962d58536b8dba5720b8c5ff18bb65c917a`.
- **Evidence it is the May 2012 content:** the Level Designer item table includes
  `"44 Thwomp"` and `"45 Flame Tower"`
  (`src/as/DefineSprite_8972_LDMenu/frame_1/DoAction.as:254`). The wiki says those items came
  with the May 2012 update. Newgrounds was a primary host, so the file on the original 2009
  page was most likely replaced in place. *(Open: compare against a known Classic build to
  confirm.)*
- Site check (`src/as/DefineSprite_2126/frame_1/DoAction.as`) splits `_root._url` on `.`
  and compares each part to `"ungrounded"` (Newgrounds' file CDN). If one matches, it sets
  `passed = "Newgrounds.com Version."`. A `file:` URL counts as "Running off of computer".
  The check only fills a string. It does not block play.
- The save `SharedObject` is still named `SuperMarioSunshine128SavedFile`
  (`src/as/frame_2/DoAction.as:5`), left over from the old title.
- The level-sharing backend was `http://runouw.com/levels/leveldesigner/listlevels.php` and
  `getstats.php`. The context menu links to `http://www.runouw.com`.

## Tooling

| Tool | Version | Use |
|---|---|---|
| JPEXS Free Flash Decompiler (FFDec) | 26.6.0 (Debian package, run with OpenJDK 21) | AS2 decompilation (`script:as`) and AVM1 disassembly (`script:pcode`) |
| `tools/swfindex.py` | repo | Standard-library-only SWF parser: symbols, sprites, labels, root timeline |
| `tools/progress.py` | repo | Status roll-up into the README tracker |

FFDec exports all 8,882 script blocks in about 10 s, with no decompilation errors in the log.

## Findings log

### Session 1

- The container is SWF v8 / AVM1 and has **no `DoInitAction`**, so there are no AS2 classes.
  The whole engine is `_root.Foo = function(){…}` definitions in root frames 2–5, plus
  per-object `*Code` sprites and `onClipEvent` handlers (6,264 of the 8,882 blocks).
- Root-frame engine split: frame 2 = save and input, frame 3 = course flow, audio and
  camera, frame 4 = Mario engine, frame 5 = Level Designer. Details in `docs/engine/*.md`.
- 161 sounds are exported for `attachSound`. Music is split into "Intro" and "Repeat" pairs
  (e.g. `PrincessPeachesCastle-Intro`/`-Repeat`), so loops are seamless intro → loop.
- Asset manifest: 182 `DefineSound` (178 MP3, 4 ADPCM, about 38 min in total; e.g.
  `TitleScreenTheme` is 44.1 kHz stereo MP3) and 1,236 bitmaps. See `data/sounds.csv` and
  `data/bitmaps.csv`.
- Course art is split into `<area>BackGFX`, `<area>FrontGFX` and `<area>Platforms`
  (collision) clips per area. That split is useful for a future port, because collision is
  already its own layer.

## Open questions (global)

- Confirm the build against a Classic (2009) SWF. Do a diff of the script sets.
- Byte-matching rebuild: can FFDec's P-code import reassemble every block to identical
  bytes? This is needed before the disassembly can be called "matching".
- Map the 770 unnamed sprites that carry scripts (`src/as/DefineSprite_<id>/` with no linkage name) to the areas or objects they belong to.
