/-
  Concept: List every case: an enumeration

  Defines a type with exactly seven values, and a function that
  matches on them.

  Why:      The type lists all the options, so no invalid day
            can exist.
  Look for: `_` matches "anything else". `.saturday` is short
            for `Weekday.saturday` when the type is known.
-/

inductive Weekday where
  | monday | tuesday | wednesday | thursday | friday | saturday | sunday
  deriving Repr

def Weekday.isWeekend : Weekday → Bool
  | .saturday => true
  | .sunday   => true
  | _         => false

#eval Weekday.friday.isWeekend
#eval Weekday.sunday.isWeekend
