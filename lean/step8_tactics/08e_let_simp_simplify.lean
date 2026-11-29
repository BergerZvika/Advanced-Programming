/-
  Concept: Let simp simplify

  `simp` uses hundreds of known facts (like `xs ++ [] = xs`, `a
  + 0 = a`) to simplify the goal.

  Why:      Most small steps are boring simplifications; `simp`
            does them for you.
  Look for: In the second proof `simp` leaves the goal `a = b`,
            and `exact h` finishes.
-/

example (xs : List Nat) : (xs ++ []).length = xs.length := by
  simp

example (a b : Nat) (h : a = b) : (a + 0) * 1 = b := by
  simp
  exact h
