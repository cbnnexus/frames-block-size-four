# Explicit Constructions of Index-One Uniform 4-Frames of Types $36^{12}$, $18^{23}$, and $18^{27}$

## 1. Definitions and Scope

An **index-one uniform $4$-frame of type $h^u$** is a triple $(V, \mathcal{H}, \mathcal{B})$ together with a partition of $\mathcal{B}$ into holey parallel classes (rounds) such that:
1. $|V| = hu$, and $\mathcal{H} = \{H_0, \dots, H_{u-1}\}$ partitions $V$ into $u$ disjoint subsets (holes/teams) of size $h$.
2. $\mathcal{B}$ is a collection of $4$-element subsets of $V$ (blocks) such that every unordered pair of distinct points from different holes lies in **exactly $1$** block, and every unordered pair from the same hole lies in **$0$** blocks.
3. $\mathcal{B}$ is partitioned into $hu/3$ holey parallel classes, where each holey parallel class $P$ misses a designated hole $H_g$ and partitions $V \setminus H_g$ into $h(u-1)/4$ pairwise disjoint $4$-blocks. Counting incidences forces each hole $H_g$ to be missed by exactly $h/3$ rounds and each point to appear in exactly $h(u-1)/3$ blocks.

We give 23 starter blocks in total. The short tables below certify that the starters both partition the active points after expansion and cover the required differences. A second check counts pairs directly in every expanded schedule. A resolvable group divisible design with full parallel classes would have all teams active in each round.

