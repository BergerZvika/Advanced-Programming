/-
  ── Step 8 — Tactics ──

  The problem: Building proof terms by hand like `⟨h.2, h.1⟩`
               gets hard fast. For a long proof you want to work
               like on paper: "assume this, now it is enough to
               show that …".

  The idea:    After `by` you write tactics: commands that
               change the goal (what is left to prove) step by
               step. Lean shows the current goal after every
               line: the hypotheses you may use above, and the
               target after `⊢`. A proof is done when no goals
               are left. In this step, press Run to see the goal
               after each tactic.

  Concept: constructor and exact

  Proves `p ∧ q` from `hp : p` and `hq : q`, one tactic per
  line.

  Why:      The first tactic proof: watch the goal change after
            each line.
  Look for: Before: one goal `⊢ p ∧ q`. After `constructor`: two
            goals, `p` and `q`. Each `· exact` closes one.
-/

example (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
  constructor
  · exact hp
  · exact hq
