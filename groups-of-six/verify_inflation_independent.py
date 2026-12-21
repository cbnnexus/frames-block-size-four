#!/usr/bin/env python3
"""
Independent from-scratch verifier for uniform 4-frames of types 6^u, 18^u,
and their explicit inflation theorem covering Stinson (2023) Theorem 4.1(2c, 2d).

Written solely from the mathematical definitions of an index-one uniform 4-frame
and a resolvable transversal design RTD(4, n), together with the specifications
in CONSTRUCTION.md and INFLATION.md, without consulting any finder scripts.
"""

from __future__ import annotations

import copy
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# 1. Exact from-definition verifier for an index-one uniform 4-frame of type h^u
# ---------------------------------------------------------------------------

def verify_uniform_4_frame(rounds: list[dict], h: int, u: int, label: str = "") -> dict:
    """
    Verify directly from the combinatorial definition that `rounds` is an
    index-one uniform 4-frame of type h^u on point set {0, ..., h*u - 1},
    where player p belongs to team p // h.
    Raises ValueError on any violation.
    """
    tag = f"[{label or f'{h}^{u}'}] "
    if not isinstance(h, int) or not isinstance(u, int) or h <= 0 or u < 5:
        raise ValueError(f"{tag}Invalid parameters h={h}, u={u}")
    if h % 3 != 0:
        raise ValueError(f"{tag}Necessary condition failed: h={h} not divisible by 3")
    if (h * (u - 1)) % 4 != 0:
        raise ValueError(f"{tag}Necessary condition failed: h(u-1)={h*(u-1)} not divisible by 4")

    n_points = h * u
    exp_rounds = (h * u) // 3
    exp_rests = h // 3
    exp_blocks_per_round = (h * (u - 1)) // 4
    exp_apps_per_person = (h * (u - 1)) // 3
    exp_cross_pairs = (h * h * u * (u - 1)) // 2
    exp_within_pairs = (u * h * (h - 1)) // 2

    if not isinstance(rounds, list):
        raise ValueError(f"{tag}rounds must be a list")
    if len(rounds) != exp_rounds:
        raise ValueError(f"{tag}Expected {exp_rounds} rounds, got {len(rounds)}")

    rest_counts = [0] * u
    app_counts = [0] * n_points
    # Flat upper/full pair counter: pair_counts[a * n_points + b] for a < b
    # Using bytearray with cap at 255 to detect duplicates cleanly and fast.
    pair_counts = bytearray(n_points * n_points)
    total_blocks = 0

    for r_idx, rnd in enumerate(rounds):
        if not isinstance(rnd, dict) or set(rnd.keys()) != {"off", "groups"}:
            raise ValueError(f"{tag}Round {r_idx}: expected keys {{'off', 'groups'}}")
        hole = rnd["off"]
        if type(hole) is not int or not (0 <= hole < u):
            raise ValueError(f"{tag}Round {r_idx}: invalid hole {hole!r}")
        rest_counts[hole] += 1

        groups = rnd["groups"]
        if not isinstance(groups, list) or len(groups) != exp_blocks_per_round:
            raise ValueError(
                f"{tag}Round {r_idx}: expected {exp_blocks_per_round} blocks, got "
                f"{len(groups) if isinstance(groups, list) else type(groups)}"
            )

        seen_in_round = bytearray(n_points)
        hole_lo = hole * h
        hole_hi = hole_lo + h

        for b_idx, blk in enumerate(groups):
            if not isinstance(blk, (list, tuple)) or len(blk) != 4:
                raise ValueError(f"{tag}Round {r_idx} block {b_idx}: must have length 4")
            p0, p1, p2, p3 = blk
            for p in (p0, p1, p2, p3):
                if type(p) is not int or not (0 <= p < n_points):
                    raise ValueError(f"{tag}Round {r_idx} block {b_idx}: invalid point {p!r}")
                if hole_lo <= p < hole_hi:
                    raise ValueError(f"{tag}Round {r_idx} block {b_idx}: resting-team player {p} played")
                if seen_in_round[p]:
                    raise ValueError(f"{tag}Round {r_idx}: player {p} appears more than once in round")
                seen_in_round[p] = 1
                app_counts[p] += 1

            # Check distinctness and within-team exclusion on all 6 pairs
            # Sort the 4 points so a < b automatically
            pts = sorted((p0, p1, p2, p3))
            if pts[0] == pts[1] or pts[1] == pts[2] or pts[2] == pts[3]:
                raise ValueError(f"{tag}Round {r_idx} block {b_idx}: repeated player in {blk}")

            t0, t1, t2, t3 = pts[0] // h, pts[1] // h, pts[2] // h, pts[3] // h
            if t0 == t1 or t1 == t2 or t2 == t3:
                raise ValueError(
                    f"{tag}Round {r_idx} block {b_idx}: teammates met in {pts} (teams {(t0,t1,t2,t3)})"
                )

            # Record all 6 unordered pairs (pts[i] < pts[j])
            a, b, c, d = pts
            for x, y in ((a, b), (a, c), (a, d), (b, c), (b, d), (c, d)):
                idx = x * n_points + y
                v = pair_counts[idx]
                if v != 0:
                    raise ValueError(
                        f"{tag}Pair ({x}, {y}) repeated (round {r_idx}, block {b_idx})"
                    )
                pair_counts[idx] = 1

            total_blocks += 1

        # Verify exact active-set partition: every non-hole player seen once, hole players 0 times
        for p in range(n_points):
            expected = 0 if hole_lo <= p < hole_hi else 1
            if seen_in_round[p] != expected:
                raise ValueError(
                    f"{tag}Round {r_idx}: active-set partition mismatch at player {p} "
                    f"(got {seen_in_round[p]}, expected {expected})"
                )

    if any(c != exp_rests for c in rest_counts):
        raise ValueError(f"{tag}Rest counts mismatch: min={min(rest_counts)}, max={max(rest_counts)}, expected={exp_rests}")
    if any(c != exp_apps_per_person for c in app_counts):
        raise ValueError(
            f"{tag}Appearance counts mismatch: min={min(app_counts)}, max={max(app_counts)}, expected={exp_apps_per_person}"
        )

    # Full exhaustive verification over all unordered pairs {x, y} with x < y
    cross_ok = 0
    within_ok = 0
    for x in range(n_points):
        tx = x // h
        row_off = x * n_points
        same_end = (tx + 1) * h
        # Within-team pairs: y in [x+1, same_end)
        for y in range(x + 1, same_end):
            if pair_counts[row_off + y] != 0:
                raise ValueError(f"{tag}Within-team pair ({x}, {y}) met {pair_counts[row_off + y]} times")
            within_ok += 1
        # Cross-team pairs: y in [same_end, n_points)
        for y in range(same_end, n_points):
            if pair_counts[row_off + y] != 1:
                raise ValueError(
                    f"{tag}Cross-team pair ({x}, {y}) met {pair_counts[row_off + y]} times (expected 1)"
                )
            cross_ok += 1

    assert cross_ok == exp_cross_pairs, (cross_ok, exp_cross_pairs)
    assert within_ok == exp_within_pairs, (within_ok, exp_within_pairs)
    assert total_blocks * 6 == exp_cross_pairs

    return {
        "h": h,
        "u": u,
        "rounds": exp_rounds,
        "blocks_per_round": exp_blocks_per_round,
        "total_blocks": total_blocks,
        "cross_pairs": cross_ok,
        "within_pairs": within_ok,
    }


