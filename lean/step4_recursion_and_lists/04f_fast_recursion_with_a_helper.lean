/-
  Concept: Fast recursion with a helper

  Fibonacci twice: the direct version, and a version that
  carries the last two numbers in a helper `go`.

  Why:      The direct version recomputes the same values again
            and again. The helper is tail-recursive and runs
            like a loop.
  Look for: Both give the same `fib 25`. `fibFast 90` is
            instant; `fib 90` would take years.
-/

def fib : Nat → Nat
  | 0     => 0
  | 1     => 1
  | n + 2 => fib n + fib (n + 1)

def fibFast (n : Nat) : Nat := go n 0 1
where
  go : Nat → Nat → Nat → Nat
    | 0,     a, _ => a
    | k + 1, a, b => go k b (a + b)

#eval fib 25
#eval fibFast 25
#eval fibFast 90
