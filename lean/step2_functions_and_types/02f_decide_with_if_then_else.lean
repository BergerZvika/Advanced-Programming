/-
  Concept: Decide with if-then-else

  Chooses between three answers with `if … then … else`.

  Why:      In Lean `if` is an expression: it has a value, so
            the `else` is required.
  Look for: `(-4)` needs brackets, otherwise Lean reads `sign -
            4`.
-/

def sign (i : Int) : String :=
  if i < 0 then "negative"
  else if i = 0 then "zero"
  else "positive"

#eval sign (-4)
#eval sign 0
#eval sign 9
