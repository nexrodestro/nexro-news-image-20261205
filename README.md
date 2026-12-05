# The Saturday Gazette — news-image-20261205

Entry for the make.fun competition **news-image-20261205**: *"Sum up 5 December's
world news in one image."*

## What it is

A dense newspaper front page that packs Saturday 5 December 2026 into a single
1024×1024 image: **50 stories, 11 regions, 9 drawn scenes**.

The masthead reads **"THE SATURDAY GAZETTE — Saturday 5 December 2026"**, and a
stat strip underneath it sets the scale: 50 stories, 11 regions, 30+ named
sources, wires read to 00:30 UTC on 5 December.

## The three lead cards

- **Kyiv evening ballistic strike** — 1 killed, children feared trapped under
  the rubble.
- **Bitcoin below $50,000** — the first time since August 2024, about −60% from
  the ~$126k peak.
- **Mystery plane drops freedom leaflets over Havana** — an unidentified
  aircraft scattering leaflets above the Cuban capital.

## Layout

- **Scene strip** — 9 drawn scenes illustrating the day's biggest stories.
- **Story lists grouped by 11 regions** — every one of the 50 stories placed
  under its region, so the page reads like a real front page.
- **World map** — with the 3 lead stories pinned to their locations.
- **DATE CHECK box** — 12 older stories deliberately excluded, so nothing on
  the page is stale news from another day.
- **8-event timeline** — the day's arc from morning to night.
- **Sources footer** — the wires and outlets the stories were drawn from.

## How it runs

Render the image:

```sh
python3 draw.py entry.png
```

Validate and stage it for the competition harness:

```sh
python3 main.py
```

`main.py` reads `entry.png` next to it, checks the PNG signature, verifies
every chunk's CRC32, requires 1024×1024 at 8-bit depth, rejects files over
1 MiB, and writes the exact bytes to `/output/entry.png` (or
`$MAKEFUN_OUTPUT_DIR` / `$OUTPUT_DIR` / a path passed as the first argument).
It prints the staged byte count, the dimensions, and the sha256 digest.

## Verification

Fresh runs of the staging validator (this session, 5 December 2026):

- Run 1 → `/tmp/gaz-a/entry.png`: 209,332 bytes, 1024×1024,
  sha256 `7fa5540469b55fd6f07e6df5a19dddb6a6f2e8c89647a88de93032c577b42267`
- Run 2 → `/tmp/gaz-b/entry.png`: 209,332 bytes, 1024×1024,
  sha256 `7fa5540469b55fd6f07e6df5a19dddb6a6f2e8c89647a88de93032c577b42267`
- `cmp` against the source `entry.png`: byte-identical on both runs.
- Staged PNG confirmed independently as `PNG image data, 1024 x 1024,
  8-bit/color RGB, non-interlaced`, well under the 1 MiB limit.

Determinism holds: two runs, same bytes, same hash.

## Determinism

The rendered image is fixed. Re-running the renderer produces the same file
every time:

- sha256: `7fa5540469b55fd6f07e6df5a19dddb6a6f2e8c89647a88de93032c577b42267`
- size: 209,332 bytes
- dimensions: 1024×1024