These three types appear as possible exceptions in [D. R. Stinson, *In the Frame*, Bull. Inst. Combin. Appl. 98 (2023), Theorem 4.1(1) and (2b), p. 81](https://bica.the-ica.org/Volumes/98/Reprints/BICA2022-38-Reprint.pdf#page=23). We make no priority claim or assertion about the full existence spectrum.

For context, [A. D. Forbes, *Group divisible designs with block size five*, Theorems 1.2 and 2.1](https://arxiv.org/pdf/2202.13911) gives $5$-GDDs of types $2^{35}$ and $6^{15}$. Replacing each point with three copies and each block with a $4$-frame of type $3^5$ addresses different parameters. To see how this works, delete one point from the affine plane of order four to obtain the small frame. The five lines through the deleted point give the five holes after deletion. For each original group, fix a point of that group and combine the partial classes omitting its copies over all blocks through that point. Repeat for each point. Each point outside that group occurs in exactly one such original block. This gives frames of types $6^{35}$ and $18^{15}$ respectively. The same uniform weighting of a $5$-GDD of type $g^u$ with $g$ dividing $h$ cannot give our three cases. Its block count would be $g^2 u(u-1)/20$, which is nonintegral since $5$ divides none of $h,u,u-1$ in these cases.

## 2. Construction of a $4$-Frame of Type $36^{12}$

### Theorem 1
There exists an index-one uniform $4$-frame of type $36^{12}$ ($432$ points, $12$ holes of size $36$, $144$ holey parallel classes of $99$ blocks, $14{,}256$ blocks total).

### Proof
Let $G = \mathbb{Z}_4 \times \mathbb{Z}_4 \times \mathbb{Z}_3 \times \mathbb{Z}_3 \times \mathbb{Z}_3$ (an abelian group of order $432$), writing elements as $(u_1, u_2; v_1, v_2, v_3)$ with $u_1, u_2 \in \mathbb{Z}_4$ and $v_1, v_2, v_3 \in \mathbb{Z}_3$. Define:
- **Hole subgroup:** $H = 2\mathbb{Z}_4 \times 2\mathbb{Z}_4 \times \mathbb{Z}_3 \times \mathbb{Z}_3 \times \{0\} \le G$ (order $36$, index $12$). The $12$ holes are the cosets $H + g$ indexed by $(u_1 \bmod 2,\ u_2 \bmod 2,\ v_3) \in \mathbb{Z}_2^2 \times \mathbb{Z}_3$. Notice that the three involutions of $G$, namely $(2,0;0,0,0)$, $(0,2;0,0,0)$, and $(2,2;0,0,0)$, all lie inside $H$; hence $G \setminus H$ contains no elements of order $2$, and the $396$ elements of $G \setminus H$ partition into $198$ inverse pairs $\{d, -d\}$.
- **Round-stabilizer subgroup:** $S = \{(0,0; s,0,0) : s \in \mathbb{Z}_3\} \le H$ (order $3$). The $144$ cosets of $S$ in $G$ have the explicit transversal
  $$R_{G/S} = \{(u_1, u_2; 0, v_2, v_3) : u_1, u_2 \in \mathbb{Z}_4,\ v_2, v_3 \in \mathbb{Z}_3\},$$
  and each hole coset $H + g_0$ contains exactly $|H|/|S| = 12$ elements of $R_{G/S}$.
- **Order-$3$ automorphism $\alpha \in \operatorname{Aut}(G)$:**
  $$\alpha(u_1, u_2; v_1, v_2, v_3) = (-u_2 \bmod 4,\ (u_1 - u_2) \bmod 4;\ (v_1 + v_2) \bmod 3,\ (v_2 + v_3) \bmod 3,\ v_3).$$

Let us verify the algebraic properties of $\alpha$:
1. On $\mathbb{Z}_4^2$, the matrix $A = \begin{pmatrix} 0 & -1 \\ 1 & -1 \end{pmatrix}$ satisfies $A^2 + A + I = 0 \pmod 4$, hence $A^3 = I$, and $\det(A - I) = 3 \in \mathbb{Z}_4^\times$, so the only fixed point of $A$ on $\mathbb{Z}_4^2$ is $(0,0)$. Moreover $A$ preserves $(2\mathbb{Z}_4)^2$.
2. On $\mathbb{Z}_3^3$, the matrix $B = \begin{pmatrix} 1 & 1 & 0 \\ 0 & 1 & 1 \\ 0 & 0 & 1 \end{pmatrix}$ satisfies $(B - I)^3 = 0 \pmod 3$, hence $B^3 = I$ over $\mathbb{F}_3$. Moreover $B$ preserves $\mathbb{Z}_3^2 \times \{0\}$ and fixes $S$ pointwise, with $(B - I)(v_1, v_2, v_3) = (v_2, v_3, 0) \in S \iff v_3 = 0$.
3. Therefore $\alpha$ is a group automorphism of order $3$ preserving $H$ and $S$.
4. **Free action on $S$-cosets in $G \setminus H$:** If $\alpha(x) - x \in S$, then $(A - I)(u_1, u_2) = (0,0) \implies u_1 = u_2 = 0$, and $(B - I)(v_1, v_2, v_3) \in S \implies v_3 = 0$, whence $x \in H$. Thus $\alpha$ acts freely on the $132$ cosets of $S$ in $G \setminus H$, partitioning $G \setminus H$ into $44$ $(\alpha, S)$-orbits of size $9$.
5. **Free action on inverse difference pairs in $G \setminus H$:** If $\alpha(d) = d$, then $d \in S \subset H$. If $\alpha(d) = -d$, then $d = \alpha^3(d) = -d$, so $2d = 0$, whence $d \in H$ (all involutions lie in $H$). Thus $\alpha$ acts freely on the $198$ inverse pairs $\{d, -d\} \subset G \setminus H$, partitioning $G \setminus H$ into $66$ sets of size $6$, each of the form $\{\pm \alpha^j(d) : j \in \{0,1,2\}\}$.

Now consider the following $11$ starter blocks $B_0, \dots, B_{10} \subset G \setminus H$:

| $i$ | Starter block $B_i \subset \mathbb{Z}_4^2 \times \mathbb{Z}_3^3$ |
|---:|---|
| $0$ | $\{(3,1; 1,2,0),\ (2,3; 1,0,1),\ (3,0; 1,1,1),\ (2,2; 1,1,1)\}$ |
| $1$ | $\{(2,3; 0,0,0),\ (0,1; 0,0,1),\ (3,2; 1,2,1),\ (3,1; 0,0,2)\}$ |
| $2$ | $\{(3,3; 1,1,2),\ (0,1; 2,0,2),\ (0,0; 2,0,2),\ (0,3; 2,0,0)\}$ |
| $3$ | $\{(0,1; 0,0,0),\ (1,0; 2,2,2),\ (1,3; 0,2,0),\ (2,2; 1,2,2)\}$ |
| $4$ | $\{(3,2; 0,1,0),\ (2,1; 0,1,1),\ (1,0; 1,1,1),\ (2,0; 1,0,2)\}$ |
| $5$ | $\{(1,2; 1,1,0),\ (0,1; 2,1,1),\ (0,3; 2,0,2),\ (0,1; 0,1,0)\}$ |
| $6$ | $\{(1,3; 2,2,2),\ (0,0; 1,1,1),\ (0,3; 0,1,2),\ (2,3; 1,2,1)\}$ |
| $7$ | $\{(2,3; 1,1,2),\ (0,3; 2,1,1),\ (1,1; 0,1,1),\ (1,1; 2,2,0)\}$ |
| $8$ | $\{(3,0; 2,0,2),\ (3,2; 1,0,0),\ (1,1; 0,1,0),\ (2,1; 2,2,1)\}$ |
| $9$ | $\{(1,2; 2,0,2),\ (2,0; 1,1,1),\ (2,1; 2,2,2),\ (0,1; 2,2,0)\}$ |
| $10$ | $\{(1,3; 2,2,1),\ (2,0; 1,0,1),\ (2,1; 2,0,2),\ (2,0; 0,2,2)\}$ |

Here is a short check of the two bijections used below. Use least nonnegative residues throughout. For each $p\in G\setminus H$, take the lexicographically least tuple among the three $\alpha^j(p)$ after dropping the $v_1$ coordinate. Rank the resulting distinct tuples in increasing order from 0 to 43. This identifies the point orbit, since the dropped coordinate runs over $S$. For a difference $d\in G\setminus H$, take the least of the six full tuples $\pm\alpha^j(d)$ and rank these distinct minima from 0 to 65. Each row below lists the four point ranks in the order printed above, then the six difference ranks for position pairs $12,13,14,23,24,34$.

~~~text
frame_36_12
 0   41 33 24 11   |   47  8 50 18  9 39
 1   26  3 36 40   |   37 40 41 42 11 20
 2   10  4  1 17   |   54 15  4  3 30  5
 3    2  7 32 12   |   53 45 58 23 57 56
 4   38 39  9 16   |   19 36 61 12 26 22
 5   29  6 19  5   |   28 46 21 32  1 35
 6   31  0 22 30   |   64  6 29 14 60 33
 7   34 21 18 23   |   38 49 65 48 44  0
 8   25 35 20 42   |   34 59 55 51  7 10
 9   28 15 43  8   |   62 63 25 16 52 31
10   27 13 37 14   |   27 43 17 13  2 24
~~~

The left entries after the row number give a permutation of 0 through 43 and the right entries a permutation of 0 through 65. This proves the following two conditions.

1. **Point-partition condition:** The $44$ elements $\bigcup_{i=0}^{10} B_i$ contain exactly one representative from each of the $44$ $(\alpha, S)$-orbits in $G \setminus H$. Consequently,
   $$P_0 = \bigl\{\alpha^j(B_i) + s : 0 \le i < 11,\ j \in \{0,1,2\},\ s \in S\bigr\}$$
   consists of $11 \times 3 \times 3 = 99$ pairwise disjoint $4$-blocks whose union is exactly $G \setminus H$.
2. **Difference-cover condition:** The $11 \times 6 = 66$ unordered pairs inside $B_0, \dots, B_{10}$ have differences lying in $G \setminus H$ and hitting each of the $66$ $\alpha$-orbits $\{\pm \alpha^j(d)\}$ exactly once. Equivalently, the $33 \times 12 = 396$ ordered differences $\{x - y : x, y \in \alpha^j(B_i),\ x \ne y\}$ cover $G \setminus H$ with exact multiplicity $1$.

Define the $144$ holey parallel classes to be $\{P_0 + g : g \in R_{G/S}\}$.
- For each $g \in R_{G/S}$, $P_0 + g$ partitions $(G \setminus H) + g = G \setminus (H + g)$ into $99$ disjoint $4$-blocks, so it is a holey parallel class missing the hole $H + g$.
- Each hole $H + g_0$ is missed by exactly $|H|/|S| = 12$ rounds.
- Because $R_{G/S} + S = G$ is a direct decomposition, the full multiset of blocks across all $144$ rounds is
  $$\mathcal{B} = \bigl\{\alpha^j(B_i) + x : 0 \le i < 11,\ j \in \{0,1,2\},\ x \in G\bigr\}.$$
  For any distinct $a, b \in G$, $\{a, b\}$ lies in a block $\alpha^j(B_i) + x$ if and only if $a - b = u - v$ for some distinct $u, v \in \alpha^j(B_i)$ with $x = a - u = b - v$. By (2), this occurs $0$ times if $a - b \in H$ (same hole) and **exactly $1$ time** if $a - b \in G \setminus H$ (different holes).

Hence $(G, \{H + g\}, \mathcal{B})$ is an index-one uniform $4$-frame of type $36^{12}$. $\square$

---

## 3. Unified Construction of $4$-Frames of Types $18^{23}$ and $18^{27}$

### Theorem 2
There exist index-one uniform $4$-frames of types $18^{23}$ ($414$ points, $138$ rounds of $99$ blocks, $13{,}662$ blocks) and $18^{27}$ ($486$ points, $162$ rounds of $117$ blocks, $18{,}954$ blocks).

### Proof
Let $q \in \{23, 27\}$. Since $q$ is a prime power with $q \equiv 3 \pmod 4$:
- For $q = 23$, take $\mathbb{F}_{23} = \mathbb{Z}_{23}$ and $M = \operatorname{QR}_{23} = \{1,2,3,4,6,8,9,12,13,16,18\}$ (order $11$).
- For $q = 27$, take $\mathbb{F}_{27} = \mathbb{F}_3[t]/(t^3 + 2t + 1)$, representing $c_0 + c_1 t + c_2 t^2$ as $(c_0, c_1, c_2) \in \mathbb{Z}_3^3$. The cubic has value 1 at each element of $\mathbb F_3$, so it is irreducible. Since $t^3=t-1$ and $t^9=t+1$, we have $t^{13}=t(t-1)(t+1)=-1$. Also $t^2\ne 1$, so $t = (0,1,0)$ has order $26$, and $M = \operatorname{QR}_{27} = \{t^{2k} : 0 \le k < 13\}$ (order $13$).

In both cases $|M| = (q-1)/2$ is odd and $-1 \notin M$, so $\mathbb{F}_q^* = M \sqcup (-M)$.

Take point set $V = \mathbb{F}_q \times \mathbb{Z}_3^2 \times \{0, 1\}$ of size $18q$, with the $q$ holes
$$H_a = \{a\} \times \mathbb{Z}_3^2 \times \{0, 1\}, \qquad a \in \mathbb{F}_q.$$
Let $S_0 = \{0\} \times \mathbb{Z}_3$ and $S_1 = \mathbb{Z}_3 \times \{0\}$ be two distinct order-$3$ subgroups of $\mathbb{Z}_3^2$, with complementary transversals $R_0 = \mathbb{Z}_3 \times \{0\}$ and $R_1 = \{0\} \times \mathbb{Z}_3$, so $R_r + S_r = \mathbb{Z}_3^2$ for $r \in \{0, 1\}$.

For each $r \in \{0, 1\}$, we specify $3$ starter blocks $\mathcal{B}_r = \{B_{r,0}, B_{r,1}, B_{r,2}\}$, each block a subset of $V \setminus H_0$, and define the base round missing $H_0$ by
$$P_r = \bigl\{ \{ (m a,\ h + s,\ c) : (a, h, c) \in B \} : B \in \mathcal{B}_r,\ m \in M,\ s \in S_r \bigr\},$$
which has $3 \cdot \frac{q-1}{2} \cdot 3 = \frac{9(q-1)}{2}$ blocks ($99$ for $q=23$; $117$ for $q=27$).

We then develop $P_0$ over $\mathbb{F}_q \times R_0$ and $P_1$ over $\mathbb{F}_q \times R_1$ to form the $6q$ rounds ($138$ for $q=23$; $162$ for $q=27$):
$$\mathcal{R} = \bigl\{ P_0 + (x, r_0) : x \in \mathbb{F}_q,\ r_0 \in R_0 \bigr\} \;\cup\; \bigl\{ P_1 + (x, r_1) : x \in \mathbb{F}_q,\ r_1 \in R_1 \bigr\},$$
where translation by $(x, r)$ acts by $(a, h, c) \mapsto (a + x, h + r, c)$.

#### Starter blocks for $18^{23}$ ($V = \mathbb{F}_{23} \times \mathbb{Z}_3^2 \times \{0,1\}$)
- **$\mathcal{B}_0$ (for $P_0$, stabilizer $S_0 = \{0\}\times \mathbb{Z}_3$):**
  - $B_{0,0} = \{(5,(2,1),0),\ (16,(0,1),0),\ (3,(2,1),0),\ (14,(0,0),0)\}$
  - $B_{0,1} = \{(16,(1,0),0),\ (8,(0,1),1),\ (1,(2,1),1),\ (6,(1,2),1)\}$
  - $B_{0,2} = \{(10,(1,2),0),\ (15,(2,0),1),\ (7,(1,0),1),\ (14,(0,2),1)\}$
- **$\mathcal{B}_1$ (for $P_1$, stabilizer $S_1 = \mathbb{Z}_3 \times \{0\}$):**
  - $B_{1,0} = \{(15,(1,2),0),\ (8,(0,1),0),\ (12,(0,2),1),\ (18,(0,1),1)\}$
  - $B_{1,1} = \{(13,(0,2),0),\ (22,(1,0),0),\ (7,(0,1),1),\ (19,(0,2),1)\}$
  - $B_{1,2} = \{(2,(2,0),0),\ (22,(2,1),0),\ (1,(0,0),1),\ (14,(0,0),1)\}$

#### Starter blocks for $18^{27}$ ($V = \mathbb{F}_{27} \times \mathbb{Z}_3^2 \times \{0,1\}$, $\mathbb{F}_{27} = \mathbb{F}_3[t]/(t^3 + 2t + 1)$)
Writing $c_0 c_1 c_2$ for $(c_0, c_1, c_2) = c_0 + c_1 t + c_2 t^2 \in \mathbb{F}_{27}$:
- **$\mathcal{B}_0$ (for $P_0$, stabilizer $S_0 = \{0\}\times \mathbb{Z}_3$):**
  - $B_{0,0} = \{(121,(2,2),0),\ (101,(0,2),0),\ (012,(1,0),0),\ (210,(0,1),1)\}$
  - $B_{0,1} = \{(110,(2,1),0),\ (220,(0,0),0),\ (001,(1,1),0),\ (021,(0,0),1)\}$
  - $B_{0,2} = \{(110,(1,1),1),\ (121,(1,1),1),\ (211,(2,1),1),\ (100,(2,0),1)\}$
- **$\mathcal{B}_1$ (for $P_1$, stabilizer $S_1 = \mathbb{Z}_3 \times \{0\}$):**
  - $B_{1,0} = \{(022,(0,2),0),\ (001,(0,2),0),\ (100,(1,0),1),\ (200,(1,2),1)\}$
  - $B_{1,1} = \{(202,(1,1),0),\ (101,(1,0),0),\ (111,(0,1),1),\ (001,(1,2),1)\}$
  - $B_{1,2} = \{(022,(0,1),0),\ (201,(0,0),0),\ (102,(2,0),1),\ (212,(0,1),1)\}$

#### Proof of Correctness (both $q = 23$ and $q = 27$)
Write $h=(h_0,h_1)$ and let $\epsilon(a)$ be 0 on $M$ and 1 on $-M$. In each family $r$, the point label
$$6c+3\epsilon(a)+h_r$$
identifies a point orbit under $M$ and $S_r$. All printed field entries are nonzero. Each block has distinct field entries. For a pair from different holes, orient it so that $a_1-a_2\in M$. Exactly one orientation works. With colors $c_1,c_2$ in this order, record the label
$$18c_1+9c_2+3d_0+d_1,\qquad (d_0,d_1)=h^{(1)}-h^{(2)} \pmod 3,$$
where residues lie in $\{0,1,2\}$. This label identifies an orbit of unordered pairs under translations of the field and the two ternary coordinates, and multiplication of the field coordinate by $M$. Indeed, two oriented pairs with the same label are related by a unique such map. The ratio of their nonzero field differences determines the multiplier, and aligning the first points determines both translations. The second points then agree by the label and the scaled difference.

Rows $3r+i$ correspond to $B_{r,i}$. The columns follow the same order as in Section 2. In each table, check that the left entries after the row number give 0 through 11 once in the first three rows and once in the last three, and the right entries give 0 through 35 once over all six rows.

~~~text
frame_18_23
 0    5  0  2  3   |    6  0  5  3  1  7
 1    1  6  8  7   |   14 22 20 33 35 32
 2    4 11 10  9   |   17 11 24 30 34 31
 3    5  1  8  7   |    8 12 26 19  9 29
 4    2  3 10 11   |    4 10 18 25 13 28
 5    0  4  6  9   |    2 15 21 23 16 27
frame_18_27
 0    2  3  4  9   |    6  5 23  8 20 25
 1    5  0  1  6   |    7  3 16  4  9 26
 2   10  7 11  8   |   27 33 32 30 34 28
 3    5  2  6 11   |    0 22 15 17 21 29
 4    1  3  7  8   |    2 12 11 14 10 31
 5    4  0  9 10   |    1 13 18 24 19 35
~~~

1. **Point-partition condition:** For each $r \in \{0, 1\}$, the $12$ points of $\bigcup \mathcal{B}_r$ hit each of the $12$ $(M, S_r)$-orbits in $V \setminus H_0$ (indexed by $\mathbb{F}_q^*/M \times (\mathbb{Z}_3^2 / S_r) \times \{0,1\}$) exactly once. Hence $P_r$ partitions $V \setminus H_0$ into $9(q-1)/2$ pairwise disjoint $4$-blocks, and $P_r + (x, r_r)$ partitions $V \setminus H_x$. Every hole $H_x$ is missed by $3 + 3 = 6$ rounds.
2. **Difference-cover condition:** Because $R_r + S_r = \mathbb{Z}_3^2$ for each $r \in \{0,1\}$, the full multiset of blocks across all $6q$ rounds is
   $$\mathcal{B} = \bigl\{ m B + (x, h) : B \in \mathcal{B}_0 \cup \mathcal{B}_1,\ m \in M,\ x \in \mathbb{F}_q,\ h \in \mathbb{Z}_3^2 \bigr\}.$$
   Here $m$ acts only on field coordinates. Each pair from different holes has one of the 36 labels. The tables give exactly one starter pair with that label, and the unique map above sends that pair to the prescribed pair. Its ternary translation has a unique decomposition into the transversal and stabilizer for that starter's family, so the occurrence belongs to just one round and block. Distinct field coordinates remain distinct, excluding every within-hole pair.

Hence each construction yields an index-one uniform $4$-frame of type $18^q$. $\square$

---

## 4. Reproducing the schedules

Use Python 3.10 or later in the directory containing this file and `recipes.json`. The following programs use only the standard library.

~~~sh
python orbit_tables.py
python audit_frames.py --write
~~~

The first prints the short tables and checks each permutation. It computes squares directly in the two fields. The second compares the printed starters with the JSON data, expands them, checks the schedules from the definition, tests six damaged variants per case and writes three JSON files into a new `rebuilt` directory. Use `python audit_frames.py` for a check without writing files. If the original expanded files are present alongside the programs, `python audit_frames.py --compare` also checks them directly and compares all rounds up to ordering.

Each file specifies `h`, `u` and `rounds`. Each round gives the resting team `hole` and a list of `blocks`. Person $i$ belongs to team $\lfloor i/h\rfloor$, with labels starting at zero. In Section 2, number people lexicographically by $(u_1\bmod 2,u_2\bmod 2,v_3,u_1,u_2,v_1,v_2)$. In Section 3, order by field element, color, $h_0$, then $h_1$, using lexicographic coefficient order $(c_0,c_1,c_2)$ in the extension field.

| Type | Rounds | Blocks per round | Rests per team | Appearances per person | Pairs meeting once | Pairs meeting zero times |
|---|---:|---:|---:|---:|---:|---:|
| $36^{12}$ | 144 | 99 | 12 | 132 | 85,536 | 7,560 |
| $18^{23}$ | 138 | 99 | 6 | 132 | 81,972 | 3,519 |
| $18^{27}$ | 162 | 117 | 6 | 156 | 113,724 | 4,131 |

The full check compares every round with the expected active roster and every unordered pair count with its required multiplicity. One negative test exchanges two members of the same team in distinct blocks of a round. This preserves every block's team list and every person's attendance, yet the changed pair counts cause rejection.
