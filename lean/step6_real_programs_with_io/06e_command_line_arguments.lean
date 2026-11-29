/-
  Concept: Command-line arguments

  `main` receives the command-line arguments as a list of
  strings. (Run as `lean --run sum.lean 3 4 5`.)

  Why:      Arguments are how scripts get their input.
  Look for: `String.toNat?` returns an `Option`, and `filterMap`
            keeps only the ones that were numbers.

  Run it:   lean --run step6_real_programs_with_io/06e_command_line_arguments.lean 3 4 5
-/

def main (args : List String) : IO Unit := do
  IO.println s!"got {args.length} arguments: {args}"
  let nums := args.filterMap String.toNat?
  IO.println s!"their sum is {nums.foldl (· + ·) 0}"
