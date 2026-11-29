/-
  Concept: What a tactic proof really is

  Proves two theorems with tactics, then prints the proof terms
  the tactics built.

  Why:      Tactics are only a way to build a proof. What the
            kernel checks is the term underneath.
  Look for: `and_swap` became `fun p q h => ⟨h.right, h.left⟩`,
            the same function we wrote by hand in step 7.
            `decide` built a term based on `Eq.refl true`.
-/

theorem and_swap (p q : Prop) : p ∧ q → q ∧ p := by
  intro h
  exact ⟨h.2, h.1⟩

#print and_swap

theorem two_plus_two : 2 + 2 = 4 := by decide

#print two_plus_two
