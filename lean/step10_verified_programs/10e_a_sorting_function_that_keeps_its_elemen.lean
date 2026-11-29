/-
  Concept: A sorting function that keeps its elements

  Insertion sort, and a proof that it never loses or adds
  elements (the length stays the same).

  Why:      This is the whole lab in one card: a recursive
            program, induction, `split`, a lemma, and `#eval`.
  Look for: `isort_length` uses `ins_length` as a lemma. The
            `#eval` shows it sorts; the theorems show a property
            for every list.
-/

def ins (x : Nat) : List Nat → List Nat
  | []      => [x]
  | y :: ys => if x ≤ y then x :: y :: ys else y :: ins x ys

def isort : List Nat → List Nat
  | []      => []
  | x :: xs => ins x (isort xs)

theorem ins_length (x : Nat) (xs : List Nat) :
    (ins x xs).length = xs.length + 1 := by
  induction xs with
  | nil => rfl
  | cons y ys ih =>
    simp only [ins]
    split <;> simp [ih]

theorem isort_length (xs : List Nat) : (isort xs).length = xs.length := by
  induction xs with
  | nil => rfl
  | cons x rest ih =>
    simp [isort, ins_length, ih]

#eval isort [5, 2, 9, 1, 5, 6]
