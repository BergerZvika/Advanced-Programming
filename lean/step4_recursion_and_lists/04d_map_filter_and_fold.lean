/-
  Concept: map, filter and fold

  Keeps the even numbers, squares every number, adds them all,
  then chains the three.

  Why:      These three cover most loops you would write in
            other languages.
  Look for: `|>.` passes the result on to the next function, so
            the chain reads left to right.
-/

def nums := List.range 11

#eval nums.filter (· % 2 == 0)
#eval nums.map (· ^ 2)
#eval nums.foldl (· + ·) 0
#eval nums |>.filter (· % 2 == 0) |>.map (· ^ 2) |>.foldl (· + ·) 0
