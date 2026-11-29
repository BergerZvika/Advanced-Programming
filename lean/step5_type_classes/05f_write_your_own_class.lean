/-
  Concept: Write your own class

  Defines a class `HasArea` with one operation, and instances
  for two shapes.

  Why:      Classes are how you describe "anything that can …"
            in your own programs.
  Look for: `describeArea` works for both shapes without knowing
            about either.
-/

class HasArea (α : Type) where
  area : α → Float

structure Square where side : Float
structure Circle where r : Float

instance : HasArea Square where area s := s.side * s.side
instance : HasArea Circle where area c := 3.14159 * c.r * c.r

def describeArea {α : Type} [HasArea α] (x : α) : String :=
  s!"area = {HasArea.area x}"

#eval describeArea (Square.mk 3)
#eval describeArea (Circle.mk 1)
