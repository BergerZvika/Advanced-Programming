/-
  Concept: Array access with a proof

  Three ways to read an array: with a proof, with `?` (gives an
  `Option`), with `!` (may panic).

  Why:      `getChecked` takes the proof `h` as an argument, so
            inside it the access is always safe.
  Look for: `a[7]?` is `none`; `a[7]!` returns the default `0`
            and Lean reports a panic. `a[1]` works because Lean
            proves `1 < 3` itself.
-/

def a : Array Nat := #[10, 20, 30]

#eval a[1]
#eval a[7]?
#eval a[7]!

def getChecked (xs : Array Nat) (i : Nat) (h : i < xs.size) : Nat := xs[i]

#eval getChecked a 2 (by decide)
