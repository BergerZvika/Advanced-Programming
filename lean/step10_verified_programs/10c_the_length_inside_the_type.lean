/-
  Concept: The length inside the type

  `Vec α n` is a list whose length `n` is part of its type.

  Why:      `Vec.head` only accepts vectors of length `n + 1`,
            so "head of an empty list" cannot happen.
  Look for: `Vec.head` has no `nil` case and Lean agrees: that
            case is impossible. `#check v` shows `Vec String 2`.
-/

inductive Vec (α : Type) : Nat → Type where
  | nil  : Vec α 0
  | cons : α → Vec α n → Vec α (n + 1)

def Vec.head : Vec α (n + 1) → α
  | .cons x _ => x

def Vec.toList : Vec α n → List α
  | .nil => []
  | .cons x xs => x :: xs.toList

def v : Vec String 2 := .cons "a" (.cons "b" .nil)
#eval v.head
#eval v.toList
#check v
