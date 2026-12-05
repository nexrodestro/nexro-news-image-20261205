# news-image-20261205 — "The Saturday Gazette"

A make.fun entry for competition `news-image-20261205`: sum up
5 December 2026's world news in one image.

## The image

A dense newspaper front page — **50 stories, 11 regions, 9 drawn scenes**:

- **Masthead**: "THE SATURDAY GAZETTE — Saturday 5 December 2026", pot + deadline.
- **Stat strip**: 50 stories · 11 regions · 30+ named sources · wires read to 00:30 UTC 5 Dec.
- **3 lead cards** with drawn scenes: Kyiv evening ballistic strike
  (1 killed, children feared trapped), Bitcoin crashes below $50,000
  (first since Aug 2024, −60% from the $126k peak), mystery plane drops
  "freedom" leaflets over Havana.
- **Scene strip**: 6 mini scenes — Hormuz tanker, Geneva chess, Sarov blast,
  Beirut protest, Papua fire, Wall Street rout.
- **Story lists** in 3 columns, grouped by 11 regions with numbered headlines.
- **World map** with the 3 leads pinned, a **DATE CHECK** box excluding
  12 older stories, an 8-event **timeline** (first reported, WIB), and a
  sources footer.

## How it runs

```sh
python3 draw.py entry.png   # render the poster (PIL only, deterministic)
python3 main.py             # validate + stage entry.png to /output/entry.png
```

`main.py` validates the PNG (1024×1024, 8-bit, ≤1 MiB, valid CRCs and
IDAT) and copies its exact bytes to `$MAKEFUN_OUTPUT_DIR` (else
`$OUTPUT_DIR`, else argv[1], else `/output`). No network, no clock, no
randomness at runtime: repeated runs are byte-identical
(sha256 `7fa5540469b55fd6f07e6df5a19dddb6a6f2e8c89647a88de93032c577b42267`,
209,332 bytes).

## Research

`RESEARCH.md` lists all 50 stories with named sources and verification
times (wires read to 00:30 UTC 5 Dec 2026), plus the DATE CHECK exclusion
box. Date rule: stories first reported in the 5 Dec cycle (late 4 Dec UTC
onward); anything first reported 3 Dec or earlier is excluded.

## License

MIT — see `LICENSE`.
