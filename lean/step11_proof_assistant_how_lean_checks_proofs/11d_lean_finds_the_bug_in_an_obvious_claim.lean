/-
  Concept: Lean finds the bug in an "obvious" claim

  Claims that `n - 1 + 1 = n`, which looks obvious. Lean
  refuses; the fixed version adds `0 < n`.

  Why:      For `n = 0`, `0 - 1` is `0` in `Nat`, so the result
            is `1`, not `0`. A human reader easily misses this;
            the checker cannot.
  Look for: `decide` reports the statement is false. The `#eval`
            shows the counterexample: `0 - 1 + 1` is `1`. With
            the hypothesis `0 < n` the proof goes through.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

theorem pred_then_succ : ∀ n, n < 10 → n - 1 + 1 = n := by
  decide

theorem pred_then_succ_fixed (n : Nat) (h : 0 < n) : n - 1 + 1 = n := by
  omega

#eval (0 - 1 + 1, 5 - 1 + 1)
