/-
  Concept: Cases that carry data

  A `Shape` is a circle with a radius or a rectangle with width
  and height.

  Why:      Each case carries its own data, and `match` takes it
            out by name.
  Look for: In `| .rect w h => w * h` the names `w` and `h` are
            created by the pattern.
-/

inductive Shape where
  | circle (r : Float)
  | rect (w h : Float)
  deriving Repr

def Shape.area : Shape → Float
  | .circle r => 3.14159 * r * r
  | .rect w h => w * h

#eval (Shape.circle 1).area
#eval (Shape.rect 3 4).area
