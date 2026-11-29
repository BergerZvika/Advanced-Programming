/-
  Concept: Maybe a value: Option

  `safeDiv` returns `some answer` or `none` when dividing by
  zero; `explain` handles both.

  Why:      `Option` puts "there may be no answer" into the
            type, so the caller cannot ignore it.
  Look for: `some 5` and `none` in the output, and `match` with
            one branch for each.
-/

def safeDiv (a b : Nat) : Option Nat :=
  if b == 0 then none else some (a / b)

#eval safeDiv 10 2
#eval safeDiv 10 0

def explain (r : Option Nat) : String :=
  match r with
  | some v => s!"result {v}"
  | none   => "cannot divide by zero"

#eval explain (safeDiv 10 0)
