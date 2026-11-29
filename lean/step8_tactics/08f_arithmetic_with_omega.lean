/-
  Concept: Arithmetic with omega

  `omega` solves goals with `+`, `-`, `<`, `≤`, `%` and
  multiplication by constants on `Nat` and `Int`.

  Why:      Inequalities like these appear in almost every
            program proof, and `omega` proves them instantly.
  Look for: One tactic, and the goal is gone. `omega` does not
            handle `x * y` of two variables.
-/

example (x y : Nat) (h : x < y) : x + 1 ≤ y := by
  omega

example (n : Nat) (h : n % 2 = 1) : (n + 1) % 2 = 0 := by
  omega
