/-
  Concept: Split cases with rcases

  Proves that "or" can be swapped by looking at both cases.

  Why:      With `h : p ∨ q` you do not know which side is true,
            so you handle each.
  Look for: After `rcases`, two goals: one with `hp : p`, one
            with `hq : q`.
-/

example (p q : Prop) : p ∨ q → q ∨ p := by
  intro h
  rcases h with hp | hq
  · exact Or.inr hp
  · exact Or.inl hq
