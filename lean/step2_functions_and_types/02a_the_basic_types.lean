/-
  ── Step 2 — Functions and Types ──

  The problem: In many languages you find out that a value has
               the wrong kind only when the program crashes. And
               a function that works on lists of numbers has to
               be written again for lists of strings.

  The idea:    In Lean every function has a type like `Nat → Nat
               → Nat`: "give me two `Nat`s and I give back a
               `Nat`". Functions are values: you can pass them
               to other functions and create them on the spot
               with `fun`. A type variable like `α` lets one
               function work for every type.

  Concept: The basic types

  Evaluates one example of each basic type.

  Why:      Choosing the right type changes the answer, as the
            first two lines show.
  Look for: `3 - 5` is `0` (a `Nat` cannot go below zero) but
            `(3 : Int) - 5` is `-2`. `(x : T)` tells Lean which
            type you mean.
-/

#eval 3 - 5
#eval (3 : Int) - 5
#eval 7.0 / 2
#eval 'L'
#eval "Lean".length
#eval true && !false
