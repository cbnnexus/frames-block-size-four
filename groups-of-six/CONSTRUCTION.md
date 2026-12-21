# Explicit uniform 4-frames with groups of size six

For each listed u the construction gives an index-one 4-frame of type 6^u.

| Teams | Rounds | Fours per round | Fours | Cross-team pairs |
| ---: | ---: | ---: | ---: | ---: |
| 23 | 46 | 33 | 1,518 | 9,108 |
| 27 | 54 | 39 | 2,106 | 12,636 |
| 39 | 78 | 57 | 4,446 | 26,676 |
| 47 | 94 | 69 | 6,486 | 38,916 |

## Construction

Let u belong to {23, 27, 39, 47} and m=(u-1)/2. The file seedU.json (replace U by u) lists 2m fours in order. Each player entry [x,c,i] denotes a point of Z_u x {0,1} x Z_3. The first coordinate is the team. Its six players are numbered 3c+i within it.

Split the list in half. For t=0,...,u-1, make two rounds with team t off, using the first half and then the second. For every four in that half include its three images under
(x,c,i) -> (x+t mod u,c,i+j mod 3), j=0,1,2.
Use the same j throughout a four. Encode the resulting point (y,c,k) by 6y+3c+k. The expanded lists are roundsU.json.

## Why this works

The supplied seeds satisfy two finite conditions, checked by audit.py.

1. Each half, after dropping i, contains every (x,c) with x nonzero exactly once. No four repeats x.
2. Take all six unordered edges in every seed four across both halves. For equal colors orient the edge so the second x minus the first modulo u lies in 1,...,m. For unequal colors orient from 0 to 1. Record both colors in order, that difference of team labels, and the second index minus the first modulo 3. Each possible tuple occurs once. The allowable team differences for unequal colors are 1,...,u-1.

The first property gives a partition in each round after the three shifts of i. For any desired cross-team pair orient it the same way. The second property supplies exactly one seed edge. Its first endpoint determines unique shifts t and j and the recorded differences then force the second endpoint. Hence every cross-team pair occurs once. Each team rests twice and each player appears 2(u-1) times.

There are 2m equal-color choices of color and difference and 2m unequal-color choices. Including the three index differences gives 12m types, matching the 6 edges of each of the 2m seed fours.

## Reproduction

Run these commands from the directory containing the seeds with standard Python 3.

    python expand.py 23 27 39 47
    python check.py rounds23.json rounds27.json rounds39.json rounds47.json

The direct checker counts pairs on the expanded schedules without using the construction. It also tests a punctured affine plane and corruptions including a swap of two teammates between fours. The seed properties can be checked separately by running `python audit.py 23 27 39 47`.

These are existence certificates for the stated sizes. They make no claim of priority or a general classification. The seven-team case remains outside these certificates. The comparison is with D. R. Stinson, [In the Frame](https://bica.the-ica.org/Volumes/98/Reprints/BICA2022-38-Reprint.pdf#page=23), Theorem 4.1(2a).
