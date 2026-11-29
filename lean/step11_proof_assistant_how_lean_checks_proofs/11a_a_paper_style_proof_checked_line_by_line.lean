/-
  ── Step 11 — Proof Assistant: How Lean Checks Proofs ──

  The problem: A proof on paper is only as good as the person
               checking it. Steps get skipped ("clearly …"), and
               famous published proofs have turned out to be
               wrong years later. If a computer checks the
               proof, why should we trust the computer?

  The idea:    A proof assistant does two jobs. You write the
               proof with its help (tactics, goals, automation),
               and it checks every step. The tactics you write
               are turned into a proof term, and a small,
               separate program called the kernel checks that
               term. Only the kernel has to be trusted, together
               with a short list of axioms that `#print axioms`
               shows for every theorem.

  Concept: A paper-style proof, checked line by line

  Proves (a + b)² = a² + 2ab + b² as a `calc` chain: each line
  is one step with its own justification, like on paper.

  Why:      This is how a proof assistant checks a human proof:
            no step may be "clear", each one must be justified.
  Look for: No messages for the proof: every step was accepted.
            Each `_ = …` line states its own goal and names the
            rule it uses (`Nat.add_mul`, `Nat.mul_add` …). Try
            deleting one rule from a `rw`: Lean points at
            exactly that step.
-/

theorem square_of_sum (a b : Nat) :
    (a + b) * (a + b) = a * a + 2 * a * b + b * b := by
  calc (a + b) * (a + b)
      = a * (a + b) + b * (a + b) := by rw [Nat.add_mul]
    _ = a * a + a * b + (b * a + b * b) := by rw [Nat.mul_add, Nat.mul_add]
    _ = a * a + 2 * a * b + b * b := by
        rw [Nat.mul_comm b a, Nat.mul_assoc, Nat.two_mul]
        omega

#eval (3 + 4) * (3 + 4) == 3 * 3 + 2 * 3 * 4 + 4 * 4
