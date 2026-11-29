/-
  ── Step 7 — Propositions and Proofs ──

  The problem: A test can show that `double 2 = 4`. It can never
               show that `double n = n + n` for every `n`: there
               are infinitely many. We need a way to state facts
               and have the computer check a proof of them.

  The idea:    Propositions are types. A statement such as `2 +
               2 = 4` is a type in `Prop`, and a proof is a
               value of that type. Writing `theorem name :
               statement := proof` asks Lean to check that the
               proof really has that type. If it type-checks, it
               is proved. This idea is called Curry–Howard.

  Concept: Statements are types

  Asks for the type of a few statements, true and false.

  Why:      Before proving anything, see that a statement is
            just an expression of type `Prop`.
  Look for: `2 + 2 = 5 : Prop` is accepted: a false statement is
            still a statement. Being a `Prop` does not mean
            being true.
-/

#check 2 + 2 = 4
#check 2 + 2 = 5
#check ∀ n : Nat, n + 0 = n
#check ∃ n : Nat, n * n = 49
#check Prop