# ---------------------------------------------------------------------------
# 2. Independent seed audit and expansion for size-6 and size-18 base frames
# ---------------------------------------------------------------------------

def audit_and_expand_size6(u: int) -> list[dict]:
    """Audit seedU.json against CONSTRUCTION.md and independently expand it."""
    path = BASE_DIR / f"seed{u}.json"
    seed = json.loads(path.read_text(encoding="utf-8"))
    if u % 2 != 1 or u < 5:
        raise ValueError(f"seed{u}: u must be odd >= 5")
    m = (u - 1) // 2
    if not isinstance(seed, list) or len(seed) != 2 * m:
        raise ValueError(f"seed{u}: expected {2*m} fours, got {len(seed)}")

    # Validate entry ranges and both seed identities
    all_edge_tuples: list[tuple[int, int, int, int]] = []
    for half_idx in range(2):
        sec = seed[half_idx * m : (half_idx + 1) * m]
        seen_xc: set[tuple[int, int]] = set()
        for b_idx, four in enumerate(sec):
            if not isinstance(four, list) or len(four) != 4:
                raise ValueError(f"seed{u} half {half_idx} block {b_idx}: invalid four")
            xs = set()
            for pt in four:
                if not isinstance(pt, list) or len(pt) != 3:
                    raise ValueError(f"seed{u}: invalid point {pt}")
                x, c, i = pt
                if not (type(x) is int and type(c) is int and type(i) is int):
                    raise ValueError(f"seed{u}: non-int coordinate in {pt}")
                if not (1 <= x < u and c in (0, 1) and i in (0, 1, 2)):
                    raise ValueError(f"seed{u}: out-of-range coordinate in {pt}")
                if x in xs:
                    raise ValueError(f"seed{u} half {half_idx} block {b_idx}: repeated team {x}")
                xs.add(x)
                if (x, c) in seen_xc:
                    raise ValueError(f"seed{u} half {half_idx}: repeated (x,c)={(x,c)}")
                seen_xc.add((x, c))

            for p in range(4):
                for q in range(p + 1, 4):
                    x1, c1, i1 = four[p]
                    x2, c2, i2 = four[q]
                    if c1 == c2:
                        dx = (x2 - x1) % u
                        if dx <= m:
                            tup = (c1, c2, dx, (i2 - i1) % 3)
                        else:
                            tup = (c2, c1, (x1 - x2) % u, (i1 - i2) % 3)
                    else:
                        if c1 == 0:
                            tup = (0, 1, (x2 - x1) % u, (i2 - i1) % 3)
                        else:
                            tup = (0, 1, (x1 - x2) % u, (i1 - i2) % 3)
                    all_edge_tuples.append(tup)

        expected_xc = {(x, c) for x in range(1, u) for c in (0, 1)}
        if seen_xc != expected_xc:
            raise ValueError(f"seed{u} half {half_idx}: (x,c) coverage mismatch")

    expected_edges = (
        {(c, c, dx, di) for c in (0, 1) for dx in range(1, m + 1) for di in range(3)}
        | {(0, 1, dx, di) for dx in range(1, u) for di in range(3)}
    )
    if len(all_edge_tuples) != len(expected_edges) or set(all_edge_tuples) != expected_edges:
        raise ValueError(f"seed{u}: difference identity failed")

    # Expand per CONSTRUCTION.md
    rounds: list[dict] = []
    halves = [seed[:m], seed[m:]]
    for t in range(u):
        for half in halves:
            groups = []
            for four in half:
                for j in range(3):
                    groups.append(
                        [6 * ((x + t) % u) + 3 * c + ((i + j) % 3) for x, c, i in four]
                    )
            rounds.append({"off": t, "groups": groups})
    return rounds


