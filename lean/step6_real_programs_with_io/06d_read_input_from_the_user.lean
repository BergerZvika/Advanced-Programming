/-
  Concept: Read input from the user

  Reads one line from the keyboard and answers. (The run here
  typed `Ada`.)

  Why:      Reading input is an action, so it uses `←`.
  Look for: `trimAscii` removes the spaces and the newline at
            the end of what was typed (`.toString` turns the
            result back into a `String`).

  Run it:   echo "Ada" | lean --run step6_real_programs_with_io/06d_read_input_from_the_user.lean
-/

def main : IO Unit := do
  let stdin ← IO.getStdin
  IO.print "What is your name? "
  let line ← stdin.getLine
  let name := line.trimAscii.toString
  IO.println s!"Nice to meet you, {name}! Your name has {name.length} letters."
