/- Standalone Lean 4.9 proof of preservation of the incidence axioms.
   R indexes rounds, B indexes blocks within a round, I indexes positions.
   V indexes people, G teams, M copies, C TD classes, D blocks per class.
   Finite sizes, existence of the inputs and the survey counts are separate. -/

namespace Inflation

abbrev I := Fin 4

def Once {A : Type} (p : A → Prop) : Prop :=
  ∃ a, p a ∧ ∀ b, p b → b = a

variable {V G R B M C D : Type}

structure Frame (team : V → G) (rest : R → G) (f : R → B → I → V) : Prop where
  active : ∀ r b i, team (f r b i) ≠ rest r
  separate : ∀ r b i j, i ≠ j → team (f r b i) ≠ team (f r b j)
  cover : ∀ r x, team x ≠ rest r →
    Once (fun z : B × I => f r z.1 z.2 = x)
  meet : ∀ x y, team x ≠ team y →
    Once (fun z : R × B × I × I =>
      f z.1 z.2.1 z.2.2.1 = x ∧ f z.1 z.2.1 z.2.2.2 = y)

structure ResolvableTD (t : C → D → I → M) : Prop where
  partition : ∀ c i a, Once (fun d => t c d i = a)
  pairs : ∀ i j, i ≠ j → ∀ a b, Once (fun z : C × D =>
      t z.1 z.2 i = a ∧ t z.1 z.2 j = b)

def expand (f : R → B → I → V) (t : C → D → I → M)
    (r : R × C) (b : B × D) (i : I) : V × M :=
  (f r.1 b.1 i, t r.2 b.2 i)

theorem inflate {team : V → G} {rest : R → G} {f : R → B → I → V}
    {t : C → D → I → M} (F : Frame team rest f) (T : ResolvableTD t) :
    Frame (fun x => team x.1) (fun r => rest r.1) (expand f t) where
  active r b i := F.active r.1 b.1 i
  separate r b i j h := F.separate r.1 b.1 i j h
  cover := by
    intro r x hx
    obtain ⟨⟨b,i⟩, hb, ub⟩ := F.cover r.1 x.1 hx
    obtain ⟨d, hd, ud⟩ := T.partition r.2 i x.2
    refine ⟨((b,d),i), Prod.ext hb hd, ?_⟩
    intro z hz
    obtain ⟨⟨k,l⟩,j⟩ := z
    have h := ub (k,j) (congrArg Prod.fst hz)
    cases h
    have hl := ud l (congrArg Prod.snd hz)
    cases hl
    rfl
  meet := by
    intro x y hxy
    obtain ⟨⟨r,b,i,j⟩, ⟨hi,hj⟩, ub⟩ := F.meet x.1 y.1 hxy
    have ne : i ≠ j := by
      intro eq
      cases eq
      exact hxy (congrArg team (Eq.trans (Eq.symm hi) hj))
    obtain ⟨⟨c,d⟩, ⟨ha,hb⟩, ut⟩ := T.pairs i j ne x.2 y.2
    refine ⟨((r,c),(b,d),i,j), ⟨Prod.ext hi ha, Prod.ext hj hb⟩, ?_⟩
    intro z hz
    obtain ⟨⟨s,e⟩,⟨k,l⟩,p,q⟩ := z
    have h := ub (s,k,p,q) ⟨congrArg Prod.fst hz.1, congrArg Prod.fst hz.2⟩
    cases h
    have g := ut (e,l) ⟨congrArg Prod.snd hz.1, congrArg Prod.snd hz.2⟩
    cases g
    rfl

#print axioms inflate

end Inflation
