/-
  Concept: Loops and mutable variables

  Adds 1 to 5 with a `for` loop and a variable that changes.

  Why:      Inside `do`, Lean allows `let mut` and loops, for
            code that is easier to write that way.
  Look for: `[1:6]` is the range 1, 2, 3, 4, 5 (6 not included).
            Behind the scenes Lean turns this into pure code.
-/

def main : IO Unit := do
  let mut total := 0
  for i in [1:6] do
    total := total + i
    IO.println s!"after {i}: total = {total}"
  IO.println s!"sum 1..5 = {total}"
