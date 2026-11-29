/-
  Concept: Name a value and a function with def

  Defines a named value `greeting` and a function `double`, then
  uses them.

  Why:      `def name (inputs) : ResultType := body` is the
            shape of almost every definition in Lean.
  Look for: Calling a function needs no brackets or commas:
            `double 21`. And `#check double` shows `double (n :
            Nat) : Nat`.
-/

def greeting : String := "Hello"

def double (n : Nat) : Nat := n * 2

#eval greeting
#eval double 21
#check double
