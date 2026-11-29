/-
  Concept: Local names and string interpolation

  Uses `let` for a local name inside a function, and `s!"..."`
  to put values into a string.

  Why:      `let` keeps long expressions readable; `s!` is how
            you build messages.
  Look for: Inside `s!"…"`, anything in `{ }` is computed and
            turned into text.
-/

def describe (name : String) (age : Nat) : String :=
  let nextYear := age + 1
  s!"{name} is {age}, next year {nextYear}"

#eval describe "Ada" 36
