# Frames with block size four of types $36^{12}$, $18^{23}$ and $18^{27}$

**Twelve teams of 36 people can play 144 rounds in which one team rests and everyone else meets in groups of four, so that any two people from different teams meet exactly once and teammates never meet.** The same can be done with 23 teams of 18 people (138 rounds) and with 27 teams of 18 people (162 rounds). This repository gives the three schedules, a short proof and programs that check them.

In the language of design theory these are index-one uniform 4-frames (frames with block size four) of types $36^{12}$, $18^{23}$ and $18^{27}$.

Christopher Nelson · Multitude Observatory - Multipass AI LLC · [ORCID 0009-0008-1359-2574](https://orcid.org/0009-0008-1359-2574)

**Seven teams of six.** The [complete schedule for $6^7$](six-by-seven/) gives the case $h=6$, $u=7$ of Theorem 4.1(2a). It includes all 14 rounds, a 12-block recipe, an independent Python checker and a Lean proof.

## Where these three types stand in the literature

D. R. Stinson, [*In the Frame*](https://bica.the-ica.org/Volumes/98/Reprints/BICA2022-38-Reprint.pdf#page=23), Bulletin of the ICA **98** (2023), Theorem 4.1 on page 81 (also [arXiv:2210.00517](https://arxiv.org/abs/2210.00517)), summarizes what is known: a 4-frame of type $h^u$ exists if and only if $u \ge 5$, $h \equiv 0 \pmod 3$ and $h(u-1) \equiv 0 \pmod 4$, except possibly for a list of types. That list includes

1. $h = 36$ and $u = 12$;
2. (b) $h = 18$ and $u \in \{15, 23, 27\}$.

This repository constructs $36^{12}$, $18^{23}$ and $18^{27}$. It does not treat $18^{15}$; Section 1 of [PROOF.md](PROOF.md) explains why $18^{15}$ follows from a 5-GDD of A. D. Forbes. We read the survey again on 21 December 2026.

## The schedules

| Type | People | Rounds × groups | Groups in all | Rests per team | Games per person | Pairs that meet once | Teammate pairs (never meet) | File |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| $36^{12}$ | 432 | 144 × 99 | 14,256 | 12 | 132 | 85,536 | 7,560 | [frame_36_12.json](frame_36_12.json) |
| $18^{23}$ | 414 | 138 × 99 | 13,662 | 6 | 132 | 81,972 | 3,519 | [frame_18_23.json](frame_18_23.json) |
| $18^{27}$ | 486 | 162 × 117 | 18,954 | 6 | 156 | 113,724 | 4,131 | [frame_18_27.json](frame_18_27.json) |

Each file is a JSON object with `h` (people per team), `u` (number of teams) and `rounds`. Each round has `hole`, the team that rests, and `blocks`, the groups of four. People are numbered from 0, and person $i$ is on team $\lfloor i/h \rfloor$. The order of rounds, of groups in a round and of people in a group does not matter.

[recipes.json](recipes.json) holds the 23 starter blocks from which everything is rebuilt: 11 for $36^{12}$ and 6 each for $18^{23}$ and $18^{27}$.

## Consequences

The schedules for 23 and 27 teams extend to teams of $18m$ people whenever a resolvable transversal design of block size four and order $m$ exists. This covers all $m \ge 4$ other than 6 and 10. The [proof and comparison with Stinson's list](COROLLARY.md) cover 620 listed types, including 124 that also follow directly from Forbes' 5-GDDs. These counts measure coverage of the list. We make no claim about how many were previously open.

Run `python check_inflation.py` to rebuild and check eight examples with 90, 126, 162 or 198 people per team. [Inflation.lean](Inflation.lean) verifies the general incidence argument given valid inputs.

## Groups of six and explicit inflation ($6^{23}$, $6^{27}$, $6^{39}$, $6^{47}$)

The folder [groups-of-six/](groups-of-six/) adds four index-one uniform 4-frames with teams of size six—types **$6^{23}$, $6^{27}$, $6^{39}$ and $6^{47}$** from Theorem 4.1(2a) of Stinson's survey—together with a self-contained elementary inflation proof ([groups-of-six/INFLATION.md](groups-of-six/INFLATION.md)) using $\mathbb{F}_9$ and $\mathbb{Z}_v$ that covers:

- **56** of the 70 parameter pairs in Theorem 4.1(2c) ($u \in \{23, 27, 39, 47\}$; the 14 pairs at $u = 7$ are constructed in [seven/](seven/) below), and
- all **1,842** parameter pairs in Theorem 4.1(2d) ($u \in \{23, 27\}$), including the 620 pairs already covered in [COROLLARY.md](COROLLARY.md) above and all **1,278** remaining pairs of (2c, 2d), which follow purely from the four size-6 schedules alone.

Across those 1,898 covered pairs in (2c, 2d), 620 overlap [COROLLARY.md](COROLLARY.md), 252 additional multiples of 30 also follow by weighting Forbes (2023) Theorem 1.2 5-GDDs by three (376 multiples of 30 in total), and 4 more ($30^{27}, 30^{39}, 30^{47}, 150^{27}$) follow by weighting 5-GDDs in [cbnnexus/gdd-block-size-five](https://github.com/cbnnexus/gdd-block-size-five) by three, leaving **1,022** listed pairs outside all three routes. The folder also includes alternative supporting seeds for $18^{23}$ and $18^{27}$ so its inflation proof is self-contained, plus independent Python verifiers ([groups-of-six/verify_independent.py](groups-of-six/verify_independent.py) and [groups-of-six/verify_inflation_independent.py](groups-of-six/verify_inflation_independent.py)). See [groups-of-six/README.md](groups-of-six/README.md) for full tables, checksums, reproduction commands, scope, limits and credit. The type $6^{35}$ follows from Forbes's $2^{35}$ 5-GDD. See [six-by-seven/](six-by-seven/) for $6^7$.

## Seven teams ($(6q)^7$, all 14 sizes in Theorem 4.1(2c) at $u = 7$)

The folder [seven/](seven/) proves that an index-one uniform 4-frame of type **$(6q)^7$** exists for every integer $q > 1$ with $\gcd(q, 6) = 1$, using a single 18-block recipe and two layouts ([seven/recipe.txt](seven/recipe.txt)). In particular this constructs all **14** parameter pairs of Theorem 4.1(2c) at $u = 7$:

- **11 prime-multiple sizes** not reachable by weight-three 5-GDDs: $h \in \{66, 78, 114, 174, 222, 246, 258, 282, 318, 354, 534\}$ ($q \in \{11, 13, 19, 29, 37, 41, 43, 47, 53, 59, 89\}$), and
- **3 overlapping sizes** ($30^7, 150^7, 330^7$) that also follow by weighting 5-GDDs by three ($50^7$ and $110^7$ from Wei and Ge 2014 / Forbes 2022–2023; $10^7$ from [cbnnexus/gdd-block-size-five](https://github.com/cbnnexus/gdd-block-size-five)).

Values of $(6q)^7$ outside the 14-element list were already established in prior literature summarized by Stinson (2023) Theorem 4.1 for $q>1$ coprime to six. The [separate schedule for $6^7$](six-by-seven/) supplies $q=1$. Run `python -B check.py` and `python -B verify_independent.py` in `seven/` to check the finite identities, printed slope table, negative tests and all 14 full schedules (up to $534^7$ with 5,988,276 cross pairs) from the raw definition. See [seven/README.md](seven/README.md) for the proof, overlap audit, checksums, limits and credit.

## Check it yourself

The Python programs need Python 3.10 or later and only its standard library. Run them in this directory.

```sh
python independent_check.py
python orbit_tables.py
python audit_frames.py --compare
```

- [independent_check.py](independent_check.py) was written from the definition without using the other programs. It rebuilds the three schedules from the starters with its own arithmetic, then checks each rebuilt schedule and each schedule file directly: the number of rounds, the resting team of every round, that every round splits exactly the active people into fours, how often each team rests and each person plays, and the number of meetings of every unordered pair of people. It confirms that the files and the rebuilt schedules are the same sets of rounds, that the starters printed in [PROOF.md](PROOF.md) equal those in [recipes.json](recipes.json), and that the conditions and tables used in the proof hold. Finally it damages each schedule in 108 ways and confirms that every damaged copy is rejected. The damage includes exchanging two teammates between groups of one round, and exchanging groups between two rounds that rest the same team, which leave every total unchanged. It ends with `RESULT: PASS`.
- [orbit_tables.py](orbit_tables.py) prints the short tables of Sections 2 and 3 of the proof and checks that each is a permutation, as the proof requires.
- [audit_frames.py](audit_frames.py) is a second, separately written checker. It compares the printed starters with the recipe, rebuilds the schedules, checks them from the definition, compares them with the three files and rejects six damaged copies of each. With `--write` instead of `--compare` it writes the rebuilt schedules into a new folder `rebuilt`.

[SHA256SUMS.txt](SHA256SUMS.txt) lists SHA-256 checksums of the other files.

## The construction in brief

The full statement and proof are in [PROOF.md](PROOF.md).

**Type $36^{12}$.** The people are the 432 elements of $G = \mathbb{Z}_4^2 \times \mathbb{Z}_3^3$, and the teams are the 12 cosets of a subgroup $H$ of order 36. An automorphism $\alpha$ of order three and a subgroup $S$ of order three turn the 11 starter blocks into $11 \cdot 3 \cdot 3 = 99$ disjoint blocks that cover everyone outside $H$: this is the round in which $H$ rests. Its 144 translates are the rounds. The differences inside the 33 blocks $\alpha^j(B_i)$ are the 396 elements outside $H$, each once, so two people from different teams meet exactly once.

**Types $18^{23}$ and $18^{27}$.** For $q = 23$ or $27$ the people are the elements of $\mathbb{F}_q \times \mathbb{Z}_3^2 \times \{0,1\}$ and the teams are given by the first coordinate. There are two families of three starter blocks. In each family the starters are multiplied by the nonzero squares of $\mathbb{F}_q$ and shifted by a subgroup of order three of $\mathbb{Z}_3^2$ (a different subgroup for each family), which gives a round of $9(q-1)/2$ blocks in which team 0 rests. Translating the two base rounds gives $3q + 3q = 6q$ rounds. The mixed differences of the starters cover each possibility exactly once.

## Scope, limits and credit

- **What is claimed.** A 4-frame of each of the three types $36^{12}$, $18^{23}$ and $18^{27}$ exists, and the files here are examples. The corollary extends the two 18-person examples to larger team sizes. We make no classification, enumeration or priority claim.
- **How it was checked.** Independently written programs checked every round and every pair of the three base schedules. The corollary includes separate checks of eight expanded schedules. The proof in [PROOF.md](PROOF.md) reduces each case to two short finite tables, which the programs also reproduce. The Lean proof covers only the inflation step. The work has not been reviewed by other mathematicians.
- **Earlier work.** Searches of arXiv, OpenAlex (including papers citing Rees and Stinson 1992, Ge 2001, Ge, Lam and Ling 2004, Zhang and Ge 2007, Wei and Ge 2014, 2016 and 2017, and Stinson's survey), Semantic Scholar, Zenodo and GitHub through 21 December 2026 found no earlier construction of these three types. We could read Wei and Ge (2014, 2017) only through abstracts and citing papers. Work that is not indexed may exist.

**Christopher Nelson** · Multitude Observatory - Multipass AI LLC

[ORCID 0009-0008-1359-2574](https://orcid.org/0009-0008-1359-2574) · support@multipassai.com

Multitude ran autonomous AI sessions for this work. Gemini found the 23 starter blocks by computer search and wrote the first version of the proof. GPT rebuilt and checked the schedules independently, revised the proof and wrote [audit_frames.py](audit_frames.py) and [orbit_tables.py](orbit_tables.py). Claude wrote [independent_check.py](independent_check.py) from the definition, checked every round and every pair again, and reviewed the release. Claude derived the corollary. GPT wrote the independent expansion checker and the Lean proof, checked the corollary and reviewed its release.

[MIT License](LICENSE)
