/-
  ── Step 3 — Structures and Inductive Types ──

  The problem: Real data is more than single numbers: a point
               has x and y; a shape is a circle or a rectangle;
               a search may find something or nothing. Using
               `-1` for "not found" or forgetting one kind of
               shape are classic bugs.

  The idea:    A structure groups named fields (a point = x and
               y). An inductive type lists every possible form a
               value can have (a shape is either `circle r` or
               `rect w h`). Pattern matching with `match`
               handles each form, and Lean checks that you did
               not forget one.

  Concept: Group fields with a structure

  Defines `Point` with two fields and builds points in two ways.

  Why:      A structure gives names to related values, and
            `deriving Repr` lets `#eval` print them.
  Look for: `⟨3, 4⟩` (angle brackets, typed `\<` `\>`) fills
            fields in order. `{ p with y := 10 }` makes a copy
            with one field changed — values are never modified
            in place.
-/

structure Point where
  x : Float
  y : Float
  deriving Repr

def origin : Point := { x := 0, y := 0 }
def p : Point := ⟨3, 4⟩

#eval p
#eval p.x
#eval { p with y := 10 }
