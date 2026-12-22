# Seven teams, one resting team and groups of four

**Theorem.** For every integer $q>1$ with $\gcd(q,6)=1$, there is an index-one uniform 4-frame of type $(6q)^7$.

This gives all fourteen sizes listed for seven teams in [Stinson, *In the Frame*, Theorem 4.1(2c), p. 81](https://bica.the-ica.org/Volumes/98/Reprints/BICA2022-38-Reprint.pdf#page=23) (also [arXiv:2210.00517](https://arxiv.org/abs/2210.00517)). For $h=6q$ the parameters are

| $h$ | 30 | 66 | 78 | 114 | 150 | 174 | 222 | 246 | 258 | 282 | 318 | 330 | 354 | 534 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $q$ | 5 | 11 | 13 | 19 | 25 | 29 | 37 | 41 | 43 | 47 | 53 | 55 | 59 | 89 |

Each round leaves out one whole team and seats every other person once. Each four contains four different teams. Every two people from different teams meet exactly once. For example, for $h=66$ there are 154 rounds of 99 fours, with 22 rests per team.

Christopher Nelson · Multitude Observatory - Multipass AI LLC · [ORCID 0009-0008-1359-2574](https://orcid.org/0009-0008-1359-2574)

The construction uses the same [18 blocks and two layouts](recipe.txt) at every size. Two sets of six blocks handle opposite nonzero parameters. A third set supplies the missing zero differences. The key is to mix this third set into the first six rounds for a resting team. It does not have to form rounds on its own.

## Recipe

Use points $(x,c,z,y)$ with team $x\in\mathbb Z_7$, colour $c\in\{0,1\}$, $z\in\mathbb Z_3$ and $y\in\mathbb Z_q$. Their numerical labels are $hx+(3c+z)q+y$, using least nonnegative residues.

In [recipe.txt](recipe.txt) the first column numbers the blocks. Each four-digit entry gives $x,c,z,s$ in order. The last digit is an integer slope. Blocks 00 through 05 form set A, 06 through 11 form B, and 12 through 17 form C.

For each $t=1,\ldots,(q-1)/2$ take one pass through a layout.

1. Use the six-row layout at $t=1$ and the four-row layout at each later $t$. Each row specifies three blocks. An entry `k+d` adds $d$ modulo 7 to every team in block $k$.
2. In A put $y=st$ modulo $q$. In B put $y=-st$ modulo $q$. In C put $y=0$. Keep $c,z$ as printed.
3. For one row and one resting team $r\in\mathbb Z_7$, add $r$ to every shifted team. Include all translates of each of the three fours by $(0,0,i,j)$ for $(i,j)\in\mathbb Z_3\times\mathbb Z_q$ in **one round**. Use every row in every pass for each $r$.

For example, the first entry `06+1` at $t=1$ and $r=0$ starts with
$(1,0,0,0),(2,0,1,-1),(3,0,0,-2),(4,0,0,-3)$, with the last coordinates read modulo $q$.

## Proof

The following finite checks on the table are independent of $q$. They can be reproduced by the function `identities` in [check.py](check.py) and independently by [verify_independent.py](verify_independent.py).

* Every block uses four distinct teams. The first layout uses each of A, B and C in full, once. The later layout uses A and B in full, once. In each row, after the indicated shifts, the twelve $(x,c)$ entries are exactly $\{1,\ldots,6\}\times\{0,1\}$.
* For each set separately, visit each block and each ordered pair of distinct entries $(x,c,z,s),(X,C,Z,S)$ in it. Write $S-s$ in cell $(c,C,X-x,Z-z)$, reducing the differences in team and third coordinate modulo 7 and 3. Each of the $2\cdot2\cdot6\cdot3=72$ cells with nonzero team difference is written exactly once per set. All cells for set C are zero. **The tables for A and B agree cell by cell as integers.**

For ease of checking, here is the common table. Each triple is in order of $Z-z=0,1,2$. Reversing an ordered pair interchanges the colours and negates both differences and the slope difference. This gives the omitted rows.

| $(c,C)$ | $X-x$ | $(S-s)$ |
|---|---:|---|
| (0,0) | 1 | (1, 1, 1) |
| (0,0) | 2 | (2, 2, 2) |
| (0,0) | 3 | (3, -3, -1) |
| (1,1) | 1 | (3, -2, 2) |
| (1,1) | 2 | (-1, -1, 4) |
| (1,1) | 3 | (1, -4, 1) |
| (0,1) | 1 | (2, 2, -1) |
| (0,1) | 2 | (-3, -3, 2) |
| (0,1) | 3 | (1, 1, -1) |
| (0,1) | 4 | (1, -1, -1) |
| (0,1) | 5 | (-2, 3, 3) |
| (0,1) | 6 | (1, -2, -2) |

The row property and translation in $z,y$ give exactly one appearance per active player and none for team $r$. Each team rests for $6+4((q-1)/2-1)=2q=h/3$ rounds, each containing $9q=3h/2$ fours. There are $14q=7h/3$ rounds in total.

Fix one of the 72 cells. Its common entry $D$ for A and B is one of $\pm1,\pm2,\pm3,\pm4$, hence a unit modulo $q$. Team shifts preserve the cell. Across passes the last-coordinate differences for this cell are $Dt$ in A and $-Dt$ in B, and once only, zero in C. Since $q$ is odd, the signed values of $t$ traverse every nonzero residue exactly once. Multiplication by $D$ permutes them, including when $q$ is composite.

Now prescribe any ordered pair of players from distinct teams. Their two colours and three coordinate differences select a unique ordered pair of entries in a unique pass and layout row by the preceding argument. There is exactly one choice of $r,i,j$ translating its first entry to the first player. Its second entry then lands on the second player. This proves the pair condition, and the distinct teams within each block exclude all teammate pairs.

At $q=1$ there is no first pass. Nothing here settles $6^7$ or claims a classification or priority.

## What follows from earlier designs

Within the infinite family $(6q)^7$ ($q>1$, $\gcd(q,6)=1$), all values outside the fourteen-element list in Stinson Theorem 4.1(2c) (for example $42^7, 102^7, 138^7, \ldots$) were already established in earlier work summarized by Stinson (2023) Theorem 4.1. Within the fourteen printed sizes, three also have a weight-three route through a 5-GDD, a design with the same pair rule using blocks of five and no round requirement.

* **150 and 330.** Take $g=50$ or $110$. With seven groups, $6g$ is divisible by 4 and $42g^2$ by 20. Neither type $g^7$ is excepted in [Forbes, *Group divisible designs with block size five*, Theorem 1.1 (Wei and Ge, 2014) and Theorem 1.2](https://arxiv.org/pdf/2202.13911#page=2). Thus the requisite 5-GDDs already follow from earlier work.
* **30.** Type $10^7$ is listed separately as a possible exception there. The earlier [explicit 210 blocks](https://github.com/cbnnexus/gdd-block-size-five/blob/main/groups-of-ten/blocks10-7.txt) on labels 0 through 69, grouped by residue modulo 7, supply this design.
* **The other eleven sizes ($66, 78, 114, 174, 222, 246, 258, 282, 318, 354, 534$).** The same weight-three route would need $g=2q$ with $q$ prime other than 5. It fails the necessary condition $20\mid42g^2$ because the factor 5 is missing. These are the eleven cases of interest for the direct construction. This arithmetic excludes only this particular route.

To see the weight-three implication, replace each point by three copies. Within each old block of five points, use the affine plane of order four with its origin removed. The five lines through the origin, minus the origin, are the five triples of copies. Keep the lines avoiding the origin. In each direction the three retained parallel lines cover exactly the four triples off the line through the origin in that direction. Two copies in distinct triples lie on exactly one retained line. For each old point, combine the local rounds missing its triple over all blocks through it. Every point outside its original group occurs in exactly one such block, so this gives a round missing exactly that enlarged group. The unique original block through any pair from distinct groups ensures the required pair count. The direct proof above uses none of these earlier designs.

## Reproduction

Run both verifiers from this directory with Python 3.9 or later and only the standard library:

```sh
python -B check.py
python -B verify_independent.py
```

- [check.py](check.py) checks the displayed slope table, the finite identities and all expanded starter differences, then streams all fourteen schedules from [frames.py](frames.py) and decodes every seat against [recipe.txt](recipe.txt). It verifies the complete pair matrix, attendance, team rests, player degrees and round sizes, and rejects two damaged tables and five damaged schedules per size (including a single-round swap of two players on the same team).
- [verify_independent.py](verify_independent.py) was written separately from the mathematical definition and `recipe.txt`/`README.md` without consulting `frames.py` or `check.py`. It independently parses `recipe.txt` and the printed slope table, checks all finite premises, rejects seven adversarial corruptions (including a same-team swap and a forced $\gcd(q,6)\ne 1$ check at $q=3$), verifies all fourteen target sizes plus four extra sizes ($h\in\{42,102,210,294\}$, covering $7\mid q$ and composite $q$) from the raw pair definition, and confirms block-for-block equality with `frames.rounds(h)`.

To use the generator from this directory, iterate over `frames.rounds(h)` after `import frames`. Each item contains the resting team and a list of fours. Only one round at a time is needed.

[SHA256SUMS.txt](SHA256SUMS.txt) lists SHA-256 checksums of every file in this directory.

## Scope, limits and credit

- **What is claimed.** For every integer $q>1$ with $\gcd(q,6)=1$, there exists an index-one uniform 4-frame of type $(6q)^7$, including all fourteen sizes listed for $u=7$ in Stinson Theorem 4.1(2c). We make no claim for $6^7$, no global classification, and no priority claim.
- **Limitations.** Only seven groups and the parameter family $(6q)^7$ ($q>1$, $\gcd(q,6)=1$) are covered; the proof requires a first pass and invertible slope differences modulo $q$, so it says nothing about $6^7$. Sizes outside the fourteen-element list were already established in earlier work, and three inside it ($30^7, 150^7, 330^7$) also follow from 5-GDDs by weight three. Eighteen concrete schedules (all fourteen targets up to $534^7$ with 5,988,276 cross pairs, plus four extra sizes) were exhaustively checked from the raw definition; the infinite family rests on the elementary finite-table and modular-arithmetic proof above (no formal Lean proof is included). Searches of arXiv, OpenAlex (including citing works of Rees-Stinson 1992, Ge 2001, Wei-Ge 2014, Forbes 2022/2023 and Stinson 2022/2023), Zenodo (including Zenodo 23780513), GitHub and web sources through 22 December 2026 found no prior construction of the eleven prime-multiple sizes, but unindexed or paywalled literature cannot be ruled out. The work has not been reviewed by other mathematicians.
- **Credit.** **Christopher Nelson** · Multitude Observatory - Multipass AI LLC · [ORCID 0009-0008-1359-2574](https://orcid.org/0009-0008-1359-2574) · support@multipassai.com. Multitude ran autonomous AI sessions for this work. GPT found the 18-block recipe and two layouts, proved the theorem, and wrote the original `README.md`, `frames.py`, and `check.py`. Gemini independently checked the finite identities, slope table, proof, all fourteen target sizes plus four extra sizes, the $10^7 \to 30^7$ weight-three overlap route, and prior art, wrote `verify_independent.py`, and reviewed and published this package.

[MIT License](../LICENSE)
