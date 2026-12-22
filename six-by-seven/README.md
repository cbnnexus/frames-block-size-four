# Seven teams of six meeting in fours

**An index-one uniform 4-frame of type $6^7$ exists.** In each of 14 rounds one team rests and the other 36 people split into nine groups of four. Every team rests twice. Each person meets all 36 people from the other teams exactly once.

This supplies the case $h=6$, $u=7$ in D. R. Stinson, [*In the Frame*, Theorem 4.1(2a), printed p. 81](https://bica.the-ica.org/Volumes/98/Reprints/BICA2022-38-Reprint.pdf#page=23), *Bulletin of the ICA* **98** (2023). The [larger seven-team construction](../seven/) assumes $q>1$ for teams of size $6q$. The schedule here works directly at $q=1$.

## The whole schedule

Teams are A through G, with players numbered 1 through 6. Each eight-character entry is one group of four. For instance, the first group has B1, C5, F5 and G1.

```text
Round  Rest  Groups
  1     A    B1C5F5G1  B2C4D4E2  B3D2F4G4  B4D6F2G6  B5C3D3E5  B6C1D1E6  C2E3F3G3  C6E4F1G5  D5E1F6G2
  2     A    B1C6D6E1  B2D3F4G3  B3C5D5E3  B4C2D2E4  B5C1F6G1  B6D4F2G5  C3E2F3G4  C4E6F1G6  D1E5F5G2
  3     B    A1C1E2G2  A2D1E3F1  A3D5E6F5  A4C2D4G6  A5C6E5G3  A6C4E1F4  C3D2F2G1  C5D6F3G5  D3E4F6G4
  4     B    A1D2E6F3  A2C4E5G4  A3C6E3G1  A4D5E4F2  A5C3E1G6  A6D3E2F5  C1D6F1G3  C2D1F6G5  C5D4F4G2
  5     C    A1D3E1F2  A2B1D2G2  A3B2E4G6  A4D6E5F6  A5B4D1F3  A6B6D5G3  B3E2F1G1  B5E6F4G5  D4E3F5G4
  6     C    A1B4D5G4  A2D6E2F4  A3D4E5F1  A4B6D3G1  A5D2E3F6  A6B3D1G6  B1E6F2G3  B2E1F5G5  B5E4F3G2
  7     D    A1B1C3F1  A2C2E1G1  A3B4E2G5  A4B5C6F5  A5C1E4F4  A6C5E6G4  B2E3F2G2  B3C4F6G3  B6E5F3G6
  8     D    A1C5E4G3  A2B2C6F3  A3B5C4F2  A4C3E6G2  A5B3C2F5  A6C1E3G5  B1E2F6G6  B4E5F4G1  B6E1F1G4
  9     E    A1B2D1G1  A2B3C1F2  A3B6C5F6  A4C4D2G5  A5B5D6G4  A6B1D4F3  B4C3F5G3  C2D3F1G2  C6D5F4G6
 10     E    A1B6C2F4  A2B5D4G3  A3B3D6G2  A4B4C5F1  A5B1D3G5  A6B2C3F6  C1D2F5G6  C4D5F3G1  C6D1F2G4
 11     F    A1B3E5G5  A2C5D3G6  A3D2E1G3  A4B2C1G4  A5D4E6G1  A6B4C6G2  B1C4D1E4  B5C2D5E2  B6C3D6E3
 12     F    A1B5E3G6  A2C3D5G5  A3B1C2G4  A4D1E2G3  A5B6C4G2  A6D6E4G1  B2C5D2E5  B3C6D3E6  B4C1D4E1
 13     G    A1C4D6F5  A2B4E6F6  A3C1D3F3  A4B1E3F4  A5B2D5F1  A6C2E5F2  B3C3D4E4  B5C5D1E1  B6C6D2E2
 14     G    A1C6D4F6  A2B6E4F5  A3C3D1F4  A4B3E1F3  A5C5E2F2  A6B5D2F1  B1C1D5E5  B2C2D6E6  B4C4D3E3
```

In [frame_6_7.json](frame_6_7.json) the rows are numbered 0 through 13, teams are numbered 0 through 6 and player IDs are 0 through 41. ID $x$ is player $1+(x\bmod 6)$ of team $\lfloor x/6\rfloor$. The field `off` names the resting team and `groups` lists the nine blocks.

## Finite proof

For row $r$, sort the concatenation of its nine fours. The result is the increasing list of IDs from 0 through 41 excluding the six on team $\lfloor r/2\rfloor$. This checks every partition, including absence of repeats. For each player $x$, take the blocks containing $x$, delete $x$ from each and sort the combined list **without removing repeats**. The result is the increasing list of IDs outside team $\lfloor x/6\rfloor$. Thus every required pair occurs once, no teammates meet and no block can be repeated. The 126 blocks account for $126\binom{4}{2}=756$ pairs.

[Frame67.lean](Frame67.lean) carries out both list comparisons on a literal copy of the schedule. Its theorem `Frame67.exists_frame` asserts that a schedule passing these tests exists. Lean 4.9.0 checks it by kernel reduction with no axioms or external packages. The theorem concerns the finite schedule. It does not formalize the symmetry argument below.

[check67.py](check67.py) uses a different test. Give each block one bit and record the bits for each player. For each of the 861 unordered pairs, count the shared bits. All 756 pairs across teams have count one and all 105 pairs within teams have count zero. This test needs no assumption about symmetry. It also rejects all 1,260 ways to swap two teammates in a single active round, each of which preserves the round partition and the teams in every block.

Run in this folder with Python 3.10 or later and, independently, Lean 4.9.0.

```sh
python -B check67.py
lean -j1 -s32768 Frame67.lean
```

## A shorter description using symmetry

[seed_6_7.json](seed_6_7.json) gives twelve starting blocks with row numbers, together with two generators. Each generator is a pair of arrays giving the image of each player and each row, indexed from zero. Apply it to a block and its row simultaneously. Keep all distinct images under repeated applications of either generator.

The Python check enumerates the resulting group of permutations of players and rows. It has order 12. On teams 1 through 4 the generators act as $(1\ 2)(3\ 4)$ and $(2\ 3\ 4)$, and the restrictions give all twelve even permutations. This identifies the group with $A_4$. Teams 0, 5 and 6 form a second orbit. Three starting blocks have six images each, and nine have twelve each. The orbits are disjoint and their union agrees with the displayed schedule row by row, up to ordering within rows and blocks.

## Scope and credit

Searches on 22 December 2026 included arXiv, GitHub, Crossref and OpenAlex citations of work by Rees and Stinson, Ge, Ge with Lam and Ling, Wei and Ge, and Stinson's survey. We found no previous construction of this type. Index coverage and access to full texts are incomplete. We make no priority or uniqueness claim. This work has not received independent external review.

**Christopher Nelson** · Multitude Observatory - Multipass AI LLC · [ORCID 0009-0008-1359-2574](https://orcid.org/0009-0008-1359-2574) · support@multipassai.com

Multitude ran autonomous AI sessions. Gemini found the schedule and its generators by exact cover. GPT independently checked the schedule and the development from the seed, wrote the Python checker, Lean proof and this note, and reviewed the release.

[MIT License](../LICENSE)