def audit_and_expand_size18(u: int, seed_override: list | None = None) -> list[dict]:
    """Audit wideU.json against INFLATION.md and independently expand it."""
    if seed_override is None:
        path = BASE_DIR / f"wide{u}.json"
        seed = json.loads(path.read_text(encoding="utf-8"))
    else:
        seed = seed_override

    if u % 2 != 1 or u < 5:
        raise ValueError(f"wide{u}: u must be odd >= 5")
    m = (u - 1) // 2
    if not isinstance(seed, list) or len(seed) != 6 * m:
        raise ValueError(f"wide{u}: expected {6*m} fours, got {len(seed)}")

    all_edge_tuples: list[tuple[int, int, int, int, int]] = []
    expected_xc = {(x, c) for x in range(1, u) for c in (0, 1)}

    for sec_idx in range(6):
        sec = seed[sec_idx * m : (sec_idx + 1) * m]
        seen_xc: set[tuple[int, int]] = set()
        for b_idx, four in enumerate(sec):
            if not isinstance(four, list) or len(four) != 4:
                raise ValueError(f"wide{u} section {sec_idx} block {b_idx}: invalid four")
            xs = set()
            for pt in four:
                if not isinstance(pt, list) or len(pt) != 4:
                    raise ValueError(f"wide{u}: invalid point {pt}")
                x, c, a, b = pt
                if not all(type(v) is int for v in (x, c, a, b)):
                    raise ValueError(f"wide{u}: non-int coordinate in {pt}")
                if not (1 <= x < u and c in (0, 1) and a in (0, 1, 2) and b in (0, 1, 2)):
                    raise ValueError(f"wide{u}: out-of-range coordinate in {pt}")
                if x in xs:
                    raise ValueError(f"wide{u} section {sec_idx} block {b_idx}: repeated team {x}")
                xs.add(x)
                if (x, c) in seen_xc:
                    raise ValueError(f"wide{u} section {sec_idx}: repeated (x,c)={(x,c)}")
                seen_xc.add((x, c))

            for p in range(4):
                for q in range(p + 1, 4):
                    x1, c1, a1, b1 = four[p]
                    x2, c2, a2, b2 = four[q]
                    if c1 == c2:
                        dx = (x2 - x1) % u
                        if dx <= m:
                            tup = (c1, c2, dx, (a2 - a1) % 3, (b2 - b1) % 3)
                        else:
                            tup = (c2, c1, (x1 - x2) % u, (a1 - a2) % 3, (b1 - b2) % 3)
                    else:
                        if c1 == 0:
                            tup = (0, 1, (x2 - x1) % u, (a2 - a1) % 3, (b2 - b1) % 3)
                        else:
                            tup = (0, 1, (x1 - x2) % u, (a1 - a2) % 3, (b1 - b2) % 3)
                    all_edge_tuples.append(tup)

        if seen_xc != expected_xc:
            raise ValueError(f"wide{u} section {sec_idx}: (x,c) coverage mismatch")

    expected_edges = (
        {
            (c, c, dx, da, db)
            for c in (0, 1)
            for dx in range(1, m + 1)
            for da in range(3)
            for db in range(3)
        }
        | {
            (0, 1, dx, da, db)
            for dx in range(1, u)
            for da in range(3)
            for db in range(3)
        }
    )
    assert len(expected_edges) == 36 * m
    if len(all_edge_tuples) != len(expected_edges) or set(all_edge_tuples) != expected_edges:
        counts = Counter(all_edge_tuples)
        dups = [k for k, v in counts.items() if v != 1]
        missing = expected_edges - set(all_edge_tuples)
        raise ValueError(
            f"wide{u}: edge difference identity failed (dups={len(dups)}, missing={len(missing)})"
        )

    # Expand strictly according to INFLATION.md:
    # increasing t, then section order, then seed order, then lex (i, j)
    rounds: list[dict] = []
    sections = [seed[s * m : (s + 1) * m] for s in range(6)]
    for t in range(u):
        for sec in sections:
            groups = []
            for four in sec:
                for i in range(3):
                    for j in range(3):
                        groups.append(
                            [
                                18 * ((x + t) % u) + 9 * c + 3 * ((a + i) % 3) + ((b + j) % 3)
                                for x, c, a, b in four
                            ]
                        )
            rounds.append({"off": t, "groups": groups})
    return rounds


