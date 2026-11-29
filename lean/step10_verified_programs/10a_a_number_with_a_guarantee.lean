/-
  ── Step 10 — Verified Programs ──

  The problem: Tests and comments say "this index is in range"
               or "the result is sorted", but nothing enforces
               it. In Lean, programs and proofs live in the same
               language, so the promise can be part of the
               program.

  The idea:    Put the facts in the types. A subtype `{ n : Nat
               // n > 0 }` holds a number and a proof that it is
               positive. An array access `a[i]` needs a proof
               that `i < a.size`. A dependent type like `Vec α
               n` has its length in the type. And a
               specification is a theorem about your function.

  Concept: A number with a guarantee

  `Pos` is a number together with a proof it is positive. `5`
  works; `0` is rejected.

  Why:      `safeDivide` can never divide by zero: its type does
            not allow a zero divisor.
  Look for: The error is on the last line only: `decide` cannot
            prove `0 > 0`. A bad value cannot even be created.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

def Pos := { n : Nat // n > 0 }

def five : Pos := ⟨5, by decide⟩
#eval five.val

def safeDivide (a : Nat) (b : Pos) : Nat := a / b.val
#eval safeDivide 20 five

def zero : Pos := ⟨0, by decide⟩
