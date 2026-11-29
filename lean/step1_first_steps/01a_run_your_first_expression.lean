/-
  ── Step 1 — First Steps ──

  The problem: Programs have bugs that tests miss: a test checks
               a few inputs, but a bug can hide in the input
               nobody tried. In maths class, a proof covers
               every case — but nobody checks your proof except
               a tired teacher.

  The idea:    Lean is two things in one: a functional
               programming language (you write and run programs)
               and a proof assistant (you write proofs, and the
               computer checks every step). Everything in Lean
               is an expression, and every expression has a
               type. `#eval` runs an expression; `#check` shows
               its type.

  Lean's official site: https://lean-lang.org/

  Concept: Run your first expression

  Four `#eval` commands: arithmetic, joining two strings with
  `++`, whole-number division and remainder.

  Why:      `#eval` is the quickest way to see Lean compute.
            Each line is answered separately.
  Look for: `10 / 3` is `3`, not `3.33`: these are natural
            numbers (`Nat`), so division rounds down.
-/

#eval 2 + 3 * 4
#eval "Hello, " ++ "Lean!"
#eval 10 / 3
#eval 10 % 3