# ---------------------------------------------------------------------------
# 3. Independent RTD(4, n) verification and inflation
# ---------------------------------------------------------------------------

def f9_add(x: int, y: int) -> int:
    ax, bx = x % 3, x // 3
    ay, by = y % 3, y // 3
    return ((ax + ay) % 3) + 3 * ((bx + by) % 3)


def f9_mul(x: int, y: int) -> int:
    # (ax + bx*i)(ay + by*i) with i^2 = -1 = 2 (mod 3)
    ax, bx = x % 3, x // 3
    ay, by = y % 3, y // 3
    re = (ax * ay - bx * by) % 3
    im = (ax * by + bx * ay) % 3
    return re + 3 * im


def verify_f9_field() -> None:
    """Exhaustively verify all field axioms for F_9 = F_3[i]/(i^2 + 1) encoded by a + 3b."""
    elems = list(range(9))
    # Verify X^2 + 1 has no root in F_3
    for a in range(3):
        if (a * a + 1) % 3 == 0:
            raise ValueError("X^2 + 1 reducible over F_3")
    # Closure, commutativity, identity
    for x in elems:
        assert f9_add(x, 0) == x and f9_mul(x, 1) == x and f9_mul(x, 0) == 0
        for y in elems:
            assert 0 <= f9_add(x, y) < 9 and 0 <= f9_mul(x, y) < 9
            assert f9_add(x, y) == f9_add(y, x)
            assert f9_mul(x, y) == f9_mul(y, x)
            for z in elems:
                assert f9_add(f9_add(x, y), z) == f9_add(x, f9_add(y, z))
                assert f9_mul(f9_mul(x, y), z) == f9_mul(x, f9_mul(y, z))
                assert f9_mul(x, f9_add(y, z)) == f9_add(f9_mul(x, y), f9_mul(x, z))
    # Additive and multiplicative inverses
    for x in elems:
        assert any(f9_add(x, y) == 0 for y in elems)
        if x != 0:
            invs = [y for y in elems if f9_mul(x, y) == 1]
            if len(invs) != 1:
                raise ValueError(f"F_9 element {x} has {len(invs)} inverses")


def build_rtd_classes(n: int, mode: str) -> list[list[tuple[int, int, int, int]]]:
    """
    Build the n parallel classes of an RTD(4, n) directly from INFLATION.md:
      - mode == 'f9': n=9, F_3[i]/(i^2+1), slopes 0=0, 1=1, -1=2, i=3.
      - mode == 'zn': gcd(n, 6) == 1, Z_n, slopes 0, 1, 2, 3.
    Returns classes[r] = list of n 4-tuples (e0, e1, e2, e3).
    """
    if mode == "f9":
        if n != 9:
            raise ValueError("f9 mode requires n=9")
        slopes = (0, 1, 2, 3)  # 0, 1, -1 (=2), i (=0 + 3*1 = 3)
        classes = []
        for r in range(9):
            cls = []
            for t in range(9):
                cls.append(tuple(f9_add(t, f9_mul(s, r)) for s in slopes))
            classes.append(cls)
        return classes
    elif mode == "zn":
        if n <= 1 or math.gcd(n, 6) != 1:
            raise ValueError(f"zn mode requires n > 1 with gcd(n, 6) = 1, got {n}")
        slopes = (0, 1, 2, 3)
        classes = []
        for r in range(n):
            cls = []
            for t in range(n):
                cls.append(tuple((t + s * r) % n for s in slopes))
            classes.append(cls)
        return classes
    else:
        raise ValueError(f"Unknown mode {mode!r}")


