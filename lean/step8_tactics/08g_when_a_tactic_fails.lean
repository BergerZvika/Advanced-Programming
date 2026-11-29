/-
  Concept: When a tactic fails

  Tries to prove `p ∧ q` with only `hp : p`. The second part
  cannot be done.

  Why:      Seeing what a failing proof looks like is as
            important as seeing a good one.
  Look for: The error on the last `exact hp`: the goal is `q`
            but `hp` has type `p`. The goal panel shows exactly
            what is missing.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

example (p q : Prop) (hp : p) : p ∧ q := by
  constructor
  · exact hp
  · exact hp
