/-
  Concept: Recursion on lists

  Writes `sum` and `length` ourselves, with the two list cases.

  Why:      Every list function follows this pattern: an answer
            for `[]`, and a step for `x :: xs`.
  Look for: The pattern `x :: xs` splits the list into its first
            element and the rest.
-/

def mySum : List Nat → Nat
  | []      => 0
  | x :: xs => x + mySum xs

def myLength {α : Type} : List α → Nat
  | []      => 0
  | _ :: xs => 1 + myLength xs

#eval mySum [1, 2, 3, 4]
#eval myLength ["a", "b", "c"]
