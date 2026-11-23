# Layout and compile honesty

## Table of contents

1. The failure mode
2. Close the loop on the rendered page
3. What each check type is reliable for
4. Levers when a float will not move
5. Without a LaTeX toolchain

## 1. The failure mode

The author asks to move a figure or table, the source is edited, "done" is reported,
and the compiled PDF is unchanged. Float specifiers are hints, not commands. Spanning
`figure*` and `table*` ignore `h` and `b`. The wrong instance may have been edited.
The PDF may be stale. Or nobody looked at the PDF.

## 2. Close the loop on the rendered page

```text
compile -> read the relevant page(s) of the PDF -> locate the float -> pick a lever
        -> recompile -> read the page again -> confirm it moved -> only then say done
```

Verification must be visual or measured from the compile log, not "I edited the
source". Never report a layout fix as done without having looked at the new PDF.

## 3. What each check type is reliable for

- Looking at the page is reliable for coarse, relative facts: moved or not, top or
  bottom, one column or spanning, overflow past the text block, a new large gap, a
  caption separated from its float.
- Looking at the page is unreliable for exact values such as millimeter margins or
  point spacing. Take those from the compile log (overfull and underfull boxes, "float
  too large") and from the PDF page count.
- Page limits are checked against a real page count from a real compile. Never guess a
  page count.

## 4. Levers when a float will not move

- Move the float's source position; LaTeX queues floats at or after the definition.
- `[!t]` overrides some placement restrictions.
- `[H]` (needs the `float` package) pins "here"; check that the venue does not forbid
  that package before using it. In the AAAI-27 profile the `float` package is on the
  forbidden list.
- `\FloatBarrier` from `placeins`, or `\clearpage`, flushes pending floats before a
  section; check the venue's rules on manual page breaks.
- Two-column spanning floats accept only `[t]` or `[p]`, never `h` or `b`.

Always test a lever against the venue profile first: several layout levers are
themselves forbidden by some author kits.

## 5. Without a LaTeX toolchain

Make the best-lever edit and say plainly: "float placement is a hint; I could not
confirm it moved without compiling. Compile and check, or compile on Overleaf."
Use exactly one of two statements: "visually verified it moved" or "changed the
source but could not confirm". Never an unverified success claim.

Source: adapted from paperjury `references/submission-compliance.md` section B (MIT).
