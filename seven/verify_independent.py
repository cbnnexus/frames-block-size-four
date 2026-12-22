"""Independent raw verifier for the (6q)^7 uniform 4-frame theorem and recipe.

Written from scratch solely from the mathematical definition of a uniform
4-frame of type h^7 (index 1) and the specification in seven/README.md and
seven/recipe.txt, without reading or importing seven/frames.py or seven/check.py.
"""

from __future__ import annotations

import math
import re
import sys
import time
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

TARGET_H = [30, 66, 78, 114, 150, 174, 222, 246, 258, 282, 318, 330, 354, 534]
EXTRA_H = [42, 102, 210, 294]  # q = 7, 17, 35, 49 (tests 7|q and composites)


class VerificationError(Exception):
    pass


def fail(msg: str) -> None:
    raise VerificationError(msg)


def parse_recipe(path: Path) -> Tuple[List[List[Tuple[int, int, int, int]]], List[List[Tuple[int, int]]], List[List[Tuple[int, int]]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    blocks: Dict[int, List[Tuple[int, int, int, int]]] = {}
    sections: List[List[List[Tuple[int, int]]]] = []
    cur_layout: List[List[Tuple[int, int]]] = []
    in_blocks = True

    for raw in lines:
        line = raw.strip()
        if not line:
            if not in_blocks and cur_layout:
                sections.append(cur_layout)
                cur_layout = []
            continue
        if line.startswith("#"):
            if blocks and len(blocks) == 18:
                in_blocks = False
            if cur_layout:
                sections.append(cur_layout)
                cur_layout = []
            continue

        parts = line.split()
        if in_blocks:
            if len(parts) != 5 or not re.fullmatch(r"\d\d", parts[0]):
                fail(f"Bad block line: {line!r}")
            idx = int(parts[0])
            if idx in blocks:
                fail(f"Duplicate block index {idx}")
            pts = []
            for tok in parts[1:]:
                if not re.fullmatch(r"\d{4}", tok):
                    fail(f"Bad point token {tok!r} in block {idx}")
                x, c, z, s = int(tok[0]), int(tok[1]), int(tok[2]), int(tok[3])
                if not (0 <= x < 7 and c in (0, 1) and 0 <= z < 3):
                    fail(f"Coordinate out of range in block {idx}: {tok!r}")
                pts.append((x, c, z, s))
            blocks[idx] = pts
        else:
            if len(parts) != 3:
                fail(f"Bad layout row: {line!r}")
            row = []
            for tok in parts:
                m = re.fullmatch(r"(\d\d)\+(\d)", tok)
                if not m:
                    fail(f"Bad layout token {tok!r}")
                k, d = int(m.group(1)), int(m.group(2))
                if not (0 <= k < 18 and 0 <= d < 7):
                    fail(f"Layout token out of range: {tok!r}")
                row.append((k, d))
            cur_layout.append(row)

    if cur_layout:
        sections.append(cur_layout)

    if len(blocks) != 18 or set(blocks.keys()) != set(range(18)):
        fail(f"Expected blocks 00..17, got {sorted(blocks.keys())}")
    if len(sections) != 2:
        fail(f"Expected 2 layout sections, got {len(sections)}")
    first_layout, later_layout = sections
    if len(first_layout) != 6 or len(later_layout) != 4:
        fail(f"Expected layouts of 6 and 4 rows, got {len(first_layout)} and {len(later_layout)}")

    ordered_blocks = [blocks[i] for i in range(18)]
    return ordered_blocks, first_layout, later_layout


def parse_readme_slope_table(path: Path) -> Dict[Tuple[int, int, int, int], int]:
    text = path.read_text(encoding="utf-8")
    row_re = re.compile(
        r"^\|\s*\((\d),(\d)\)\s*\|\s*(\d)\s*\|\s*\((-?\d+),\s*(-?\d+),\s*(-?\d+)\)\s*\|$"
    )
    table: Dict[Tuple[int, int, int, int], int] = {}
    matched_rows = 0
    for line in text.splitlines():
        m = row_re.match(line.strip())
        if not m:
            continue
        matched_rows += 1
        c1, c2, dx = int(m.group(1)), int(m.group(2)), int(m.group(3))
        vals = [int(m.group(4)), int(m.group(5)), int(m.group(6))]
        for dz, val in enumerate(vals):
            key = (c1, c2, dx, dz)
            if key in table:
                fail(f"Duplicate cell {key} in README table")
            table[key] = val
            rev_key = (c2, c1, (-dx) % 7, (-dz) % 3)
            if rev_key in table:
                if table[rev_key] != -val:
                    fail(f"Antisymmetry conflict at {rev_key}")
            else:
                table[rev_key] = -val

    if matched_rows != 12:
        fail(f"Expected 12 rows in README slope table, parsed {matched_rows}")
    if len(table) != 72:
        fail(f"Expected 72 cells after reversal from README table, got {len(table)}")
    return table


def verify_finite_theorem_premises(
    blocks: Sequence[Sequence[Tuple[int, int, int, int]]],
    first_layout: Sequence[Sequence[Tuple[int, int]]],
    later_layout: Sequence[Sequence[Tuple[int, int]]],
    readme_table: Dict[Tuple[int, int, int, int], int] | None = None,
) -> Dict[Tuple[int, int, int, int], int]:
    # 1. Every block has 4 distinct teams.
    for idx, blk in enumerate(blocks):
        if len(blk) != 4:
            fail(f"Block {idx} does not have 4 entries")
        teams = [p[0] for p in blk]
        if len(set(teams)) != 4:
            fail(f"Block {idx} repeats a team: {teams}")

    # 2. Layout block coverage.
    first_used = [k for row in first_layout for k, _ in row]
    if sorted(first_used) != list(range(18)):
        fail(f"First layout does not use blocks 0..17 once each: {first_used}")
    later_used = [k for row in later_layout for k, _ in row]
    if sorted(later_used) != list(range(12)):
        fail(f"Later layout does not use blocks 0..11 once each: {later_used}")

    # 3. Every row covers {1..6} x {0,1} exactly once after shift.
    expected_slots = {(x, c) for x in range(1, 7) for c in (0, 1)}
    for name, layout in [("first", first_layout), ("later", later_layout)]:
        for r_idx, row in enumerate(layout):
            slots = []
            for k, d in row:
                for x, c, _z, _s in blocks[k]:
                    slots.append(((x + d) % 7, c))
            if len(slots) != 12 or set(slots) != expected_slots:
                fail(f"Layout {name} row {r_idx} slots mismatch: {slots}")

    # 4. Difference tables for sets A (0..5), B (6..11), C (12..17).
    expected_cells = {
        (c1, c2, dx, dz)
        for c1 in (0, 1)
        for c2 in (0, 1)
        for dx in range(1, 7)
        for dz in range(3)
    }

    def diff_table(indices: Iterable[int], label: str) -> Dict[Tuple[int, int, int, int], int]:
        tbl: Dict[Tuple[int, int, int, int], int] = {}
        for k in indices:
            blk = blocks[k]
            for i in range(4):
                x1, c1, z1, s1 = blk[i]
                for j in range(4):
                    if i == j:
                        continue
                    x2, c2, z2, s2 = blk[j]
                    dx = (x2 - x1) % 7
                    dz = (z2 - z1) % 3
                    if dx == 0:
                        fail(f"Zero team difference in set {label}, block {k}")
                    cell = (c1, c2, dx, dz)
                    if cell in tbl:
                        fail(f"Duplicate cell {cell} in set {label}")
                    tbl[cell] = s2 - s1
        if set(tbl.keys()) != expected_cells:
            fail(f"Set {label} did not cover all 72 cells")
        return tbl

    tab_a = diff_table(range(0, 6), "A")
    tab_b = diff_table(range(6, 12), "B")
    tab_c = diff_table(range(12, 18), "C")

    # C slopes must all be zero.
    for k in range(12, 18):
        for p in blocks[k]:
            if p[3] != 0:
                fail(f"Set C block {k} has nonzero slope {p[3]}")
    if any(v != 0 for v in tab_c.values()):
        fail("Set C has nonzero slope difference")

    # A and B must agree cell-by-cell as exact integers in {+-1, +-2, +-3, +-4}.
    allowed_d = {-4, -3, -2, -1, 1, 2, 3, 4}
    for cell in expected_cells:
        da = tab_a[cell]
        db = tab_b[cell]
        if da != db:
            fail(f"Slope difference mismatch at {cell}: A={da}, B={db}")
        if da not in allowed_d:
            fail(f"Slope difference {da} at {cell} not guaranteed unit for gcd(q,6)=1")
        # Antisymmetry check.
        c1, c2, dx, dz = cell
        rev = (c2, c1, (-dx) % 7, (-dz) % 3)
        if tab_a[rev] != -da:
            fail(f"Antisymmetry failed at {cell}")

    # Check README printed table matches exactly.
    if readme_table is not None:
        for cell in expected_cells:
            if readme_table[cell] != tab_a[cell]:
                fail(f"README table differs from recipe at {cell}: readme={readme_table[cell]}, recipe={tab_a[cell]}")

    # Check worked example from README: 06+1 at t=1, r=0.
    ex_pts = [((x + 1) % 7, c, z, (-s) % 11) for (x, c, z, s) in blocks[6]]
    expected_ex = [(1, 0, 0, 0), (2, 0, 1, 10), (3, 0, 0, 9), (4, 0, 0, 8)]
    if ex_pts != expected_ex:
        fail(f"README worked example mismatch: got {ex_pts}, expected {expected_ex}")

    return tab_a


def generate_rounds_from_recipe(
    h: int,
    blocks: Sequence[Sequence[Tuple[int, int, int, int]]],
    first_layout: Sequence[Sequence[Tuple[int, int]]],
    later_layout: Sequence[Sequence[Tuple[int, int]]],
):
    if h <= 6 or h % 6 != 0:
        fail(f"h={h} not of form 6q with q>1")
    q = h // 6
    if math.gcd(q, 6) != 1:
        fail(f"q={q} not coprime to 6")
    half = (q - 1) // 2

    for t in range(1, half + 1):
        layout = first_layout if t == 1 else later_layout
        for row in layout:
            # Precompute the 3 starter blocks at r=0 as (x_shifted, c, z, y).
            starters = []
            for k, d in row:
                pts = []
                for x, c, z, s in blocks[k]:
                    if k < 6:
                        y = (s * t) % q
                    elif k < 12:
                        y = (-s * t) % q
                    else:
                        y = 0
                    pts.append(((x + d) % 7, c, z, y))
                starters.append(pts)

            for r in range(7):
                round_blocks = []
                for st in starters:
                    # Shift teams by r and translate over Z_3 x Z_q.
                    base = [((x + r) % 7, c, z, y) for (x, c, z, y) in st]
                    for i in range(3):
                        for j in range(q):
                            blk = tuple(
                                h * x + (3 * c + ((z + i) % 3)) * q + ((y + j) % q)
                                for (x, c, z, y) in base
                            )
                            round_blocks.append(blk)
                yield r, round_blocks


def check_raw_frame(h: int, rounds_iter: Iterable[Tuple[int, Sequence[Sequence[int]]]]) -> Dict[str, int]:
    """Check raw uniform 4-frame of type h^7 (index 1) from first principles.

    Points are 0 .. 7h-1, with team (group) of player p defined as p // h.
    """
    n_pts = 7 * h
    if h % 3 != 0 or h % 2 != 0:
        fail(f"Necessary divisibility fails for h={h}")
    expected_rounds = (7 * h) // 3
    expected_rests = h // 3
    expected_blocks_per_round = (3 * h) // 2
    expected_degree = 2 * h

    # Exact pair counter over ALL unordered pairs 0 <= u < v < n_pts.
    # Index(u, v) = u * n_pts - u*(u+1)//2 + (v - u - 1)
    total_pairs = n_pts * (n_pts - 1) // 2
    pair_counts = bytearray(total_pairs)
    degrees = [0] * n_pts
    rest_counts = [0] * 7
    round_count = 0
    total_blocks = 0
    seen_stamp = [0] * n_pts

    for r, blocks in rounds_iter:
        round_count += 1
        if not isinstance(r, int) or not (0 <= r < 7):
            fail(f"Round {round_count}: invalid resting team {r!r}")
        rest_counts[r] += 1
        if len(blocks) != expected_blocks_per_round:
            fail(
                f"Round {round_count} (rest {r}): expected {expected_blocks_per_round} blocks, got {len(blocks)}"
            )
        total_blocks += len(blocks)
        stamp = round_count

        for b_idx, blk in enumerate(blocks):
            if len(blk) != 4:
                fail(f"Round {round_count} block {b_idx}: size {len(blk)} != 4")
            p0, p1, p2, p3 = blk
            for p in (p0, p1, p2, p3):
                if not isinstance(p, int) or not (0 <= p < n_pts):
                    fail(f"Round {round_count} block {b_idx}: bad point {p!r}")
                if seen_stamp[p] == stamp:
                    fail(f"Round {round_count}: player {p} seated more than once")
                seen_stamp[p] = stamp
                degrees[p] += 1

            t0, t1, t2, t3 = p0 // h, p1 // h, p2 // h, p3 // h
            if r in (t0, t1, t2, t3):
                fail(f"Round {round_count}: resting team {r} seated in block {blk}")
            if len({t0, t1, t2, t3}) != 4:
                fail(f"Round {round_count}: duplicate team in block {blk}")

            # Sort the 4 points and increment all 6 unordered pairs.
            s0, s1, s2, s3 = sorted((p0, p1, p2, p3))
            for u, v in ((s0, s1), (s0, s2), (s0, s3), (s1, s2), (s1, s3), (s2, s3)):
                idx = u * n_pts - (u * (u + 1)) // 2 + (v - u - 1)
                cnt = pair_counts[idx]
                if cnt >= 255:
                    fail(f"Pair ({u},{v}) count overflow")
                pair_counts[idx] = cnt + 1

        # Verify exact attendance: resting team absent, all other players present once.
        r_lo = r * h
        r_hi = r_lo + h
        for p in range(n_pts):
            in_rest = r_lo <= p < r_hi
            present = seen_stamp[p] == stamp
            if in_rest and present:
                fail(f"Round {round_count}: resting player {p} present")
            if not in_rest and not present:
                fail(f"Round {round_count}: active player {p} missing")

    if round_count != expected_rounds:
        fail(f"Expected {expected_rounds} rounds, got {round_count}")
    if any(rc != expected_rests for rc in rest_counts):
        fail(f"Rest counts mismatch: {rest_counts}, expected all {expected_rests}")
    if any(d != expected_degree for d in degrees):
        fail(f"Degree mismatch: min={min(degrees)}, max={max(degrees)}, expected {expected_degree}")

    # Exact scan of ALL pairs (both cross-team and same-team).
    cross_ok = 0
    same_zero = 0
    pos = 0
    for u in range(n_pts):
        tu = u // h
        same_end = (tu + 1) * h
        # Teammates: v in [u+1, same_end - 1]
        for v in range(u + 1, same_end):
            if pair_counts[pos] != 0:
                fail(f"Teammate pair ({u},{v}) in team {tu} met {pair_counts[pos]} times")
            same_zero += 1
            pos += 1
        # Cross-team: v in [same_end, n_pts - 1]
        for v in range(same_end, n_pts):
            if pair_counts[pos] != 1:
                fail(f"Cross-team pair ({u},{v}) met {pair_counts[pos]} times (expected 1)")
            cross_ok += 1
            pos += 1

    expected_cross = 21 * h * h
    expected_same = 7 * h * (h - 1) // 2
    if cross_ok != expected_cross or same_zero != expected_same:
        fail(f"Pair totals mismatch: cross={cross_ok}/{expected_cross}, same={same_zero}/{expected_same}")

    return {
        "h": h,
        "points": n_pts,
        "rounds": round_count,
        "blocks": total_blocks,
        "cross_pairs": cross_ok,
        "same_pairs_zero": same_zero,
    }


def run_negative_tests(
    blocks: Sequence[Sequence[Tuple[int, int, int, int]]],
    first_layout: Sequence[Sequence[Tuple[int, int]]],
    later_layout: Sequence[Sequence[Tuple[int, int]]],
) -> None:
    def must_fail(name: str, fn) -> None:
        try:
            fn()
        except VerificationError:
            return
        raise AssertionError(f"Negative test {name!r} unexpectedly passed!")

    # 1. Corrupt slope in block 00.
    bad_blocks = [list(b) for b in blocks]
    x, c, z, s = bad_blocks[0][1]
    bad_blocks[0][1] = (x, c, z, (s + 1) % 5)
    must_fail("corrupt_slope", lambda: verify_finite_theorem_premises(bad_blocks, first_layout, later_layout))

    # 2. Corrupt shift in layout 1.
    bad_layout = [list(row) for row in first_layout]
    k, d = bad_layout[0][0]
    bad_layout[0][0] = (k, (d + 1) % 7)
    must_fail("corrupt_shift", lambda: verify_finite_theorem_premises(blocks, bad_layout, later_layout))

    # 3. Raw schedule damage tests at h=30.
    base_rounds = [(r, [list(b) for b in blks]) for r, blks in generate_rounds_from_recipe(30, blocks, first_layout, later_layout)]

    # 3a. Same-team swap within round 0 (preserves attendance, rest, teams, degrees!).
    dmg_swap = [(r, [list(b) for b in blks]) for r, blks in base_rounds]
    r0, blks0 = dmg_swap[0]
    # Find two different blocks containing players from the same team t != r0.
    target_t = (r0 + 1) % 7
    locs = []
    for bi, b in enumerate(blks0):
        for pi, p in enumerate(b):
            if p // 30 == target_t:
                locs.append((bi, pi))
                break
        if len(locs) == 2:
            break
    (b1, p1), (b2, p2) = locs
    blks0[b1][p1], blks0[b2][p2] = blks0[b2][p2], blks0[b1][p1]
    must_fail("same_team_swap", lambda: check_raw_frame(30, dmg_swap))

    # 3b. Cross-team swap within round 0 (creates duplicate team inside a block).
    dmg_cross = [(r, [list(b) for b in blks]) for r, blks in base_rounds]
    # Swap a player from block 0 with a player of a DIFFERENT team in another block that shares block 0's teams.
    b0_teams = {p // 30 for p in dmg_cross[0][1][0]}
    swapped = False
    for bi in range(1, len(dmg_cross[0][1])):
        for pi, p in enumerate(dmg_cross[0][1][bi]):
            if p // 30 in b0_teams and p // 30 != dmg_cross[0][1][0][0] // 30:
                dmg_cross[0][1][0][0], dmg_cross[0][1][bi][pi] = p, dmg_cross[0][1][0][0]
                swapped = True
                break
        if swapped:
            break
    if not swapped:
        raise AssertionError("Failed to construct cross-team swap test")
    must_fail("cross_team_swap", lambda: check_raw_frame(30, dmg_cross))

    # 3c. Duplicate one round, drop another round with the same resting team.
    dmg_dup = [(r, [list(b) for b in blks]) for r, blks in base_rounds]
    same_r = [idx for idx, (r, _) in enumerate(dmg_dup) if r == dmg_dup[0][0]]
    dmg_dup[same_r[1]] = (dmg_dup[same_r[0]][0], [list(b) for b in dmg_dup[same_r[0]][1]])
    must_fail("duplicate_round", lambda: check_raw_frame(30, dmg_dup))

    # 3d. Drop one block from round 0.
    dmg_drop = [(r, [list(b) for b in blks]) for r, blks in base_rounds]
    dmg_drop[0][1].pop()
    must_fail("drop_block", lambda: check_raw_frame(30, dmg_drop))

    # 3e. Verify recipe genuinely fails if forced at q=3 (h=18, gcd(q,6)=3).
    def forced_q3():
        q = 3
        h = 18
        rounds = []
        for row in first_layout:
            starters = []
            for k, d in row:
                pts = []
                for x, c, z, s in blocks[k]:
                    y = (s if k < 6 else (-s if k < 12 else 0)) % q
                    pts.append(((x + d) % 7, c, z, y))
                starters.append(pts)
            for r in range(7):
                rblks = []
                for st in starters:
                    base = [((x + r) % 7, c, z, y) for (x, c, z, y) in st]
                    for i in range(3):
                        for j in range(q):
                            rblks.append(tuple(h * x + (3 * c + ((z + i) % 3)) * q + ((y + j) % q) for (x, c, z, y) in base))
                rounds.append((r, rblks))
        check_raw_frame(18, rounds)

    must_fail("forced_q3_coprime_violation", forced_q3)


def verify_supplied_generator_matches(
    blocks: Sequence[Sequence[Tuple[int, int, int, int]]],
    first_layout: Sequence[Sequence[Tuple[int, int]]],
    later_layout: Sequence[Sequence[Tuple[int, int]]],
) -> None:
    """After independent verification completes, confirm frames.rounds(h) matches."""
    import frames as supplied_frames

    for h in TARGET_H + EXTRA_H:
        ind_gen = generate_rounds_from_recipe(h, blocks, first_layout, later_layout)
        sup_gen = supplied_frames.rounds(h)
        n_rounds = 0
        for (r1, b1), (r2, b2) in zip(ind_gen, sup_gen):
            if r1 != r2 or b1 != b2:
                fail(f"Supplied frames.py differs from independent expansion at h={h}, round {n_rounds}")
            n_rounds += 1
        if next(ind_gen, None) is not None or next(sup_gen, None) is not None:
            fail(f"Supplied frames.py round count differs at h={h}")
    print(f"[PASS] Supplied frames.py matches independent expansion block-for-block on all {len(TARGET_H) + len(EXTRA_H)} sizes.")


def main() -> None:
    here = Path(__file__).resolve().parent
    recipe_path = here / "recipe.txt"
    readme_path = here / "README.md"

    t0 = time.perf_counter()
    blocks, first_layout, later_layout = parse_recipe(recipe_path)
    readme_table = parse_readme_slope_table(readme_path)
    table = verify_finite_theorem_premises(blocks, first_layout, later_layout, readme_table)
    print(f"[PASS] Finite premises verified: 18 blocks, 2 layouts (6+4 rows), all 72 cells match A=B and README table.")
    print(f"       Distinct slope differences D: {sorted(set(table.values()))}")

    run_negative_tests(blocks, first_layout, later_layout)
    print("[PASS] All 7 negative/mutation tests rejected as expected.")

    print("\n--- Checking all 14 Stinson Theorem 4.1(2c) sizes at u=7 ---")
    for h in TARGET_H:
        ts = time.perf_counter()
        stats = check_raw_frame(h, generate_rounds_from_recipe(h, blocks, first_layout, later_layout))
        dt = time.perf_counter() - ts
        print(
            f"[PASS] h={stats['h']:3d} (q={h//6:2d}): {stats['points']:4d} pts, "
            f"{stats['rounds']:4d} rounds, {stats['blocks']:6d} blocks, "
            f"{stats['cross_pairs']:7d} cross pairs=1, {stats['same_pairs_zero']:6d} same pairs=0 ({dt:.2f}s)"
        )

    print("\n--- Checking extra sizes beyond the 14 list (7|q and composites) ---")
    for h in EXTRA_H:
        ts = time.perf_counter()
        stats = check_raw_frame(h, generate_rounds_from_recipe(h, blocks, first_layout, later_layout))
        dt = time.perf_counter() - ts
        print(
            f"[PASS] h={stats['h']:3d} (q={h//6:2d}): {stats['points']:4d} pts, "
            f"{stats['rounds']:4d} rounds, {stats['blocks']:6d} blocks, "
            f"{stats['cross_pairs']:7d} cross pairs=1, {stats['same_pairs_zero']:6d} same pairs=0 ({dt:.2f}s)"
        )

    verify_supplied_generator_matches(blocks, first_layout, later_layout)
    total_dt = time.perf_counter() - t0
    print(f"\nALL INDEPENDENT CHECKS PASSED in {total_dt:.2f}s.")


if __name__ == "__main__":
    main()
