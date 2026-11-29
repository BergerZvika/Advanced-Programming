/-
  Concept: Prove facts about your own code

  States that `double` distributes over `+` for all `a` and `b`,
  and proves it.

  Why:      This is what testing cannot do: the theorem covers
            every pair of numbers.
  Look for: The `#eval` lines check one case; the theorem proves
            all of them. `unfold` and `omega` are tactics — the
            next step.
-/

def double (n : Nat) : Nat := n * 2

theorem double_add (a b : Nat) : double (a + b) = double a + double b := by
  unfold double
  omega

#eval double (3 + 4)
#eval double 3 + double 4
