/-
  Concept: Functions on a structure: dot notation

  Defines functions named `Point.add` and `Point.norm`, and
  calls them as `p.add p` and `p.norm`.

  Why:      Putting functions in the `Point` namespace makes
            them read like methods.
  Look for: `p.norm` means `Point.norm p`. The answer `5.000000`
            is the length of (3, 4).
-/

structure Point where
  x : Float
  y : Float
  deriving Repr

def Point.add (a b : Point) : Point := ⟨a.x + b.x, a.y + b.y⟩
def Point.norm (a : Point) : Float := Float.sqrt (a.x * a.x + a.y * a.y)

def p : Point := ⟨3, 4⟩
#eval p.add p
#eval p.norm
