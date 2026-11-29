/-
  ── Step 6 — Real Programs with IO ──

  The problem: Pure functions always give the same output for
               the same input, which is great for proofs. But a
               real program must print, read input and react to
               the outside world, and those things are not the
               same every time.

  The idea:    Effects live in the type: an `IO Unit` is a
               recipe for actions (print, read), not the actions
               themselves. `main : IO Unit` is the recipe the
               computer runs. Inside a `do` block you write
               steps one after another, and you even get `let
               mut` and `for` loops.

  Concept: Hello, world as a real program

  A complete program: `main` prints one line. Run with `lean
  --run hello.lean`.

  Why:      This is the smallest program the computer can
            execute, not just evaluate in the editor.
  Look for: The terminal output. `IO Unit` means "an action that
            produces nothing interesting".
-/

def main : IO Unit :=
  IO.println "Hello from a real Lean program!"
