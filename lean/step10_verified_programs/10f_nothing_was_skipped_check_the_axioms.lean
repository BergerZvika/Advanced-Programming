/-
  Concept: Nothing was skipped: check the axioms

  Compares a real proof with one that uses `sorry` (a
  placeholder for "prove later").

  Why:      `sorry` lets you sketch a proof, but it proves
            anything, even false things. `#print axioms` reveals
            it.
  Look for: Lean warns "declaration uses `sorry`", and `cheat`
            depends on `sorryAx`. `honest` only uses `propext`,
            one of Lean's standard axioms.
-/

theorem honest (n : Nat) : n + 0 = n := by simp

theorem cheat (n : Nat) : n * 0 = 1 := by sorry

#print axioms honest
#print axioms cheat
