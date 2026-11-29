/-
  Concept: A false claim cannot be proved

  Tries to prove `2 + 2 = 5` two ways. Both fail.

  Why:      This is the whole point: Lean cannot be talked into
            accepting something false.
  Look for: `decide` reports the statement evaluates to `false`;
            `rfl` reports the two sides are not equal.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

example : 2 + 2 = 5 := by decide

example : 2 + 2 = 5 := rfl
