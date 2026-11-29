/-
  Concept: Functions with several arguments

  Defines `add` with two arguments, then gives it only one
  argument.

  Why:      In Lean, `Nat → Nat → Nat` really means "takes one
            `Nat` and returns a function waiting for the
            second". This is called currying.
  Look for: `add 1 : Nat → Nat` — a new function. `inc` is `add`
            with the first argument fixed.
-/

def add (a b : Nat) : Nat := a + b

#check add
#check add 1
#eval add 1 2

def inc := add 1
#eval inc 41
