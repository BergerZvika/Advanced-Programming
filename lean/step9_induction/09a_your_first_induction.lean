/-
  ── Step 9 — Induction ──

  The problem: `decide` checks finitely many cases, and `omega`
               only knows arithmetic. To prove something about
               every `n`, or about a recursive function like
               `mySum`, you need a new idea.

  The idea:    Induction mirrors recursion. Prove the statement
               for `0` (base case), then prove: if it holds for
               `k` (the induction hypothesis `ih`), it holds for
               `k + 1`. Together they cover every number. For
               lists: prove it for `[]`, and for `x :: xs`
               assuming it for `xs`.

  Concept: Your first induction

  Proves `0 + n = n` for every `n` by induction.

  Why:      Addition is defined by recursion on the second
            number, so `0 + n` does not just compute; it needs
            induction.
  Look for: In the `succ` case the panel shows `ih : 0 + k = k`
            and the target `0 + (k + 1) = k + 1`. `Nat.add_succ`
            moves the `+ 1` out, then `ih` finishes.
-/

theorem zero_add' (n : Nat) : 0 + n = n := by
  induction n with
  | zero => rfl
  | succ k ih =>
    rw [Nat.add_succ, ih]
