/-
  Concept: Induction on lists

  Proves that our `myLength` from step 4 always agrees with the
  library's `List.length`.

  Why:      Induction on lists has the same two cases as
            recursion on lists: `[]` and `x :: rest`.
  Look for: In the `cons` case, `ih : myLength rest =
            rest.length`. `simp [myLength, ih]` unfolds and uses
            it; `omega` swaps `1 + n` into `n + 1`.
-/

def myLength {α : Type} : List α → Nat
  | []      => 0
  | _ :: xs => 1 + myLength xs

theorem myLength_eq {α : Type} (xs : List α) : myLength xs = xs.length := by
  induction xs with
  | nil => rfl
  | cons x rest ih =>
    simp [myLength, ih]
    omega
