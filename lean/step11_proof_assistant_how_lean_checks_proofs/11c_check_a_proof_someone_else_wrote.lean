/-
  Concept: Check a proof someone else wrote

  Uses two library theorems as proofs, and then tries to use the
  theorem about `+` to prove a fact about `*`.

  Why:      You never have to read a library proof to trust it:
            its statement (its type) is checked every time you
            use it.
  Look for: The first two examples are accepted. The last one
            fails: `Nat.add_comm a b` proves `a + b = b + a`,
            not `a  b = b  a`. The right one is `Nat.mul_comm`.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

#check Nat.add_comm
#check @Nat.le_trans

example (a b : Nat) : a + b = b + a := Nat.add_comm a b
example (x y z : Nat) (h1 : x ≤ y) (h2 : y ≤ z) : x ≤ z := Nat.le_trans h1 h2

example (a b : Nat) : a * b = b * a := Nat.add_comm a b
