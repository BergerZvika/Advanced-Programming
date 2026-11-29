/-
  Concept: Give your type a +

  Writes an `Add Point` instance, so `+` works on points.

  Why:      Your own types can use the same operators as
            numbers.
  Look for: `a + b + b` works too: `+` is the same operator, now
            with a meaning for `Point`.
-/

structure Point where
  x : Int
  y : Int
  deriving Repr

instance : Add Point where
  add a b := ⟨a.x + b.x, a.y + b.y⟩

def a : Point := ⟨1, 2⟩
def b : Point := ⟨10, 20⟩
#eval a + b
#eval a + b + b
