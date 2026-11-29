/-
  ── Step 4 — Recursion and Lists ──

  The problem: Lean has no `for` loop inside pure functions and
               no variables that change. So how do you add up a
               list or compute a factorial?

  The idea:    With recursion: a function that calls itself on a
               smaller input. A list is either empty `[]` or a
               first element followed by the rest `x :: xs`, so
               a function on lists has two cases. Lean checks
               that every recursive function terminates, because
               a function that never ends could "prove"
               anything.

  Concept: A recursive function on numbers

  Factorial: `fact 0 = 1`, and `fact (n+1) = (n+1) * fact n`.

  Why:      Matching on `0` and `n + 1` is the standard shape of
            recursion on natural numbers.
  Look for: `fact 20` is a big number and still exact: `Nat` has
            no overflow.
-/

def fact : Nat → Nat
  | 0     => 1
  | n + 1 => (n + 1) * fact n

#eval fact 5
#eval fact 20
#eval (List.range 8).map fact
