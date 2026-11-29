/-
  Concept: Lean checks that functions end

  `loop` calls itself on a bigger number and is rejected.
  `countdown` is accepted with `partial`.

  Why:      A function that never ends could be used to prove
            false things. Lean must see the input shrink.
  Look for: The error about termination on `loop`. `partial def`
            turns the check off, but such a function cannot be
            used in proofs.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

def loop (n : Nat) : Nat := loop (n + 1)

partial def countdown (n : Nat) : List Nat :=
  if n == 0 then [0] else n :: countdown (n - 1)

#eval countdown 5
