/-
  Concept: Free instances with deriving

  Asks Lean to write `Repr` (printing) and `BEq` (`==`) for
  `Color`.

  Why:      For standard behaviour you do not need to write
            instances by hand.
  Look for: `==` and `contains` work because of `BEq`; `#eval`
            prints because of `Repr`.
-/

inductive Color where
  | red | green | blue
  deriving Repr, BEq, DecidableEq

#eval Color.red
#eval Color.red == Color.blue
#eval [Color.red, Color.green].contains Color.green
