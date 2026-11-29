/-
  Concept: Handle errors with try and catch

  `parseAge` fails with `throw` on bad input; `main` catches the
  error and goes on.

  Why:      Real programs must survive bad input instead of
            crashing.
  Look for: `pure n` returns a value from an action. The second
            input prints the error message and the loop
            continues.
-/

def parseAge (s : String) : IO Nat := do
  match s.toNat? with
  | some n => pure n
  | none   => throw <| IO.userError s!"'{s}' is not a number"

def main : IO Unit := do
  for input in ["42", "forty"] do
    try
      let age ← parseAge input
      IO.println s!"age = {age}"
    catch e =>
      IO.println s!"error: {e}"
