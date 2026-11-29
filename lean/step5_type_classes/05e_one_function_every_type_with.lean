/-
  Concept: One function, every type with +

  `total` adds up a list of any type that has `+` and a zero.

  Why:      The `[Add α]` and `[OfNat α 0]` requirements say
            exactly what the function needs, nothing more.
  Look for: The same function adds `Nat`, `Float` and `Int`.
-/

def total {α : Type} [Add α] [OfNat α 0] (xs : List α) : α :=
  xs.foldl (· + ·) 0

#eval total [1, 2, 3]
#eval total [1.5, 2.25]
#eval total ([-4, 1] : List Int)
