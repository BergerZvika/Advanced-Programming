/-
  ── Step 5 — Type Classes ──

  The problem: `+` works on `Nat`, `Int` and `Float`, and
               `toString` works on almost everything. But your
               new `Point` type knows nothing: you cannot print
               it with `s!` or add two points with `+`.

  The idea:    A type class is a named set of operations, like
               `Add` (has `+`) or `ToString` (can become text).
               An instance says how a specific type provides
               them. When you write `p + q`, Lean finds the `Add
               Point` instance by itself.

  Concept: Type classes you already used

  Uses `toString` and `+` on several types, and looks at their
  types.

  Why:      They work on many types because each type has an
            instance.
  Look for: `@toString : {α : Type u} → [ToString α] → α →
            String` — the `[ToString α]` part is the class
            requirement.
-/

#eval toString 42
#eval toString [1, 2, 3]
#eval 2 + 3
#eval 2.5 + 3.0
#check @toString
#check @HAdd.hAdd
