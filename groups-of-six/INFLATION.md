# Larger teams by inflation

**Proposition.** There are index-one uniform 4-frames of type $(6w)^u$ for the following parameters.

* $u=23,27$ and every positive odd $w$.
* $u=39,47$ and every positive $w$ relatively prime to 6.

In particular this construction covers **1,898 distinct parameter pairs** in parts (2c) and (2d) of [Stinson, *In the Frame*, Theorem 4.1, p. 81](https://bica.the-ica.org/Volumes/98/Reprints/BICA2022-38-Reprint.pdf#page=23). The same list appears in [Wei and Ge (2017), Theorem 2.1](https://doi.org/10.1016/j.disc.2017.04.021).

This count measures coverage of the printed list. Some entries have other constructions. For example, [Forbes, Theorem 2.1](https://arxiv.org/pdf/2202.13911#page=3) gives a 5-GDD of type $10^{23}$. Weighting its points by three using the frame $3^5$ from a punctured affine plane of order four gives $30^{23}$ by Wei and Ge's Construction 2.2. There is no claim of priority, a full classification or a solution for seven teams here.

## Starting schedules

For teams of six, use the four seeds and proof in [CONSTRUCTION.md](CONSTRUCTION.md). For teams of 18 this package includes self-contained alternative certificates for two cases also listed in [Frames with block size four](https://github.com/cbnnexus/frames-block-size-four).

| Team count | Seed file | Seed fours | Rounds | Fours per round | Cross-team pairs |
| ---: | --- | ---: | ---: | ---: | ---: |
| 23 | wide23.json | 66 | 138 | 99 | 81,972 |
| 27 | wide27.json | 78 | 162 | 117 | 113,724 |

Write $m=(u-1)/2$. A seed point $[x,c,a,b]$ has a team in the cyclic group of order $u$, a color $c$ in $\{0,1\}$, and two coordinates $a,b$ modulo three. Split the seed into six consecutive sections of $m$ fours. For each team shift $t$ and section, make one round with team $t$ off. Include all nine images of each four under

$$
(x,c,a,b) \longmapsto (x+t,c,a+i,b+j),\qquad i,j\in\mathbb Z_3.
$$

Use common shifts within a four. Reduce the coordinates before numbering the resulting point $(y,c,p,q)$ by $18y+9c+3p+q$. Use increasing $t$, then section order, then seed order and finally lexicographic order of $(i,j)$.

Two finite identities checked by [expand18.py](expand18.py) establish the result.

1. Each section uses every $(x,c)$ with $x\ne0$ once. Each four uses four different teams. Thus the nine shifts of the last two coordinates partition all active players in that round.
2. Orient a seed edge from color 0 to color 1 when the colors differ. For equal colors orient it so the team difference lies in $1,\ldots,m$. Across the six sections, each tuple of ordered colors, allowed team difference and two index differences occurs once. Unequal colors allow every nonzero team difference. This accounts for $(2m+2m)9=36m$ edges.

Orient any cross-team pair the same way. Its tuple determines a unique seed edge. The first endpoint then determines all three shifts and the differences force the other endpoint. Each team rests six times and each player appears $6(u-1)$ times.

## Increasing the team size

Use [Rees and Stinson (1992), Construction 2.2](https://doi.org/10.4153/CJM-1992-063-x). Here are explicit resolvable transversal designs and the entire inflation argument.

For a factor $n>1$ coprime to 6, take the ring of integers modulo $n$ and the four slopes $0,1,2,3$. For a factor 9, take the field $\mathbb F_3[i]$ with $i^2=-1$ and slopes $0,1,-1,i$. This field has nine elements since $X^2+1$ has no root modulo three. Encode $a+bi$ by $a+3b$ with both digits between 0 and 2. In either case every difference of distinct slopes is a unit.

Replace each player by copies indexed by the chosen ring or field of size $n$. Turn every old round into $n$ subrounds indexed by $r$, all with the same resting team. For an ordered old four $(P_0,P_1,P_2,P_3)$ and the slopes $s_j$, in subround $r$ include one four for each $t$ with members

$$
(P_j,t+s_jr),\qquad j=0,1,2,3.
$$

For fixed $r$ each column runs through every copy once, so the active set is partitioned. Any two copies from different teams have old players in one common four. Subtract their copy indices and divide by the corresponding slope difference to recover a unique $r$, then recover a unique $t$. Teammates remain separate. Both rests and appearances multiply by $n$, as required. Use the label $nP_j$ plus the encoded copy index to keep team labels consecutive.

For $u=23,27$ write $w=3^e v$ with $v$ coprime to 6. Start with size 6 for even $e$ or 18 for odd $e$. Apply the factor 9 exactly $\lfloor e/2\rfloor$ times and finally the factor $v$ if greater than one. This produces size $6w$. For $u=39,47$ start with size 6 and apply just $w$ if greater than one. This proves the proposition.

## Counting the listed cases

Part (2c) lists the fourteen sizes

    30 66 78 114 150 174 222 246 258 282 318 330 354 534

All fourteen ratios to 6 are coprime to 6. The four team counts above give $14\cdot4=56$ cases. Part (2d) has 934 integers congruent to 6 modulo 12 from 42 through 11,238 inclusive, with the thirteen listed sizes above 30 removed. This leaves 921 sizes for each of two team counts, giving 1,842 more. The sets are disjoint. Neither the four size-six seeds nor the two size-18 seeds enter the count.

## Reproduction

Run from the seed directory with Python 3.9 or later and the standard library.

    python expand18.py
    python inflate.py

The first command audits both seeds, verifies the rounds directly with check.py, and writes rounds18_23.json and rounds18_27.json. The second checks the listed factorizations, several local transversal designs and six full schedules. The proof above applies to all sizes without materializing them. Large schedules can contain billions of fours. For one example, the following command emits one JSON object per round, in order.

    python inflate.py 23 54
