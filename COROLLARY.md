# Larger teams from the two frames with teams of 18

For 23 or 27 teams, replace each person by $m$ people. A suitable local schedule turns each original group of four into $m$ rounds of $m$ groups. This gives, for example, a schedule for 23 teams of 126 people in which each team rests 42 times and each person plays 924 times.

## Corollary

Let $u \in \{23,27\}$. If there is a resolvable transversal design $\mathrm{TD}(4,m)$, then there is an index-one uniform 4-frame of type $(18m)^u$. In particular this holds for **every integer $m \ge 4$ other than 6 and 10**. We draw no conclusion here for those two multipliers. The case $m=1$ just returns the original schedule.

### The ingredient

A $\mathrm{TD}(4,m)$ consists of four sets of $m$ points and blocks taking one point from each set, with each pair from different sets together in exactly one block. A resolution partitions the blocks into $m$ classes, each covering all $4m$ points exactly once.

Adding a fifth coordinate for the class gives a $\mathrm{TD}(5,m)$. Conversely, group the blocks of a $\mathrm{TD}(5,m)$ by their fifth coordinate, then erase it. Each class covers each point in the first four sets once by the pair property with the fifth set. For $m>1$, the five columns are also equivalent to three mutually orthogonal Latin squares of order $m$. Index cells by the first two coordinates and enter the remaining three as symbols. Every pair of columns takes every ordered pair once, exactly the Latin and orthogonality conditions.

The needed existence result is stated in the proof of Lemma 2.1 of A. D. Forbes, [*Group divisible designs with block size five*](https://ajc.maths.uq.edu.au/download/87/ajc_v87_p001.pdf) ([arXiv version](https://arxiv.org/pdf/2202.13911)). A 5-GDD of type $m^5$ is precisely a $\mathrm{TD}(5,m)$, and the lemma's proof supplies it for positive $m$ outside $\{2,3,6,10\}$.

### Proof by inflation

Start with either frame of type $18^u$ in [PROOF.md](PROOF.md). Replace each person $x$ by $(x,a)$ with $0 \le a < m$, keeping all copies on the same team. Fix the order of each original block $(x_0,x_1,x_2,x_3)$.

For each original round $P$ and each class $c$ of the resolution, form one round. For every block of $P$ and every row $(a_0,a_1,a_2,a_3)$ of class $c$, use the group

$$
\bigl\{(x_0,a_0),(x_1,a_1),(x_2,a_2),(x_3,a_3)\bigr\}.
$$

* **Coverage.** The original resting team still rests. For each active person $x$, there is a unique block and position containing $x$ in $P$. Class $c$ uses each copy index exactly once in that position.
* **Pairs.** For two people on different teams there is exactly one original block containing both. At their two positions, each ordered pair of copy indices occurs in exactly one row across all classes. Thus each pair of copies meets exactly once. Each expanded group still represents four distinct teams.
* **Counts.** Each of the $6u$ rounds yields $m$ rounds of $18m(u-1)/4$ groups, each team rests $6m$ times and each person plays $6m(u-1)$ times.

This proves the corollary using the standard inflation construction.

### Explicit local schedules

When $\gcd(m,6)=1$, take all rows

$$
(i,j,i+j,i+2j),\qquad c=i+3j \pmod m.
$$

Any two of the five coordinates including $c$ determine $i,j$. With $j$ known this is immediate. Otherwise subtract the two coordinates to recover $j$, since the nonzero slope differences are units modulo $m$.

For the extra test at $m=9$, use the field $\mathbb F_3[t]/(t^2+1)$, encoding $a+bt$ by $a+3b$ for $a,b\in\{0,1,2\}$. Use rows $(i,j,i+j,i-j)$ and class $i+tj$. The slopes $0,1,-1,t$ are distinct, so the same two-coordinate argument works.

## Comparison with the survey

D. R. Stinson, [*In the Frame*, Theorem 4.1(2d), p. 81](https://bica.the-ica.org/Volumes/98/Reprints/BICA2022-38-Reprint.pdf#page=23), lists possible exceptions with $u \in \{23,27\}$, $42 \le h \le 11238$, $h \equiv 6 \pmod{12}$, excluding 13 team sizes from part (2c).

For $h=18m$ the congruence requires odd $m$. Among the guaranteed multipliers above, $m=5,7,\ldots,623$ fit the range. None hits an exclusion. This gives 310 team sizes, hence **620 listed types**. The argument does not address $h=42$ or $54$.

**124 of the 620** already follow by applying weight three directly to a 5-GDD of type $g^u$ with $g=6m$. Such a design would have $g^2u(u-1)/20$ blocks. Neither $23\cdot22$ nor $27\cdot26$ is divisible by 5, so this requires $5\mid m$. Conversely, for these 62 multiples of 5, the block count and the replication number $g(u-1)/4$ are integers and Forbes' Theorem 1.2 gives the designs. The possible exceptions $10^{27}$ and $50^{27}$ have $g$ outside this range of multiples of 30.

For the weighting step, replace each 5-GDD point by three copies and each block by a frame of type $3^5$, obtained by deleting a point from the affine plane of order four. For each original point $x$, combine the local rounds omitting its copies from all blocks containing $x$. They cover every copy outside the group of $x$ once, since each point outside that group occurs exactly once with $x$. The local frames likewise cover every required pair of copies exactly once.

The **496** other types fall outside this direct comparison. Other published constructions could cover some of them. We make no claim about priority or how many cases were previously open.

## Reproduction and limits

Run `python check_inflation.py` with Python 3.10 or later. The [program](check_inflation.py) recounts the survey intersection and checks both base schedules. For each multiplier below it checks all ten pairs of columns, builds the expanded rounds in order and checks every round, rest count, appearance and unordered pair. Person $(x,a)$ has label $mx+a$. All 24 damaged schedules were rejected, including a swap of two copies between blocks of the same round in each example.

| Type | Rounds | Groups of four | Pairs meeting once | Teammate pairs meeting zero times |
|---|---:|---:|---:|---:|
| $90^{23}$ | 690 | 341,550 | 2,049,300 | 92,115 |
| $90^{27}$ | 810 | 473,850 | 2,843,100 | 108,135 |
| $126^{23}$ | 966 | 669,438 | 4,016,628 | 181,125 |
| $126^{27}$ | 1,134 | 928,746 | 5,572,476 | 212,625 |
| $162^{23}$ | 1,242 | 1,106,622 | 6,639,732 | 299,943 |
| $162^{27}$ | 1,458 | 1,535,274 | 9,211,644 | 352,107 |
| $198^{23}$ | 1,518 | 1,653,102 | 9,918,612 | 448,569 |
| $198^{27}$ | 1,782 | 2,293,434 | 13,760,604 | 526,581 |

For one multiplier, run e.g. `python check_inflation.py 7`. The program implements only the two explicit formulas above. The general result relies on the published existence theorem.

[Inflation.lean](Inflation.lean) proves that the construction preserves the incidence conditions given a valid frame and a valid resolvable transversal design. Run `lean Inflation.lean` with Lean 4.9.0, no external libraries. The proof covers the resting team, coverage, team separation and unique pair meetings. The finite size calculations, validity of particular inputs, literature results and survey comparison are outside this formal proof.
