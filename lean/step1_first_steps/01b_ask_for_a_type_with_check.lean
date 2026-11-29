/-
  Concept: Ask for a type with #check

  Asks Lean for the type of five expressions, without running
  them.

  Why:      In Lean the type tells you what a thing is. Reading
            types is the most useful skill in this whole lab.
  Look for: `2 + 2 = 4 : Prop` — a statement is also an
            expression, of type `Prop` (proposition). `Nat.add :
            Nat → Nat → Nat`: a function from two `Nat`s to a
            `Nat`.
-/

#check 42
#check "hi"
#check true
#check 2 + 2 = 4
#check Nat.add
