# Uniform 4-frames of types $6^{23}$, $6^{27}$, $6^{39}$, $6^{47}$ and explicit inflation

**23, 27, 39 or 47 teams of six people can play $2u$ rounds in which one team rests and everyone else meets in groups of four, so that each team rests twice, any two people from different teams meet exactly once, and teammates never meet.** Inflating these four base schedules—together with self-contained alternative size-18 certificates for 23 and 27 teams—using elementary arithmetic over $\mathbb{F}_9$ and $\mathbb{Z}_v$ gives index-one uniform 4-frames of type $(6w)^u$ for $u \in \{23, 27\}$ (every positive odd $w$) and $u \in \{39, 47\}$ (every positive $w$ coprime to $6$).

Christopher Nelson · Multitude Observatory - Multipass AI LLC · [ORCID 0009-0008-1359-2574](https://orcid.org/0009-0008-1359-2574)

## Where these types stand in the literature

D. R. Stinson, [*In the Frame*](https://bica.the-ica.org/Volumes/98/Reprints/BICA2022-38-Reprint.pdf#page=23), Bulletin of the ICA **98** (2023), Theorem 4.1 on page 81 (also [arXiv:2210.00517](https://arxiv.org/abs/2210.00517)), lists the following possible exceptions for $h \equiv 6 \pmod{12}$:

- **(2a)** $h = 6$ and $u \in \{7, 23, 27, 35, 39, 47\}$;
- **(2b)** $h = 18$ and $u \in \{15, 23, 27\}$;
- **(2c)** $h \in \{30, 66, 78, 114, 150, 174, 222, 246, 258, 282, 318, 330, 354, 534\}$ and $u \in \{7, 23, 27, 39, 47\}$ (70 pairs);
- **(2d)** $h \equiv 6 \pmod{12}$ with $42 \le h \le 11238$, excluding the 13 sizes above 30 in (2c), and $u \in \{23, 27\}$ (1,842 pairs).

This folder constructs $6^{23}$, $6^{27}$, $6^{39}$ and $6^{47}$ from (2a), together with explicit inflation covering **1,898** distinct parameter pairs in (2c) and (2d): all **56** pairs of (2c) with $u \ne 7$ and all **1,842** pairs of (2d). The type $6^{35}$ follows from weighting A. D. Forbes's 5-GDD of type $2^{35}$ by three ([arXiv:2202.13911](https://arxiv.org/abs/2202.13911)), and $u = 7$ ($6^7$ and the 14 pairs of (2c) at $u = 7$) remains outside these constructions. We re-read Stinson's survey on 21 December 2026.

## Base schedules

Full proofs and conventions are in [CONSTRUCTION.md](CONSTRUCTION.md) (size 6) and [INFLATION.md](INFLATION.md) (size 18 and inflation).

| Type | People | Rounds × groups | Groups in all | Rests per team | Games per person | Pairs that meet once | Teammate pairs (never meet) | Seed | Schedule |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| $6^{23}$ | 138 | 46 × 33 | 1,518 | 2 | 44 | 9,108 | 345 | [seed23.json](seed23.json) | [rounds23.json](rounds23.json) |
| $6^{27}$ | 162 | 54 × 39 | 2,106 | 2 | 52 | 12,636 | 405 | [seed27.json](seed27.json) | [rounds27.json](rounds27.json) |
| $6^{39}$ | 234 | 78 × 57 | 4,446 | 2 | 76 | 26,676 | 585 | [seed39.json](seed39.json) | [rounds39.json](rounds39.json) |
| $6^{47}$ | 282 | 94 × 69 | 6,486 | 2 | 92 | 38,916 | 705 | [seed47.json](seed47.json) | [rounds47.json](rounds47.json) |
| $18^{23}$ (alt.) | 414 | 138 × 99 | 13,662 | 6 | 132 | 81,972 | 3,519 | [wide23.json](wide23.json) | [rounds18_23.json](rounds18_23.json) |
| $18^{27}$ (alt.) | 486 | 162 × 117 | 18,954 | 6 | 156 | 113,724 | 4,131 | [wide27.json](wide27.json) | [rounds18_27.json](rounds18_27.json) |

Each schedule file is a JSON list of rounds; each round has `off` (the resting team in $0, \dots, u-1$) and `groups` (lists of four players in $0, \dots, hu-1$, with player $p$ on team $\lfloor p/h \rfloor$).

The two size-18 files ([wide23.json](wide23.json), [wide27.json](wide27.json)) are self-contained alternative certificates for the same two parameters already constructed in [../PROOF.md](../PROOF.md) (for $18^{23}$, `rounds18_23.json` shares zero blocks with `../frame_18_23.json`). They are included so the inflation proof here is completely self-contained.

## Explicit inflation and exact overlap accounting

As proved in [INFLATION.md](INFLATION.md), repeated inflation by factor $9$ using $\mathbb{F}_9 = \mathbb{F}_3[i]/(i^2+1)$ (slopes $0, 1, -1, i$) and by any factor $v > 1$ coprime to $6$ using $\mathbb{Z}_v$ (slopes $0, 1, 2, 3$), via Rees and Stinson (1992), Construction 2.2, requires no external $\mathrm{RTD}(4,m)$ existence theorem and yields:

- $(6w)^u$ for $u \in \{23, 27\}$ and every positive odd $w$;
- $(6w)^u$ for $u \in \{39, 47\}$ and every positive $w$ with $\gcd(w, 6) = 1$.

Within Stinson's Theorem 4.1(2c, 2d), this covers **1,898** distinct parameter pairs (56 in (2c) and 1,842 in (2d); the six base types are excluded). This count measures list coverage, not new discoveries. The exact overlap with other routes is:

| Subset of the 1,898 covered pairs | In (2c) | In (2d) | Total | Notes |
|---|---:|---:|---:|---|
| Already in [../COROLLARY.md](../COROLLARY.md) | 0 | 620 | 620 | $h = 18m$, odd $5 \le m \le 623$, $u \in \{23, 27\}$ (124 of these also follow from Forbes Thm. 1.2) |
| Outside `../COROLLARY.md`, via Forbes (2023) Thm. 1.2 × weight 3 | 8 | 244 | 252 | Multiples of 30 not covered by `../COROLLARY.md` (376 multiples of 30 in total across both rows) |
| Outside both above, via [gdd-block-size-five](https://github.com/cbnnexus/gdd-block-size-five) × weight 3 | 4 | 0 | 4 | $30^{27}, 30^{39}, 30^{47}, 150^{27}$ from the 5-GDDs $10^{27}, 10^{39}, 10^{47}, 50^{27}$ |
| Covered by none of the three routes above | 44 | 978 | 1,022 | Includes $54^{23}, 54^{27}$ and all non-multiples of 18 and 30 in (2c, 2d) |
| **Total covered by [INFLATION.md](INFLATION.md)** | **56** | **1,842** | **1,898** | All **1,278** pairs outside `../COROLLARY.md` follow from the four size-6 seeds alone |

## Check it yourself

All scripts require Python 3.10 or later and only the standard library. Run them in this directory (`groups-of-six/`):

```sh
python verify_independent.py
python verify_inflation_independent.py
python check.py rounds23.json rounds27.json rounds39.json rounds47.json
python audit.py 23 27 39 47
python expand18.py
python inflate.py
```

- [verify_independent.py](verify_independent.py) was written from the definition without consulting the finder scripts. It audits `seed23.json`–`seed47.json`, independently rebuilds all four size-6 schedules, confirms exact equality with `rounds23.json`–`rounds47.json`, checks all 14,556 blocks, 87,336 cross-team pairs (multiplicity 1) and 2,040 teammate pairs (multiplicity 0), verifies a punctured $\mathrm{AG}(2,4)$ ($3^5$) control, and rejects 10 adversarial corruptions including teammate swaps preserving all round totals.
- [verify_inflation_independent.py](verify_inflation_independent.py) was written separately from the mathematical definitions and [INFLATION.md](INFLATION.md). It re-verifies all four size-6 frames, independently audits and expands `wide23.json` and `wide27.json` (confirming exact match with `rounds18_23.json` and `rounds18_27.json`), checks all field axioms of $\mathbb{F}_9$ and 17 explicit $\mathrm{RTD}(4,n)$ designs ($n=9$ and 16 orders $v \in [5, 89]$), verifies **11 complete inflated schedules from the definition** ($30^{23}, 30^{27}, 30^{39}, 30^{47}, 42^{23}, 54^{23}, 54^{27}, 90^{23}, 90^{27}, 162^{23}, 270^{23}$, up to 3,073,950 blocks and 18,443,700 cross-team pairs), checks all 1,898 factorizations and overlap counts, and rejects 11 adversarial corruptions.
- [expand.py](expand.py), [check.py](check.py), [audit.py](audit.py), [expand18.py](expand18.py) and [inflate.py](inflate.py) are the finder's reproduction and verification scripts. Run `python inflate.py 23 54` to stream an expanded schedule one JSON round per line.

[SHA256SUMS.txt](SHA256SUMS.txt) lists SHA-256 checksums of every file in this directory.

## Scope, limits and credit

- **What is claimed.** Explicit existence certificates for index-one uniform 4-frames of types $6^{23}, 6^{27}, 6^{39}, 6^{47}$ (and alternative certificates for $18^{23}, 18^{27}$), together with an explicit inflation proposition covering $(6w)^u$ as stated above (1,898 pairs in Stinson Theorem 4.1(2c, 2d)). We make no claim of priority, a general classification, or nonexistence for $u = 7$.
- **Limitations.** For $u = 7$, separate constructions now give [$6^7$](../six-by-seven/) and [the 14 pairs of (2c)](../seven/). Huge inflated schedules are established by the algebraic proof and factorization check rather than full materialization (11 concrete inflated schedules up to $270^{23}$ were materialized and verified from the definition). Paywalled full-text articles in combinatorics journals and MathSciNet/zbMATH reviews were not exhaustively full-text searched, so indirect constructions in unindexed literature cannot be ruled out with certainty. The work has not been reviewed by other mathematicians.
- **Credit.** **Christopher Nelson** · Multitude Observatory - Multipass AI LLC · [ORCID 0009-0008-1359-2574](https://orcid.org/0009-0008-1359-2574) · support@multipassai.com. Multitude ran autonomous AI sessions for this work. GPT constructed the four size-6 seeds and two alternative size-18 seeds, wrote [CONSTRUCTION.md](CONSTRUCTION.md), [INFLATION.md](INFLATION.md), and the expansion/checking scripts (`expand.py`, `check.py`, `audit.py`, `expand18.py`, `inflate.py`). Gemini independently verified all four size-6 frames, both size-18 frames, the inflation theorem, all 1,898 factorizations, 11 full inflated schedules, Node.js cross-checks, and prior art (`verify_independent.py`, `verify_inflation_independent.py`), and prepared this package.

[MIT License](../LICENSE)
