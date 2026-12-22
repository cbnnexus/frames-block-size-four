"""Stream seven-team 4-frames using the accompanying recipe. Python 3.9+."""
from math import gcd
from pathlib import Path


def read_recipe(path=Path(__file__).with_name("recipe.txt")):
    rows = [line.split() for line in path.read_text(encoding="ascii").splitlines()
            if line.strip() and not line.startswith("#")]
    if len(rows) != 28:
        raise ValueError("expected 18 blocks and 10 layout rows")
    blocks = []
    for i, (index, *words) in enumerate(rows[:18]):
        if index != f"{i:02}" or len(words) != 4 or any(len(w) != 4 for w in words):
            raise ValueError(f"bad block {i}")
        blocks.append([tuple(map(int, word)) for word in words])
    layouts = [[tuple(map(int, item.split("+"))) for item in row] for row in rows[18:]]
    return blocks, layouts[:6], layouts[6:]


def starters(q, recipe):
    """Each row of three blocks gives one round before translating teams."""
    if q < 5 or gcd(q, 6) != 1:
        raise ValueError("need q >= 5 coprime to 6")
    blocks, first, later = recipe
    for t in range(1, (q+1)//2):
        for row in first if t == 1 else later:
            yield [[((x+d) % 7, c, z, (s * (t if k < 6 else -t)) % q)
                    for x, c, z, s in blocks[k]] for k, d in row]


def rounds(h, recipe=None):
    """Yield (resting team, list of fours) with point labels in range(7*h)."""
    q, rem = divmod(h, 6)
    if rem:
        raise ValueError("h must be divisible by 6")
    if recipe is None:
        recipe = read_recipe()
    for row in starters(q, recipe):
        for rest in range(7):
            fours = []
            for block in row:
                base = [(((x+rest) % 7)*h + c*3*q, z, y) for x, c, z, y in block]
                for i in range(3):
                    for j in range(q):
                        fours.append(tuple(b + ((z+i) % 3)*q + (y+j) % q
                                           for b, z, y in base))
            yield rest, fours
