/-
  Concept: Functions without a name

  Creates functions on the spot with `fun x => …` and the
  shorter `(· + 1)`.

  Why:      Most of the time a small function is used once, e.g.
            inside `map`. It does not need a name.
  Look for: `(· + 1)` means `fun x => x + 1`; the dot marks
            where the argument goes.
-/

#eval (fun x => x * x) 7
#eval [1, 2, 3].map (fun x => x * 10)
#eval [1, 2, 3].map (· + 1)

def square : Nat → Nat := fun x => x * x
#eval square 9
