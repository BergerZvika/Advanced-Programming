/-
  Concept: Free instances with deriving

  Asks Lean to write `Repr` (printing), `BEq` (`==`) and `Ord`
  (`compare`) for `Color`, then derives instances for `Size`
  after it is already defined.

  Why:      For standard behaviour you do not need to write
            instances by hand.
  Look for: `==` and `contains` work because of `BEq`; `#eval`
            prints because of `Repr`.

  What deriving is: Lean can automatically generate instances
            for many classes. You name the class, and a deriving
            handler (a small program inside Lean) writes the
            same instance you would have written by hand.
  Two ways: a `deriving` clause at the end of an `inductive` or
            `structure`, or the stand-alone command
            `deriving instance C₁, C₂ for T₁, T₂` for a type that
            is already defined.
  Built in: `Repr`, `BEq`, `DecidableEq`, `Hashable`, `Ord`,
            `Inhabited`, `Nonempty`, `SizeOf`, `TypeName`,
            `LawfulBEq`, `ReflBEq`.
  Reference: https://lean-lang.org/doc/reference/latest/Type-Classes/Deriving-Instances/
-/

inductive Color where
  | red | green | blue
  deriving Repr, BEq, DecidableEq, Ord

#eval Color.red
#eval Color.red == Color.blue
#eval [Color.red, Color.green].contains Color.green
#eval compare Color.red Color.blue   -- Ord: constructors in the order they are written

-- The second way: derive for a type that already exists.
structure Size where
  w : Nat
  h : Nat

deriving instance Repr, BEq, Hashable for Size

#eval ({ w := 2, h := 3 } : Size)
#eval ({ w := 2, h := 3 } : Size) == ⟨2, 3⟩
#eval hash ({ w := 2, h := 3 } : Size) == hash (⟨2, 3⟩ : Size)
