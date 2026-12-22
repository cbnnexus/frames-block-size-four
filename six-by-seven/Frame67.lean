/- A finite certificate for an index-one uniform 4-frame of type 6^7.
   Lean 4, no library imports. Each row is a partial parallel class.
   Equality after sorting compares lists with multiplicities. -/

namespace Frame67
abbrev Round := List (List Nat)
abbrev Schedule := List Round

def insertPoint (x : Nat) : List Nat → List Nat
  | [] => [x]
  | y :: ys => if x ≤ y then x :: y :: ys else y :: insertPoint x ys

def ordered (xs : List Nat) := xs.foldr insertPoint []

def concatLists {α : Type} (xs : List (List α)) := xs.foldr (· ++ ·) []

def outside (t : Nat) : List Nat :=
  (List.range 42).filter fun y => y / 6 != t

-- Two consecutive rows for each hole, numbered from zero.
def partitions : Nat → Schedule → Bool
  | _, [] => true
  | r, row :: rows =>
    row.length == 9 && row.all (fun block => block.length == 4) &&
    ordered (concatLists row) == outside (r / 2) && partitions (r+1) rows

-- For every occurrence of x, collect all its partners, retaining repeats.
def partners (rows : Schedule) (x : Nat) : List Nat :=
  concatLists ((concatLists rows).map fun block =>
    if block.contains x then block.filter (fun y => y != x) else [])

def isFrame (rows : Schedule) : Bool :=
  rows.length == 14 && partitions 0 rows &&
    (List.range 42).all (fun x => ordered (partners rows x) == outside (x / 6))

def witness : Schedule := [
  [[6, 16, 34, 36], [7, 15, 21, 25], [8, 19, 33, 39], [9, 23, 31, 41], [10, 14, 20, 28], [11, 12, 18, 29], [13, 26, 32, 38], [17, 27, 30, 40], [22, 24, 35, 37]],
  [[6, 17, 23, 24], [7, 20, 33, 38], [8, 16, 22, 26], [9, 13, 19, 27], [10, 12, 35, 36], [11, 21, 31, 40], [14, 25, 32, 39], [15, 29, 30, 41], [18, 28, 34, 37]],
  [[0, 12, 25, 37], [1, 18, 26, 30], [2, 22, 29, 34], [3, 13, 21, 41], [4, 17, 28, 38], [5, 15, 24, 33], [14, 19, 31, 36], [16, 23, 32, 40], [20, 27, 35, 39]],
  [[0, 19, 29, 32], [1, 15, 28, 39], [2, 17, 26, 36], [3, 22, 27, 31], [4, 14, 24, 41], [5, 20, 25, 34], [12, 23, 30, 38], [13, 18, 35, 40], [16, 21, 33, 37]],
  [[0, 20, 24, 31], [1, 6, 19, 37], [2, 7, 27, 41], [3, 23, 28, 35], [4, 9, 18, 32], [5, 11, 22, 38], [8, 25, 30, 36], [10, 29, 33, 40], [21, 26, 34, 39]],
  [[0, 9, 22, 39], [1, 23, 25, 33], [2, 21, 28, 30], [3, 11, 20, 36], [4, 19, 26, 35], [5, 8, 18, 41], [6, 29, 31, 38], [7, 24, 34, 40], [10, 27, 32, 37]],
  [[0, 6, 14, 30], [1, 13, 24, 36], [2, 9, 25, 40], [3, 10, 17, 34], [4, 12, 27, 33], [5, 16, 29, 39], [7, 26, 31, 37], [8, 15, 35, 38], [11, 28, 32, 41]],
  [[0, 16, 27, 38], [1, 7, 17, 32], [2, 10, 15, 31], [3, 14, 29, 37], [4, 8, 13, 34], [5, 12, 26, 40], [6, 25, 35, 41], [9, 28, 33, 36], [11, 24, 30, 39]],
  [[0, 7, 18, 36], [1, 8, 12, 31], [2, 11, 16, 35], [3, 15, 19, 40], [4, 10, 23, 39], [5, 6, 21, 32], [9, 14, 34, 38], [13, 20, 30, 37], [17, 22, 33, 41]],
  [[0, 11, 13, 33], [1, 10, 21, 38], [2, 8, 23, 37], [3, 9, 16, 30], [4, 6, 20, 40], [5, 7, 14, 35], [12, 19, 34, 41], [15, 22, 32, 36], [17, 18, 31, 39]],
  [[0, 8, 28, 40], [1, 16, 20, 41], [2, 19, 24, 38], [3, 7, 12, 39], [4, 21, 29, 36], [5, 9, 17, 37], [6, 15, 18, 27], [10, 13, 22, 25], [11, 14, 23, 26]],
  [[0, 10, 26, 41], [1, 14, 22, 40], [2, 6, 13, 39], [3, 18, 25, 38], [4, 11, 15, 37], [5, 23, 27, 36], [7, 16, 19, 28], [8, 17, 20, 29], [9, 12, 21, 24]],
  [[0, 15, 23, 34], [1, 9, 29, 35], [2, 12, 20, 32], [3, 6, 26, 33], [4, 7, 22, 30], [5, 13, 28, 31], [8, 14, 21, 27], [10, 16, 18, 24], [11, 17, 19, 25]],
  [[0, 17, 21, 35], [1, 11, 27, 34], [2, 14, 18, 33], [3, 8, 24, 32], [4, 16, 25, 31], [5, 10, 19, 30], [6, 12, 22, 28], [7, 13, 23, 29], [9, 15, 20, 26]]
]

set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

theorem exists_frame : ∃ rows : Schedule, isFrame rows = true :=
  ⟨witness, by decide⟩

#print axioms exists_frame
end Frame67
