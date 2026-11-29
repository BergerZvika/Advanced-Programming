/-
  Concept: Forget a case and Lean tells you

  Adds a `triangle` case to `Shape` but does not handle it in
  `area`.

  Why:      In most languages this compiles and crashes later.
            Lean refuses to accept the function.
  Look for: The error lists exactly the missing case:
            `Shape.triangle _ _`.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

inductive Shape where
  | square (side : Nat)
  | rect (w h : Nat)
  | triangle (b h : Nat)

def Shape.area : Shape → Nat
  | .square s => s * s
  | .rect w h => w * h
