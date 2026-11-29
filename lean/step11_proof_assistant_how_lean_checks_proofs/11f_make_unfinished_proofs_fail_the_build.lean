/-
  Concept: Make unfinished proofs fail the build

  Turns warnings into errors, so a `sorry` stops the file from
  compiling.

  Why:      By default `sorry` is only a warning and the file
            still builds. In a real project (and in CI) you want
            an unfinished proof to fail.
  Look for: `done_right` is fine; `not_done` now gives an error
            "declaration uses `sorry`" instead of a warning.
            `./build.sh` would report this file as failed.

  ⚠ This file fails on purpose: read the error Lean reports.
-/

set_option warningAsError true

theorem done_right (n : Nat) : n + 0 = n := by simp

theorem not_done (n : Nat) : n * 1 = n := by
  sorry
