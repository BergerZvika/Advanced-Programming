/-
  Concept: Rewrite with rw

  Uses two equations to turn `a + 1 = c + 1` into something
  obviously true.

  Why:      `rw` is "replace equals by equals", the basic move
            of algebra.
  Look for: After `rw [h1]` every `a` became `b`. After `rw
            [h2]` the goal is `c + 1 = c + 1`, and `rw` closes
            it with `rfl` by itself.
-/

example (a b c : Nat) (h1 : a = b) (h2 : b = c) : a + 1 = c + 1 := by
  rw [h1]
  rw [h2]