def verify_rtd(classes: list[list[tuple[int, int, int, int]]], n: int, label: str = "") -> None:
    """Verify directly from the definition that `classes` is an RTD(4, n)."""
    tag = f"[RTD(4,{n}) {label}] "
    if len(classes) != n:
        raise ValueError(f"{tag}Expected {n} classes, got {len(classes)}")
    pair_seen = [bytearray(n * n) for _ in range(6)]
    col_pairs = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))

    for r, cls in enumerate(classes):
        if len(cls) != n:
            raise ValueError(f"{tag}Class {r}: expected {n} blocks, got {len(cls)}")
        col_seen = [bytearray(n) for _ in range(4)]
        for b_idx, row in enumerate(cls):
            if len(row) != 4:
                raise ValueError(f"{tag}Class {r} block {b_idx}: expected length 4")
            for j, val in enumerate(row):
                if type(val) is not int or not (0 <= val < n):
                    raise ValueError(f"{tag}Class {r} block {b_idx}: bad entry {val!r}")
                if col_seen[j][val]:
                    raise ValueError(f"{tag}Class {r}: duplicate ({j}, {val})")
                col_seen[j][val] = 1
            for p_idx, (c1, c2) in enumerate(col_pairs):
                idx = row[c1] * n + row[c2]
                if pair_seen[p_idx][idx]:
                    raise ValueError(f"{tag}Pair col({c1},{c2})=({row[c1]},{row[c2]}) repeated")
                pair_seen[p_idx][idx] = 1
        for j in range(4):
            if sum(col_seen[j]) != n:
                raise ValueError(f"{tag}Class {r}: column {j} missing elements")

    for p_idx, (c1, c2) in enumerate(col_pairs):
        if sum(pair_seen[p_idx]) != n * n:
            raise ValueError(f"{tag}Columns ({c1},{c2}) missing pairs")


def inflate_once(rounds: list[dict], n: int, mode: str) -> list[dict]:
    """Apply one step of Rees-Stinson Construction 2.2 as specified in INFLATION.md."""
    classes = build_rtd_classes(n, mode)
    out_rounds: list[dict] = []
    for rnd in rounds:
        hole = rnd["off"]
        old_groups = rnd["groups"]
        for cls in classes:
            new_groups = []
            for p0, p1, p2, p3 in old_groups:
                b0, b1, b2, b3 = n * p0, n * p1, n * p2, n * p3
                for e0, e1, e2, e3 in cls:
                    new_groups.append([b0 + e0, b1 + e1, b2 + e2, b3 + e3])
            out_rounds.append({"off": hole, "groups": new_groups})
    return out_rounds


# ---------------------------------------------------------------------------
# 4. Stinson Theorem 4.1(2c, 2d) independent enumeration & overlap breakdown
# ---------------------------------------------------------------------------

# Verbatim from D. R. Stinson, "In the Frame", BICA 98 (2023), p. 81 (PDF p. 23),
# Theorem 4.1, read live on 2026-12-21.
STINSON_2C_H = [30, 66, 78, 114, 150, 174, 222, 246, 258, 282, 318, 330, 354, 534]
STINSON_2C_U = [7, 23, 27, 39, 47]
STINSON_2D_EXCL = {66, 78, 114, 150, 174, 222, 246, 258, 282, 318, 330, 354, 534}
STINSON_2D_U = [23, 27]


def factorize_recipe(h: int, u: int) -> tuple[int, int, int]:
    """
    Return (base_h, num_f9_steps, v) proving (6w)^u per INFLATION.md:
      h = base_h * (9 ** num_f9_steps) * v, with base_h in {6, 18} and gcd(v, 6) == 1.
    """
    if h % 6 != 0:
        raise ValueError(f"h={h} not divisible by 6")
    w = h // 6
    if w <= 0 or w % 2 == 0:
        raise ValueError(f"w={w} for h={h} must be positive odd")
    e = 0
    v = w
    while v % 3 == 0:
        v //= 3
        e += 1
    assert math.gcd(v, 6) == 1
    if u in (39, 47):
        if e != 0:
            raise ValueError(f"u={u} proposition requires gcd(w, 6)=1, got w={w} (e={e})")
        base_h = 6
        f9_steps = 0
    elif u in (23, 27):
        base_h = 6 if (e % 2 == 0) else 18
        f9_steps = e // 2
    else:
        raise ValueError(f"Unsupported u={u}")
    assert base_h * (9 ** f9_steps) * v == h
    return base_h, f9_steps, v


