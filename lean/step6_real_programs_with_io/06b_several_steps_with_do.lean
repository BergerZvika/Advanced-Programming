/-
  Concept: Several steps with do

  A `do` block with several actions, a pure `let` and an action
  result taken with `←`.

  Why:      `do` is how you write effectful code that reads like
            normal step-by-step code.
  Look for: `let name := …` is a plain value; `let now ←
            IO.monoMsNow` runs an action and keeps its result.
-/

def main : IO Unit := do
  let name := "Lean"
  IO.println s!"Hello, {name}!"
  let now ← IO.monoMsNow
  IO.println s!"The clock said {now} ms when this step ran"
  IO.println "Done."
