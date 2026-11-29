/-
  Concept: Prove a recursive function correct

  Proves Gauss's formula: `1 + 2 + … + n` times 2 equals
  `n(n+1)`, for every `n`.

  Why:      A real property of a recursive function, proved once
            for all inputs.
  Look for: After `simp only [sumTo]` the definition is unfolded
            one step. `grind` combines `ih` with algebra to
            finish.
-/

def sumTo : Nat → Nat
  | 0     => 0
  | n + 1 => (n + 1) + sumTo n

theorem sumTo_formula (n : Nat) : 2 * sumTo n = n * (n + 1) := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [sumTo]
    grind

#eval (sumTo 100, 100 * 101 / 2)
