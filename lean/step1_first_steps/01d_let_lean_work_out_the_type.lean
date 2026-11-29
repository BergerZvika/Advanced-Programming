/-
  Concept: Let Lean work out the type

  Defines two things without writing the result type; Lean
  infers it.

  Why:      You may leave types out when Lean can work them out.
            Writing them anyway is good documentation.
  Look for: `answer : Nat` and `shout (s : String) : String` —
            Lean filled in the types itself. `s.toUpper` calls a
            function on `s` with dot notation.
-/

def answer := 6 * 7
#check answer

def shout (s : String) := s.toUpper ++ "!"
#eval shout "lean"
#check shout
