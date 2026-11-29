/-
  Concept: One function for every type

  Writes functions with a type variable `α`, so they work for
  any type.

  Why:      Write once, use for numbers, strings, anything. The
            curly braces say: Lean, find `α` yourself.
  Look for: `identity 5` and `identity "same"` both work. `α ×
            β` is the type of pairs. `@identity` shows the
            hidden type argument.
-/

def identity {α : Type} (x : α) : α := x

#eval identity 5
#eval identity "same"

def pairUp {α β : Type} (a : α) (b : β) : α × β := (a, b)
#eval pairUp 1 "one"
#check @identity
