/-
  Concept: Read an error message

  Calls `double` with a `String` instead of a `Nat`, on purpose.

  Why:      Errors are how Lean talks to you. Learning to read
            them early saves hours.
  Look for: The red line and the message: Lean expected a `Nat`
            and got a `String`. The error points at the exact
            argument.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

def double (n : Nat) : Nat := n * 2

#eval double "four"
