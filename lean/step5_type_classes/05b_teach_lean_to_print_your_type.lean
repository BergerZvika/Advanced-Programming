/-
  Concept: Teach Lean to print your type

  Writes a `ToString Point` instance, so points can be turned
  into text.

  Why:      Now `toString` and `s!` work for `Point` like for
            any built-in type.
  Look for: `s!"… {p}"` now works because Lean finds the
            instance.
-/

structure Point where
  x : Int
  y : Int

instance : ToString Point where
  toString p := s!"({p.x}, {p.y})"

def p : Point := ⟨3, -1⟩
#eval toString p
#eval s!"the point is {p}"
