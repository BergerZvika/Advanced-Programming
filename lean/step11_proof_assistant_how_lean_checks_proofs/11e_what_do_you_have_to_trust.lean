/-
  Concept: What do you have to trust?

  Proves things four ways and asks Lean what each proof depends
  on.

  Why:      `#print axioms` is how you audit a proof: it lists
            everything that was accepted without being checked
            by the kernel.
  Look for: `by_decide`: no axioms at all. `by_classical`:
            Lean's three standard axioms. `by_native`: an extra
            axiom for trusting compiled code. `by_sorry`:
            `sorryAx`, and even `1 = 2` was "proved".
-/

theorem by_decide : 2 ^ 20 = 1048576 := by decide
theorem by_native : 2 ^ 20 = 1048576 := by native_decide
theorem by_classical (p : Prop) : p ∨ ¬p := Classical.em p
theorem by_sorry : 1 = 2 := by sorry

#print axioms by_decide
#print axioms by_native
#print axioms by_classical
#print axioms by_sorry
