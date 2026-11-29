/-
  Concept: Use a lemma in the step

  Proves that factorial is always positive, using the library
  fact `Nat.mul_pos`.

  Why:      `omega` cannot multiply two unknowns, so we use a
            lemma: a product of positives is positive.
  Look for: `Nat.mul_pos : 0 < m → 0 < n → 0 < m * n`. We give
            it the two proofs it needs; one of them is `ih`.
-/

def fact : Nat → Nat
  | 0     => 1
  | n + 1 => (n + 1) * fact n

theorem fact_pos (n : Nat) : 0 < fact n := by
  induction n with
  | zero => decide
  | succ k ih =>
    simp only [fact]
    exact Nat.mul_pos (Nat.succ_pos k) ih
