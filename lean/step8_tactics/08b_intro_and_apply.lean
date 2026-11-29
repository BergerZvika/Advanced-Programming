/-
  Concept: intro and apply

  Chains two implications: from `p → q` and `q → r`, prove `p →
  r`.

  Why:      `intro` and `apply` are the tactics you will use
            most.
  Look for: `intro hp` moves `p` up into the hypotheses. `apply
            hqr` turns the target `r` into `q` — working
            backwards, like on paper.
-/

example (p q r : Prop) (hpq : p → q) (hqr : q → r) : p → r := by
  intro hp
  apply hqr
  apply hpq
  exact hp
