/-
  Concept: Functions that take functions

  `twice` takes a function `f` and applies it two times.

  Why:      Passing behaviour as an argument is the heart of
            functional programming.
  Look for: The type `(Nat → Nat) → Nat → Nat`: the brackets
            show the first argument is itself a function.
-/

def twice (f : Nat → Nat) (x : Nat) : Nat := f (f x)

#eval twice (· * 3) 2
#eval twice (fun n => n + 10) 0
#check twice
