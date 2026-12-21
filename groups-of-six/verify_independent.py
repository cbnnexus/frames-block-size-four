#!/usr/bin/env python3
"""
Independent exact verifier for index-one uniform 4-frames of type h^u,
specifically verifying the 6^u schedules for u in {23, 27, 39, 47}.

Written from first principles directly from the combinatorial definition of
a uniform k-frame (k=4, lambda=1) and the recipe stated in CONSTRUCTION.md,
without reading or reusing any code from expand.py, check.py, or audit.py.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any


class FrameVerificationError(ValueError):
    """Raised when a candidate schedule or seed fails any frame axiom."""


def _is_exact_int(val: Any) -> bool:
    return type(val) is int


def verify_uniform_4_frame(
    rounds: Any,
    h: int,
    u: int,
    *,
    label: str = "frame",
) -> dict[str, int]:
    """
    Strictly verify that `rounds` is an index-one uniform 4-frame of type h^u
    on point set X = {0, 1, ..., h*u - 1} with groups G_t = {h*t, ..., h*t + h - 1}.
    """
    if not (_is_exact_int(h) and _is_exact_int(u)) or h <= 0 or u < 4:
        raise FrameVerificationError(f"{label}: invalid parameters h={h!r}, u={u!r}")
    if h % 3 != 0:
        raise FrameVerificationError(f"{label}: h={h} must be divisible by 3")
    if (h * (u - 1)) % 4 != 0:
        raise FrameVerificationError(
            f"{label}: h*(u-1)={h*(u-1)} must be divisible by 4"
        )

    v = h * u
    expected_rounds = (h * u) // 3
    expected_rests_per_team = h // 3
    expected_blocks_per_round = (h * (u - 1)) // 4
    expected_appearances = (h * (u - 1)) // 3

    if not isinstance(rounds, list):
        raise FrameVerificationError(f"{label}: schedule must be a list of rounds")
    if len(rounds) != expected_rounds:
        raise FrameVerificationError(
            f"{label}: expected {expected_rounds} rounds, got {len(rounds)}"
        )

    rest_counts = [0] * u
    appear_counts = [0] * v
    pair_counts = [bytearray(v) for _ in range(v)]
    seen_blocks: set[frozenset[int]] = set()
    total_blocks = 0

    for r_idx, rnd in enumerate(rounds):
        if not isinstance(rnd, dict):
            raise FrameVerificationError(f"{label}: round {r_idx} is not a dict")
        if set(rnd.keys()) != {"off", "groups"}:
            raise FrameVerificationError(
                f"{label}: round {r_idx} keys must be exact {{'off', 'groups'}}, got {set(rnd.keys())}"
            )

        off = rnd["off"]
        if not _is_exact_int(off) or not (0 <= off < u):
            raise FrameVerificationError(
                f"{label}: round {r_idx} has invalid resting team {off!r}"
            )
        rest_counts[off] += 1

        groups = rnd["groups"]
        if not isinstance(groups, list) or len(groups) != expected_blocks_per_round:
            got_len = len(groups) if isinstance(groups, list) else type(groups).__name__
            raise FrameVerificationError(
                f"{label}: round {r_idx} expected {expected_blocks_per_round} blocks, got {got_len}"
            )

        seen_in_round = bytearray(v)
        active_count = 0

        for b_idx, blk in enumerate(groups):
            if not isinstance(blk, list) or len(blk) != 4:
                raise FrameVerificationError(
                    f"{label}: round {r_idx} block {b_idx} is not a 4-element list"
                )
            for p in blk:
                if not _is_exact_int(p) or not (0 <= p < v):
                    raise FrameVerificationError(
                        f"{label}: round {r_idx} block {b_idx} has invalid point {p!r}"
                    )
                if p // h == off:
                    raise FrameVerificationError(
                        f"{label}: round {r_idx} block {b_idx} contains resting player {p} (team {off})"
                    )
                if seen_in_round[p]:
                    raise FrameVerificationError(
                        f"{label}: round {r_idx} block {b_idx} repeats player {p} in the same round"
                    )
                seen_in_round[p] = 1
                active_count += 1
                appear_counts[p] += 1

            if len(set(blk)) != 4:
                raise FrameVerificationError(
                    f"{label}: round {r_idx} block {b_idx} does not have 4 distinct points"
                )

            fblk = frozenset(blk)
            if fblk in seen_blocks:
                raise FrameVerificationError(
                    f"{label}: round {r_idx} block {b_idx} duplicates an earlier block {sorted(fblk)}"
                )
            seen_blocks.add(fblk)
            total_blocks += 1

            # Record all 6 unordered pairs in this block
            for i in range(4):
                pi = blk[i]
                ti = pi // h
                for j in range(i + 1, 4):
                    pj = blk[j]
                    tj = pj // h
                    if ti == tj:
                        raise FrameVerificationError(
                            f"{label}: round {r_idx} block {b_idx} pairs teammates {pi} and {pj} (team {ti})"
                        )
                    a, b = (pi, pj) if pi < pj else (pj, pi)
                    if pair_counts[a][b] >= 255:
                        raise FrameVerificationError(
                            f"{label}: pair ({a},{b}) multiplicity overflow"
                        )
                    pair_counts[a][b] += 1

        # Verify exact partition of X \ G_off
        if active_count != h * (u - 1):
            raise FrameVerificationError(
                f"{label}: round {r_idx} covered {active_count} active players, expected {h*(u-1)}"
            )
        for p in range(v):
            should_be_active = 0 if (p // h == off) else 1
            if seen_in_round[p] != should_be_active:
                raise FrameVerificationError(
                    f"{label}: round {r_idx} coverage mismatch at player {p} (off={off})"
                )

    # Verify resting counts
    for t in range(u):
        if rest_counts[t] != expected_rests_per_team:
            raise FrameVerificationError(
                f"{label}: team {t} rested {rest_counts[t]} times, expected {expected_rests_per_team}"
            )

    # Verify person appearance counts
    for p in range(v):
        if appear_counts[p] != expected_appearances:
            raise FrameVerificationError(
                f"{label}: player {p} appeared {appear_counts[p]} times, expected {expected_appearances}"
            )

    # Verify EVERY unordered pair (a, b), 0 <= a < b < v
    cross_pairs_checked = 0
    within_pairs_checked = 0
    for a in range(v):
        ta = a // h
        row = pair_counts[a]
        for b in range(a + 1, v):
            cnt = row[b]
            if ta == (b // h):
                if cnt != 0:
                    raise FrameVerificationError(
                        f"{label}: within-team pair ({a},{b}) on team {ta} occurred {cnt} times (must be 0)"
                    )
                within_pairs_checked += 1
            else:
                if cnt != 1:
                    raise FrameVerificationError(
                        f"{label}: cross-team pair ({a},{b}) occurred {cnt} times (must be 1)"
                    )
                cross_pairs_checked += 1

    expected_cross_pairs = (u * (u - 1) // 2) * h * h
    expected_within_pairs = u * (h * (h - 1) // 2)
    if cross_pairs_checked != expected_cross_pairs:
        raise FrameVerificationError(
            f"{label}: internal pair count mismatch ({cross_pairs_checked} vs {expected_cross_pairs})"
        )
    if within_pairs_checked != expected_within_pairs:
        raise FrameVerificationError(
            f"{label}: internal within-pair count mismatch ({within_pairs_checked} vs {expected_within_pairs})"
        )

    return {
        "h": h,
        "u": u,
        "points": v,
        "rounds": expected_rounds,
        "blocks_per_round": expected_blocks_per_round,
        "total_blocks": total_blocks,
        "cross_pairs": cross_pairs_checked,
        "within_pairs": within_pairs_checked,
        "appearances_per_player": expected_appearances,
        "rests_per_team": expected_rests_per_team,
    }


def verify_seed_conditions_and_expand(
    seed_data: Any,
    u: int,
) -> list[dict[str, Any]]:
    """
    Independently verify the algebraic seed conditions described in CONSTRUCTION.md
    and reconstruct the full schedule on {0, ..., 6u - 1} directly from the seed.
    """
    if not _is_exact_int(u) or u < 5 or u % 2 == 0:
        raise FrameVerificationError(f"seed u={u}: u must be an odd integer >= 5")
    m = (u - 1) // 2

    if not isinstance(seed_data, list) or len(seed_data) != 2 * m:
        raise FrameVerificationError(
            f"seed u={u}: expected {2*m} seed blocks, got {type(seed_data).__name__}"
        )

    # Validate each seed block entry [x, c, i]
    for idx, blk in enumerate(seed_data):
        if not isinstance(blk, list) or len(blk) != 4:
            raise FrameVerificationError(f"seed u={u}: block {idx} is not a 4-list")
        xs = set()
        for entry in blk:
            if not isinstance(entry, list) or len(entry) != 3:
                raise FrameVerificationError(
                    f"seed u={u}: block {idx} has malformed entry {entry!r}"
                )
            x, c, i = entry
            if not (_is_exact_int(x) and _is_exact_int(c) and _is_exact_int(i)):
                raise FrameVerificationError(
                    f"seed u={u}: block {idx} has non-int entry {entry!r}"
                )
            if not (1 <= x < u) or c not in (0, 1) or i not in (0, 1, 2):
                raise FrameVerificationError(
                    f"seed u={u}: block {idx} entry out of range: {entry!r}"
                )
            if x in xs:
                raise FrameVerificationError(
                    f"seed u={u}: block {idx} repeats team coordinate x={x}"
                )
            xs.add(x)

    halves = (seed_data[:m], seed_data[m:])

    # Condition 1: each half contains every (x, c) with 1 <= x <= u-1, c in {0, 1} once
    expected_xc = {(x, c) for x in range(1, u) for c in (0, 1)}
    for h_idx, half in enumerate(halves):
        seen_xc: list[tuple[int, int]] = []
        for blk in half:
            for x, c, _i in blk:
                seen_xc.append((x, c))
        if len(seen_xc) != len(expected_xc) or set(seen_xc) != expected_xc:
            raise FrameVerificationError(
                f"seed u={u}: half {h_idx} fails exact (x, c) partition condition"
            )

    # Condition 2: oriented difference tuples across all 2m seed blocks
    expected_tuples: set[tuple[int, int, int, int]] = set()
    for c in (0, 1):
        for dx in range(1, m + 1):
            for di in (0, 1, 2):
                expected_tuples.add((c, c, dx, di))
    for dx in range(1, u):
        for di in (0, 1, 2):
            expected_tuples.add((0, 1, dx, di))

    seen_tuples: list[tuple[int, int, int, int]] = []
    for blk in seed_data:
        for a in range(4):
            x1, c1, i1 = blk[a]
            for b in range(a + 1, 4):
                x2, c2, i2 = blk[b]
                if c1 == c2:
                    dx = (x2 - x1) % u
                    if 1 <= dx <= m:
                        tup = (c1, c2, dx, (i2 - i1) % 3)
                    else:
                        tup = (c2, c1, (x1 - x2) % u, (i1 - i2) % 3)
                elif c1 == 0 and c2 == 1:
                    tup = (0, 1, (x2 - x1) % u, (i2 - i1) % 3)
                else:
                    tup = (0, 1, (x1 - x2) % u, (i1 - i2) % 3)
                seen_tuples.append(tup)

    if len(seen_tuples) != 12 * m or set(seen_tuples) != expected_tuples:
        raise FrameVerificationError(
            f"seed u={u}: oriented difference tuples failed (got {len(set(seen_tuples))} distinct of {12*m})"
        )

    # Expand directly per CONSTRUCTION.md:
    # For t = 0..u-1, emit two rounds (first half, then second half).
    # For each block and j in 0, 1, 2:
    #   (x, c, i) -> 6 * ((x + t) % u) + 3 * c + ((i + j) % 3)
    rounds: list[dict[str, Any]] = []
    for t in range(u):
        for half in halves:
            groups: list[list[int]] = []
            for blk in half:
                for j in (0, 1, 2):
                    groups.append(
                        [
                            6 * ((x + t) % u) + 3 * c + ((i + j) % 3)
                            for (x, c, i) in blk
                        ]
                    )
            rounds.append({"off": t, "groups": groups})
    return rounds


def build_punctured_ag24_frame() -> list[dict[str, Any]]:
    """
    Build a known valid 4-frame of type 3^5 directly from AG(2, 4) over F_4.
    F_4 = {0, 1, 2, 3} with addition = XOR and multiplication modulo x^2 + x + 1:
      0=0, 1=1, 2=a, 3=a+1, where a^2 = a+1 (so 2*2=3, 2*3=1, 3*3=2).
    Puncturing (0, 0) turns the 5 lines through (0, 0) into 5 groups of size 3,
    and each of the 5 parallel classes (excluding the line through (0,0))
    becomes a holey parallel class of 3 blocks of size 4.
    """
    mul = [
        [0, 0, 0, 0],
        [0, 1, 2, 3],
        [0, 2, 3, 1],
        [0, 3, 1, 2],
    ]
    # 5 slopes: 0, 1, 2, 3 (finite lines y = s*x + c) and 'inf' (vertical lines x = c)
    # Assign point labels so group t consists of {3*t, 3*t+1, 3*t+2}:
    # Group s (s in 0..3): nonzero points on y = s*x, i.e., {(x, s*x) : x in {1,2,3}}
    # Group 4 (vertical): nonzero points on x = 0, i.e., {(0, y) : y in {1,2,3}}
    coord_to_id: dict[tuple[int, int], int] = {}
    for s in range(4):
        for idx, x in enumerate((1, 2, 3)):
            coord_to_id[(x, mul[s][x])] = 3 * s + idx
    for idx, y in enumerate((1, 2, 3)):
        coord_to_id[(0, y)] = 12 + idx

    rounds: list[dict[str, Any]] = []
    # Parallel classes for finite slopes s in 0..3, intercepts c in {1, 2, 3}
    for s in range(4):
        groups = []
        for c in (1, 2, 3):
            blk = [coord_to_id[(x, mul[s][x] ^ c)] for x in range(4)]
            groups.append(blk)
        rounds.append({"off": s, "groups": groups})
    # Vertical parallel class (off = 4), lines x = c for c in {1, 2, 3}
    vert_groups = []
    for c in (1, 2, 3):
        blk = [coord_to_id[(c, y)] for y in range(4)]
        vert_groups.append(blk)
    rounds.append({"off": 4, "groups": vert_groups})
    return rounds


def _expect_failure(name: str, rounds: Any, h: int, u: int) -> None:
    try:
        verify_uniform_4_frame(rounds, h, u, label=name)
    except FrameVerificationError:
        return
    raise AssertionError(f"Self-test FAILED: verifier accepted damaged schedule {name!r}")


def run_verifier_self_tests(valid_6_23: list[dict[str, Any]]) -> None:
    # 1. Positive control: punctured AG(2, 4) -> 4-frame of type 3^5
    ag24 = build_punctured_ag24_frame()
    res_3_5 = verify_uniform_4_frame(ag24, h=3, u=5, label="AG(2,4)_3^5")
    assert res_3_5["cross_pairs"] == 90 and res_3_5["total_blocks"] == 15

    # 2. Negative test: exchange two teammates across two blocks in the same round
    #    (preserves round partitions, round sizes, team rest counts, player appearances,
    #     and zero within-team pairs; ONLY breaks cross-team pair multiplicities!)
    for label, base, h, u in (("3^5", ag24, 3, 5), ("6^23", valid_6_23, 6, 23)):
        mut = copy.deepcopy(base)
        rnd0 = mut[0]
        target_team = 1 if rnd0["off"] != 1 else 2
        positions: list[tuple[int, int]] = []
        for b_i, blk in enumerate(rnd0["groups"]):
            for p_i, p in enumerate(blk):
                if p // h == target_team:
                    positions.append((b_i, p_i))
        assert len(positions) == h
        (b1, i1), (b2, i2) = positions[0], positions[1]
        assert b1 != b2
        rnd0["groups"][b1][i1], rnd0["groups"][b2][i2] = (
            rnd0["groups"][b2][i2],
            rnd0["groups"][b1][i1],
        )
        _expect_failure(f"{label}_teammate_swap_same_round", mut, h, u)

    # 3. Negative test: exchange two teammates simultaneously in two rounds (still keeps
    #    every round total, partition, rest count, and player appearance count)
    mut2 = copy.deepcopy(valid_6_23)
    for r_idx in (0, 2):
        rnd = mut2[r_idx]
        target_team = 5
        pos = [
            (bi, pi)
            for bi, blk in enumerate(rnd["groups"])
            for pi, p in enumerate(blk)
            if p // 6 == target_team
        ]
        (b1, i1), (b2, i2) = pos[0], pos[1]
        rnd["groups"][b1][i1], rnd["groups"][b2][i2] = (
            rnd["groups"][b2][i2],
            rnd["groups"][b1][i1],
        )
    _expect_failure("6^23_double_teammate_swap", mut2, 6, 23)

    # 4. Negative test: swap two players of different teams within the same round
    mut3 = copy.deepcopy(valid_6_23)
    b0 = mut3[0]["groups"][0]
    # Find another block containing no team from b0[0]
    t0 = b0[0] // 6
    b_other_idx = next(
        bi for bi, blk in enumerate(mut3[0]["groups"][1:], start=1)
        if all(p // 6 != t0 for p in blk)
    )
    b0[0], mut3[0]["groups"][b_other_idx][0] = mut3[0]["groups"][b_other_idx][0], b0[0]
    _expect_failure("6^23_cross_team_swap_same_round", mut3, 6, 23)

    # 5. Negative test: resting player inserted into round
    mut4 = copy.deepcopy(valid_6_23)
    off0 = mut4[0]["off"]
    mut4[0]["groups"][0][0] = 6 * off0
    _expect_failure("6^23_resting_player_active", mut4, 6, 23)

    # 6. Negative test: within-team pair in a block
    mut5 = copy.deepcopy(valid_6_23)
    p0 = mut5[0]["groups"][0][0]
    teammate = (p0 // 6) * 6 + ((p0 % 6 + 1) % 6)
    mut5[0]["groups"][0][1] = teammate
    _expect_failure("6^23_within_team_pair", mut5, 6, 23)

    # 7. Negative test: unbalanced resting counts (duplicate round 2 into round 0)
    mut6 = copy.deepcopy(valid_6_23)
    mut6[0] = copy.deepcopy(mut6[2])
    _expect_failure("6^23_unbalanced_rests", mut6, 6, 23)

    # 8. Negative test: missing round
    mut7 = copy.deepcopy(valid_6_23)[:-1]
    _expect_failure("6^23_missing_round", mut7, 6, 23)

    # 9. Negative test: bool disguised as int
    mut8 = copy.deepcopy(valid_6_23)
    mut8[0]["off"] = False  # type: ignore[assignment]
    _expect_failure("6^23_bool_label", mut8, 6, 23)

    # 10. Negative test: wrong block size
    mut9 = copy.deepcopy(valid_6_23)
    mut9[0]["groups"][0] = mut9[0]["groups"][0][:3]
    _expect_failure("6^23_short_block", mut9, 6, 23)


def main() -> int:
    proj_dir = Path(__file__).resolve().parent
    targets = [23, 27, 39, 47]
    rebuilt_by_u: dict[int, list[dict[str, Any]]] = {}
    total_cross_pairs = 0
    total_blocks = 0

    print("=== Independent Verification of Uniform 4-Frames of Type 6^u ===")
    for u in targets:
        seed_path = proj_dir / f"seed{u}.json"
        rounds_path = proj_dir / f"rounds{u}.json"

        seed_data = json.loads(seed_path.read_text(encoding="utf-8"))
        rebuilt = verify_seed_conditions_and_expand(seed_data, u)
        stats_rebuilt = verify_uniform_4_frame(rebuilt, h=6, u=u, label=f"rebuilt_6^{u}")

        stored = json.loads(rounds_path.read_text(encoding="utf-8"))
        stats_stored = verify_uniform_4_frame(stored, h=6, u=u, label=f"stored_6^{u}")

        exact_match = (rebuilt == stored)
        if not exact_match:
            raise FrameVerificationError(
                f"u={u}: independently reconstructed schedule does not match {rounds_path.name}"
            )

        rebuilt_by_u[u] = rebuilt
        total_cross_pairs += stats_rebuilt["cross_pairs"]
        total_blocks += stats_rebuilt["total_blocks"]
        print(
            f"[PASS] 6^{u}: rounds={stats_rebuilt['rounds']}, "
            f"blocks/round={stats_rebuilt['blocks_per_round']}, "
            f"blocks={stats_rebuilt['total_blocks']}, "
            f"cross_pairs={stats_rebuilt['cross_pairs']}, "
            f"within_pairs_0={stats_rebuilt['within_pairs']}, "
            f"seed_vs_rounds_exact_match={exact_match}"
        )

    run_verifier_self_tests(rebuilt_by_u[23])
    print("[PASS] Positive control AG(2,4) 3^5 and all 10 adversarial mutation tests passed.")
    print(
        f"SUMMARY: Verified all 4 frames (u={targets}); "
        f"total blocks={total_blocks}, total distinct cross-team pairs={total_cross_pairs}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
