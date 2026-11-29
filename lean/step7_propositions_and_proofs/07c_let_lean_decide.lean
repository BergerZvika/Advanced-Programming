/-
  Concept: Let Lean decide

  Proves comparisons, divisibility and even a statement about
  all `x < 5` by computation.

  Why:      For statements Lean can check by running code,
            `decide` writes the proof for you.
  Look for: The last line covers every `x` below 5 — finitely
            many, so Lean checks them all. `by` starts a tactic
            (step 8).
-/

example : 10 < 20 := by decide
example : 3 ∣ 12 := by decide
example : 17 ≠ 18 := by decide
example : ∀ x, x < 5 → x * x < 25 := by decide
