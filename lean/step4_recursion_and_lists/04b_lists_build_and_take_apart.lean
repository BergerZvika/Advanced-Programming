/-
  Concept: Lists: build and take apart

  Builds a list and uses the basic list functions.

  Why:      Lists are the main collection in functional
            programming.
  Look for: `9 :: xs` puts 9 in front. `head?` returns an
            `Option`, because an empty list has no first
            element.
-/

def xs : List Nat := [3, 1, 4, 1, 5]

#eval xs.length
#eval 9 :: xs
#eval xs ++ [9, 2]
#eval xs.reverse
#eval xs.head?
#eval ([] : List Nat).head?
