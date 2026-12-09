# Matching status

**The disassembly matches.** Assembling the 8,882 listings in `src/asm/` and injecting them into
the target SWF reproduces the original file **byte for byte**: SHA-256
`b1ddb2f7ac6c09e7154771ac2335d962d58536b8dba5720b8c5ff18bb65c917a` for the compressed file, and
`3f0df633…87e3e7` uncompressed.

## How to check

```bash
tools/verify.sh /path/to/sm63.swf
```

`tools/avm1.py build` parses your SWF, assembles every `src/asm/**/*.asm` listing, writes the bytes
into the matching DoAction, clip-action record or button-action record, and re-serialises the
file. Tag header forms (short or long) are preserved. The file is recompressed with zlib level 6,
which turned out to be exactly what produced the original stream. `verify.sh` then requires
`cmp` to report the input and output identical.

**Negative control:** changing one string (`"Hello, I am a Toad."` in
`DefineSprite_2543/frame_1/DoAction.asm`) changes the rebuilt hash. So the build really comes
from `src/asm`.

*Caveat:* byte-identical **compression** depends on the zlib implementation. A Python built
against zlib-ng, for example, could produce a different deflate stream. The uncompressed
comparison (`tools/avm1.py check`) is independent of that.

## The three source views

| Tree | Producer | Purpose | Reassembles exactly? |
|---|---|---|---|
| `src/as/` | FFDec, decompiled AS2 | reading and understanding | no (decompiled source) |
| `src/pcode/` | FFDec P-code | familiar FFDec syntax | 8,417 / 8,430 action-bearing tags (see below) |
| `src/asm/` | `tools/avm1.py` | **matching source of truth** | **8,882 / 8,882 blocks, whole file identical** |

The three trees share paths: `src/as/X.as` ↔ `src/pcode/X.pcode` ↔ `src/asm/X.asm`.

### `src/asm` listing format

Everything is kept: unreachable code, the exact type of each pushed value (`5` = int32,
`d:5.0` = double, `f:` = float32, `c:N` / `C:N` = constant-pool index, `r:N` = register), and
`-0.0`. Branches and function, `with` and `try` bodies refer to labels (`L<hex offset>`).
Constant-pool lookups are shown as trailing comments. See the docstring of `tools/avm1.py` for the
full syntax. No `.raw` fallback lines were needed anywhere in this SWF.

## Why FFDec's P-code alone is not enough

`tools/roundtrip.py` compares an FFDec `-importScript` rebuild from `src/pcode` with the original:

- **`-0.0`** is printed as `0.0`. Fixed in `src/pcode` by `tools/pcode_fixups.py` (7 literals in
  4 blocks).
- **Unreachable code is dropped.** Adobe's compiler emits patterns such as
  `If L; Jump L; Push x; Return; L:`, and FFDec's text leaves out the dead middle. This affects 13
  blocks: `frame_2/DoAction_2`, `frame_5/DoAction`, CheepCheep, Toad (sprite 2543 and 3
  placements), Penguin, Big Bully, Bully, and sprites 6708, 6776 and 6834.
- **FFDec rewrites `PlaceObject` tags** it touches, with equal values but different bit-packing
  (183 tags).

`src/pcode` therefore stays as a readable companion view. `src/asm` is the one that builds.
