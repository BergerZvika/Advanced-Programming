/-
  Concept: Your first theorem: rfl

  Proves four equalities with `rfl`: both sides compute to the
  same value.

  Why:      `rfl` is the simplest proof there is: "just compute
            both sides".
  Look for: No messages means every proof was accepted. `#check
            two_plus_two` shows its type: the statement.
-/

theorem two_plus_two : 2 + 2 = 4 := rfl

example : "Le" ++ "an" = "Lean" := rfl
example : [1, 2] ++ [3] = [1, 2, 3] := rfl

def double (n : Nat) : Nat := n * 2
theorem double_21 : double 21 = 42 := rfl

#check two_plus_two
