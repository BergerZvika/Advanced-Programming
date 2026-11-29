/-
  Concept: Write a specification and prove it

  Two theorems that together say what `maxOf` means: it is at
  least `a`, and it is one of its inputs.

  Why:      A specification is a precise description of correct
            behaviour, checked forever.
  Look for: `split` turns the `if` into two cases (`a ≥ b` and
            not). `<;>` runs the next tactic on every resulting
            goal.
-/

def maxOf (a b : Nat) : Nat := if a ≥ b then a else b

theorem maxOf_ge_left (a b : Nat) : a ≤ maxOf a b := by
  unfold maxOf
  split
  · omega
  · omega

theorem maxOf_is_one (a b : Nat) : maxOf a b = a ∨ maxOf a b = b := by
  unfold maxOf
  split <;> simp