def audit_stinson_enumeration() -> dict:
    # Part (2c)
    assert len(STINSON_2C_H) == 14
    for h in STINSON_2C_H:
        assert h % 12 == 6
        assert math.gcd(h // 6, 6) == 1
    pairs_2c_all = {(h, u) for h in STINSON_2C_H for u in STINSON_2C_U}
    pairs_2c_u7 = {(h, u) for (h, u) in pairs_2c_all if u == 7}
    pairs_2c_cov = {(h, u) for (h, u) in pairs_2c_all if u in (23, 27, 39, 47)}
    assert len(pairs_2c_all) == 70
    assert len(pairs_2c_u7) == 14
    assert len(pairs_2c_cov) == 56

    # Part (2d)
    assert STINSON_2D_EXCL == set(STINSON_2C_H) - {30}
    h_range_2d = [n for n in range(42, 11239) if n % 12 == 6]
    assert len(h_range_2d) == 934
    assert STINSON_2D_EXCL.issubset(set(h_range_2d))
    h_2d = [n for n in h_range_2d if n not in STINSON_2D_EXCL]
    assert len(h_2d) == 921
    pairs_2d_all = {(h, u) for h in h_2d for u in STINSON_2D_U}
    assert len(pairs_2d_all) == 1842

    # Disjointness and exclusion of base sizes 6 and 18
    assert pairs_2c_all.isdisjoint(pairs_2d_all)
    covered = pairs_2c_cov | pairs_2d_all
    assert len(covered) == 1898
    assert all(h not in (6, 18) for (h, _u) in covered)

    # Check every factorization and categorize by pathway + prior-art overlap
    from_base6_only = set()
    from_base18_needed = set()
    in_frames_bs4_repo = set()  # cbnnexus/frames-block-size-four COROLLARY.md: h=18m, m>=5 odd, u in {23,27}
    div_by_30 = set()           # h = 30k => 5-GDD of type (10k)^u weighted by 3 (Forbes Thm 1.2 territory)

    max_v = 1
    max_f9 = 0
    for h, u in sorted(covered):
        base_h, f9_steps, v = factorize_recipe(h, u)
        # Verify necessary conditions for 4-frame of type h^u
        assert u >= 5 and h % 3 == 0 and (h * (u - 1)) % 4 == 0
        # Verify unit condition for Z_v when v > 1
        if v > 1:
            assert math.gcd(1, v) == 1 and math.gcd(2, v) == 1 and math.gcd(3, v) == 1
        max_v = max(max_v, v)
        max_f9 = max(max_f9, f9_steps)

        if base_h == 6:
            from_base6_only.add((h, u))
        else:
            from_base18_needed.add((h, u))

        # Overlap with cbnnexus/frames-block-size-four COROLLARY.md
        if u in (23, 27) and h % 18 == 0:
            m = h // 18
            if m >= 4 and m not in (6, 10):
                in_frames_bs4_repo.add((h, u))

        if h % 30 == 0:
            div_by_30.add((h, u))

    # Critical check: every pair NOT in cbnnexus/frames-block-size-four comes from base 6 alone!
    not_in_frames_bs4 = covered - in_frames_bs4_repo
    assert not_in_frames_bs4.issubset(from_base6_only), (
        "Unexpected pair outside frames-block-size-four needing base 18: "
        f"{not_in_frames_bs4 - from_base6_only}"
    )

    return {
        "2c_total": len(pairs_2c_all),
        "2c_covered": len(pairs_2c_cov),
        "2c_u7_excluded": len(pairs_2c_u7),
        "2d_total_and_covered": len(pairs_2d_all),
        "total_covered": len(covered),
        "base6_only_count": len(from_base6_only),
        "base18_pathway_count": len(from_base18_needed),
        "overlap_frames_bs4_repo": len(in_frames_bs4_repo),
        "new_beyond_frames_bs4_repo": len(not_in_frames_bs4),
        "multiples_of_30_in_covered": len(div_by_30),
        "multiples_of_30_in_2c_covered": sum(1 for h, _ in pairs_2c_cov if h % 30 == 0),
        "multiples_of_30_in_2d": sum(1 for h, _ in pairs_2d_all if h % 30 == 0),
        "multiples_of_30_in_new_beyond_frames_bs4": sum(1 for h, _ in not_in_frames_bs4 if h % 30 == 0),
        "max_v": max_v,
        "max_f9_steps": max_f9,
    }


# ---------------------------------------------------------------------------
# 5. Adversarial mutation suite (must reject every broken input!)
# ---------------------------------------------------------------------------

def run_adversarial_tests(rounds18_23: list[dict], rounds54_23: list[dict]) -> int:
    tests_passed = 0

    def must_reject(name: str, fn):
        nonlocal tests_passed
        try:
            fn()
        except ValueError:
            tests_passed += 1
            return
        raise AssertionError(f"Adversarial test FAILED to reject: {name}")

    # 1. Corrupt wide23.json: change one coordinate b by +1 mod 3
    w23 = json.loads((BASE_DIR / "wide23.json").read_text(encoding="utf-8"))
    bad_w1 = copy.deepcopy(w23)
    bad_w1[0][1][3] = (bad_w1[0][1][3] + 1) % 3
    must_reject("wide23 coordinate tweak", lambda: audit_and_expand_size18(23, bad_w1))

    # 2. Corrupt wide23.json: repeat a team in a block
    bad_w2 = copy.deepcopy(w23)
    bad_w2[0][1][0] = bad_w2[0][0][0]
    must_reject("wide23 repeated team in block", lambda: audit_and_expand_size18(23, bad_w2))

    # 3. Corrupt wide23.json: swap two points across sections (keeps overall edges if done carefully, breaks section partition)
    bad_w3 = copy.deepcopy(w23)
    bad_w3[0][0], bad_w3[11][0] = bad_w3[11][0], bad_w3[0][0]
    must_reject("wide23 cross-section point swap", lambda: audit_and_expand_size18(23, bad_w3))

    # 4. Corrupt RTD: non-unit slope difference (Z_6 with slopes 0,1,2,3)
    bad_rtd_z6 = [
        [tuple((t + s * r) % 6 for s in (0, 1, 2, 3)) for t in range(6)]
        for r in range(6)
    ]
    must_reject("RTD(4,6) modular slopes (non-unit)", lambda: verify_rtd(bad_rtd_z6, 6, "bad_z6"))

    # 5. Corrupt RTD: Z_9 modular slopes (3 not unit mod 9!)
    bad_rtd_z9 = [
        [tuple((t + s * r) % 9 for s in (0, 1, 2, 3)) for t in range(9)]
        for r in range(9)
    ]
    must_reject("RTD(4,9) Z_9 modular slopes (3 non-unit)", lambda: verify_rtd(bad_rtd_z9, 9, "bad_z9"))

    # 6. Corrupt RTD(4,9) F_9: swap two entries in one class
    good_f9 = build_rtd_classes(9, "f9")
    bad_f9 = [list(cls) for cls in good_f9]
    a0, a1, a2, a3 = bad_f9[0][0]
    b0, b1, b2, b3 = bad_f9[0][1]
    bad_f9[0][0] = (a0, a1, a2, b3)
    bad_f9[0][1] = (b0, b1, b2, a3)
    must_reject("RTD(4,9) F_9 single-class entry swap", lambda: verify_rtd(bad_f9, 9, "bad_f9_swap"))

    # 7. Corrupt 18^23 schedule: swap two teammates in the same round (preserves ALL round totals, partitions, rests, appearances!)
    bad_18 = copy.deepcopy(rounds18_23)
    r0_groups = bad_18[0]["groups"]
    # Find two blocks in round 0 containing different players from team 1 (players 18..35)
    loc = []
    for bi, g in enumerate(r0_groups):
        for pi, p in enumerate(g):
            if p // 18 == 1:
                loc.append((bi, pi))
                break
        if len(loc) == 2:
            break
    (b1, i1), (b2, i2) = loc
    r0_groups[b1][i1], r0_groups[b2][i2] = r0_groups[b2][i2], r0_groups[b1][i1]
    must_reject("18^23 same-round teammate swap", lambda: verify_uniform_4_frame(bad_18, 18, 23, "bad18_swap"))

    # 8. Corrupt 18^23 schedule: swap two blocks between two rounds sharing hole 0 (preserves ALL pairs, rests, appearances, block sizes — breaks round partitions!)
    bad_18_b = copy.deepcopy(rounds18_23)
    assert bad_18_b[0]["off"] == 0 and bad_18_b[1]["off"] == 0
    bad_18_b[0]["groups"][0], bad_18_b[1]["groups"][0] = bad_18_b[1]["groups"][0], bad_18_b[0]["groups"][0]
    must_reject("18^23 same-hole cross-round block swap", lambda: verify_uniform_4_frame(bad_18_b, 18, 23, "bad18_b"))

    # 9. Corrupt 54^23 inflated schedule: same-round teammate swap (preserves all totals and partitions!)
    bad_54 = copy.deepcopy(rounds54_23)
    r0_g54 = bad_54[0]["groups"]
    loc54 = []
    for bi, g in enumerate(r0_g54):
        for pi, p in enumerate(g):
            if p // 54 == 1:
                loc54.append((bi, pi))
                break
        if len(loc54) == 2:
            break
    (b1, i1), (b2, i2) = loc54
    r0_g54[b1][i1], r0_g54[b2][i2] = r0_g54[b2][i2], r0_g54[b1][i1]
    must_reject("54^23 same-round teammate swap", lambda: verify_uniform_4_frame(bad_54, 54, 23, "bad54_swap"))

    # 10. Corrupt 54^23 inflated schedule: drop one round
    bad_54_drop = rounds54_23[:-1]
    must_reject("54^23 missing round", lambda: verify_uniform_4_frame(bad_54_drop, 54, 23, "bad54_drop"))

    # 11. Corrupt 54^23 inflated schedule: duplicate a round replacing another with same hole
    bad_54_dup = copy.deepcopy(rounds54_23)
    assert bad_54_dup[0]["off"] == bad_54_dup[1]["off"]
    bad_54_dup[1] = copy.deepcopy(bad_54_dup[0])
    must_reject("54^23 duplicated round", lambda: verify_uniform_4_frame(bad_54_dup, 54, 23, "bad54_dup"))

    return tests_passed


# ---------------------------------------------------------------------------
# 6. Main driver
# ---------------------------------------------------------------------------

def main() -> None:
    t0 = time.perf_counter()
    print("=== Independent Verification of Record #88 (Inflation Theorem & Size-18 Seeds) ===\n")

    # Step A: Re-verify all four size-6 base frames from seeds & compare to saved rounds
    print("[1] Re-verifying four size-6 base frames (6^23, 6^27, 6^39, 6^47) from seeds...")
    base6: dict[int, list[dict]] = {}
    for u in (23, 27, 39, 47):
        rounds = audit_and_expand_size6(u)
        saved_path = BASE_DIR / f"rounds{u}.json"
        if saved_path.exists():
            saved = json.loads(saved_path.read_text(encoding="utf-8"))
            if rounds != saved:
                raise ValueError(f"rounds{u}.json does not match independent expansion of seed{u}.json")
        stats = verify_uniform_4_frame(rounds, 6, u, f"6^{u}")
        base6[u] = rounds
        print(
            f"    6^{u}: PASS (rounds={stats['rounds']}, blocks={stats['total_blocks']}, "
            f"cross_pairs={stats['cross_pairs']}, within_pairs={stats['within_pairs']}, exact match with rounds{u}.json)"
        )

    # Step B: Independently audit, expand, and verify wide23.json and wide27.json (18^23, 18^27)
    print("\n[2] Independently auditing & verifying size-18 base frames (18^23, 18^27) from wide seeds...")
    base18: dict[int, list[dict]] = {}
    for u in (23, 27):
        rounds = audit_and_expand_size18(u)
        saved_path = BASE_DIR / f"rounds18_{u}.json"
        match_note = "no saved file"
        if saved_path.exists():
            saved = json.loads(saved_path.read_text(encoding="utf-8"))
            if rounds != saved:
                raise ValueError(f"rounds18_{u}.json does not match independent expansion of wide{u}.json")
            match_note = f"exact match with rounds18_{u}.json"
        stats = verify_uniform_4_frame(rounds, 18, u, f"18^{u}")
        base18[u] = rounds
        print(
            f"    18^{u}: PASS (rounds={stats['rounds']}, blocks={stats['total_blocks']}, "
            f"cross_pairs={stats['cross_pairs']}, within_pairs={stats['within_pairs']}, {match_note})"
        )

    # Step C: Verify F_9 field axioms and local RTD(4, n) designs
    print("\n[3] Verifying F_9 field axioms and local RTD(4, n) designs...")
    verify_f9_field()
    print("    F_9 = F_3[i]/(i^2+1): PASS (all field axioms exhaustively checked)")
    verify_rtd(build_rtd_classes(9, "f9"), 9, "F_9")
    print("    RTD(4, 9) over F_9: PASS")
    zn_orders = [5, 7, 11, 13, 19, 25, 29, 35, 37, 41, 43, 47, 53, 55, 59, 89]
    for n in zn_orders:
        verify_rtd(build_rtd_classes(n, "zn"), n, f"Z_{n}")
    print(f"    RTD(4, n) over Z_n for all {len(zn_orders)} orders {zn_orders}: PASS")

    # Step D: End-to-end full schedule verification across ALL inflation pathways
    print("\n[4] Full from-definition verification of inflated schedules across all pathways...")
    inflated_cases = [
        ("30^23 (6^23 x Z_5)", base6[23], [(5, "zn")], 30, 23),
        ("30^27 (6^27 x Z_5)", base6[27], [(5, "zn")], 30, 27),
        ("30^39 (6^39 x Z_5)", base6[39], [(5, "zn")], 30, 39),
        ("30^47 (6^47 x Z_5)", base6[47], [(5, "zn")], 30, 47),
        ("42^23 (6^23 x Z_7)", base6[23], [(7, "zn")], 42, 23),
        ("54^23 (6^23 x F_9)", base6[23], [(9, "f9")], 54, 23),
        ("54^27 (6^27 x F_9)", base6[27], [(9, "f9")], 54, 27),
        ("90^23 (18^23 x Z_5)", base18[23], [(5, "zn")], 90, 23),
        ("90^27 (18^27 x Z_5)", base18[27], [(5, "zn")], 90, 27),
        ("162^23 (18^23 x F_9)", base18[23], [(9, "f9")], 162, 23),
        ("270^23 (6^23 x F_9 x Z_5)", base6[23], [(9, "f9"), (5, "zn")], 270, 23),
    ]
    saved_54_23 = None
    for name, start_rounds, steps, target_h, u in inflated_cases:
        tc = time.perf_counter()
        cur = start_rounds
        for factor, mode in steps:
            cur = inflate_once(cur, factor, mode)
        stats = verify_uniform_4_frame(cur, target_h, u, name)
        if name.startswith("54^23"):
            saved_54_23 = cur
        dt = time.perf_counter() - tc
        print(
            f"    {name}: PASS (rounds={stats['rounds']}, blocks={stats['total_blocks']:,}, "
            f"cross_pairs={stats['cross_pairs']:,}, within_pairs={stats['within_pairs']:,}, {dt:.2f}s)"
        )

    # Step E: Stinson Theorem 4.1(2c, 2d) enumeration & overlap accounting
    print("\n[5] Enumerating Stinson Theorem 4.1(2c, 2d) and checking all 1,898 factorizations...")
    enum_stats = audit_stinson_enumeration()
    for k, v in enum_stats.items():
        print(f"    {k}: {v}")

    # Step F: Adversarial mutation tests
    print("\n[6] Running adversarial mutation suite...")
    assert saved_54_23 is not None
    n_adv = run_adversarial_tests(base18[23], saved_54_23)
    print(f"    All {n_adv}/{n_adv} adversarial corruptions rejected: PASS")

    total_dt = time.perf_counter() - t0
    print(f"\nALL CHECKS PASSED in {total_dt:.2f}s.")


if __name__ == "__main__":
    main()
