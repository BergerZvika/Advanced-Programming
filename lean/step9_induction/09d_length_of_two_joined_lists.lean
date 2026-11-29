/-
  Concept: Length of two joined lists

  Proves that joining two lists adds their lengths.

  Why:      Induction on the first list, because `++` is defined
            by recursion on it.
  Look for: Choosing which variable to do induction on matters:
            here `xs`, the one `++` takes apart.
-/

theorem length_append' {α : Type} (xs ys : List α) :
    (xs ++ ys).length = xs.length + ys.length := by
  induction xs with
  | nil => simp
  | cons x rest ih =>
    simp [ih]
    omega
