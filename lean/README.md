# Lean 4 — A Hands-on Lab

A 66-file course in **Lean 4**, the functional programming language that is also a proof assistant. Every file is a self-contained Lean file built around one concept; its first comment says what it shows, why it matters and what to look for in Lean's answer.

Every file was compiled with Lean 4.36.0; the output shown in `index.html` is what Lean really reported for that file.

---

## Table of Contents

1. [Lab Architecture](#1-lab-architecture)
2. [Step 1 — First Steps](#step-1--first-steps)
3. [Step 2 — Functions and Types](#step-2--functions-and-types)
4. [Step 3 — Structures and Inductive Types](#step-3--structures-and-inductive-types)
5. [Step 4 — Recursion and Lists](#step-4--recursion-and-lists)
6. [Step 5 — Type Classes](#step-5--type-classes)
7. [Step 6 — Real Programs with IO](#step-6--real-programs-with-io)
8. [Step 7 — Propositions and Proofs](#step-7--propositions-and-proofs)
9. [Step 8 — Tactics](#step-8--tactics)
10. [Step 9 — Induction](#step-9--induction)
11. [Step 10 — Verified Programs](#step-10--verified-programs)
12. [Step 11 — Proof Assistant: How Lean Checks Proofs](#step-11--proof-assistant-how-lean-checks-proofs)

---

## 1. Lab Architecture

```
lean/
├── build.sh           # Checks every step*/*.lean with `lean` (outputs in build/)
├── run_all.sh         # Runs the programs of step 6 with `lean --run`
├── serve.sh / serve.py   # Local runner: ▶ Run checks your edits with your lean
├── README.md          # This file
├── index.html         # Single-page interactive lab (CodeMirror + Lean's output per file)
├── lecture-script-he.pdf / .md   # Hebrew lecture script, file by file
│
├── step1_first_steps/             ── #eval, #check, def ──
│   ├── 01a_run_your_first_expression.lean
│   ├── 01b_ask_for_a_type_with_check.lean
│   ├── 01c_name_a_value_and_a_function_with_def.lean
│   ├── 01d_let_lean_work_out_the_type.lean
│   ├── 01e_local_names_and_string_interpolation.lean
│   └── 01f_read_an_error_message.lean
├── step2_functions_and_types/     ── Nat, Int, fun, → ──
│   ├── 02a_the_basic_types.lean
│   ├── 02b_functions_with_several_arguments.lean
│   ├── 02c_functions_without_a_name.lean
│   ├── 02d_functions_that_take_functions.lean
│   ├── 02e_one_function_for_every_type.lean
│   └── 02f_decide_with_if_then_else.lean
├── step3_structures_and_inductive_types/ ── structure, inductive, match ──
│   ├── 03a_group_fields_with_a_structure.lean
│   ├── 03b_functions_on_a_structure_dot_notation.lean
│   ├── 03c_list_every_case_an_enumeration.lean
│   ├── 03d_cases_that_carry_data.lean
│   ├── 03e_maybe_a_value_option.lean
│   └── 03f_forget_a_case_and_lean_tells_you.lean
├── step4_recursion_and_lists/     ── recursion, List, map/filter ──
│   ├── 04a_a_recursive_function_on_numbers.lean
│   ├── 04b_lists_build_and_take_apart.lean
│   ├── 04c_recursion_on_lists.lean
│   ├── 04d_map_filter_and_fold.lean
│   ├── 04e_lean_checks_that_functions_end.lean
│   └── 04f_fast_recursion_with_a_helper.lean
├── step5_type_classes/            ── instance, class, deriving ──
│   ├── 05a_type_classes_you_already_used.lean
│   ├── 05b_teach_lean_to_print_your_type.lean
│   ├── 05c_give_your_type_a.lean
│   ├── 05d_free_instances_with_deriving.lean
│   ├── 05e_one_function_every_type_with.lean
│   └── 05f_write_your_own_class.lean
├── step6_real_programs_with_io/   ── main, do, lean --run ──
│   ├── 06a_hello_world_as_a_real_program.lean
│   ├── 06b_several_steps_with_do.lean
│   ├── 06c_loops_and_mutable_variables.lean
│   ├── 06d_read_input_from_the_user.lean
│   ├── 06e_command_line_arguments.lean
│   └── 06f_handle_errors_with_try_and_catch.lean
├── step7_propositions_and_proofs/ ── Prop, theorem, rfl, decide ──
│   ├── 07a_statements_are_types.lean
│   ├── 07b_your_first_theorem_rfl.lean
│   ├── 07c_let_lean_decide.lean
│   ├── 07d_a_false_claim_cannot_be_proved.lean
│   ├── 07e_and_or_implies_proofs_as_values.lean
│   └── 07f_prove_facts_about_your_own_code.lean
├── step8_tactics/                 ── by, intro, exact, rw, simp, omega ──
│   ├── 08a_constructor_and_exact.lean
│   ├── 08b_intro_and_apply.lean
│   ├── 08c_split_cases_with_rcases.lean
│   ├── 08d_rewrite_with_rw.lean
│   ├── 08e_let_simp_simplify.lean
│   ├── 08f_arithmetic_with_omega.lean
│   └── 08g_when_a_tactic_fails.lean
├── step9_induction/               ── induction, ih, recursive proofs ──
│   ├── 09a_your_first_induction.lean
│   ├── 09b_prove_a_recursive_function_correct.lean
│   ├── 09c_induction_on_lists.lean
│   ├── 09d_length_of_two_joined_lists.lean
│   └── 09e_use_a_lemma_in_the_step.lean
├── step10_verified_programs/      ── subtypes, dependent types, specs ──
│   ├── 10a_a_number_with_a_guarantee.lean
│   ├── 10b_array_access_with_a_proof.lean
│   ├── 10c_the_length_inside_the_type.lean
│   ├── 10d_write_a_specification_and_prove_it.lean
│   ├── 10e_a_sorting_function_that_keeps_its_elemen.lean
│   └── 10f_nothing_was_skipped_check_the_axioms.lean
├── step11_proof_assistant_how_lean_checks_proofs/ ── calc, #print, axioms, kernel ──
│   ├── 11a_a_paper_style_proof_checked_line_by_line.lean
│   ├── 11b_what_a_tactic_proof_really_is.lean
│   ├── 11c_check_a_proof_someone_else_wrote.lean
│   ├── 11d_lean_finds_the_bug_in_an_obvious_claim.lean
│   ├── 11e_what_do_you_have_to_trust.lean
│   └── 11f_make_unfinished_proofs_fail_the_build.lean
```

### Setup

```bash
# Install elan (the Lean version manager) — it installs lean and lake
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh

./build.sh      # check every file
./run_all.sh    # run the step 6 programs
```

### Run your own edits in the browser

Opened as a file, `index.html` shows the output captured when the lab was built. To have **▶ Run** check whatever is in the editor, start the local runner and open the lab from it:

```bash
./serve.sh                      # needs python3 and lean
# open http://127.0.0.1:8765/lean/
```

Each file opens with its saved output next to the code. Without the runner (for example on the GitHub Pages site), **▶ Run** switches to **live mode**: the official Lean playground (live.lean-lang.org, Lean 4.36.0) takes over the editor and output area, with your code on the left and Lean's output on the right, updating as you type. **← Back to lesson** returns.

The badge next to Run then says **● live**: every Run sends the editor's code to your own `lean` (`lean --json`, plus `lean --run` for files with a `main`) and shows its messages, the goals after each tactic and the program output. The runner listens only on 127.0.0.1 and accepts requests only from its own page, because a Lean program can do anything your account can.

No Mathlib is needed: everything uses Lean's core library. In VS Code install the **Lean 4** extension; the infoview shows each line's result, the goals of a proof and the errors as you type. Or paste a file into https://live.lean-lang.org.

---

## Step 1 — First Steps

*#eval, #check, def*

**Lean's official site:** [lean-lang.org](https://lean-lang.org/) — install guide, documentation, books and the online playground.

**The problem.** Programs have bugs that tests miss: a test checks a few inputs, but a bug can hide in the input nobody tried. In maths class, a proof covers *every* case — but nobody checks your proof except a tired teacher.

**The idea.** **Lean** is two things in one: a functional **programming language** (you write and run programs) and a **proof assistant** (you write proofs, and the computer checks every step). Everything in Lean is an **expression**, and every expression has a **type**. `#eval` runs an expression; `#check` shows its type.

**Think of it like this.** Lean is a calculator that also grades your homework. Type `2 + 3` and it answers `5`. Type a proof and it says ✓ or points at the exact line that is wrong.

| Word | Meaning |
|---|---|
| Expression | Any piece of code that has a value: `2 + 3`, `"hi"`, `double 4`. |
| Type | What kind of value it is: `Nat` (0, 1, 2 …), `String`, `Bool`. Written after a colon: `42 : Nat`. |
| `#eval` | A command: compute this expression and show the result. |
| `#check` | A command: show the type of this expression, without running it. |
| `def` | Give a name to a value or a function. |
| Infoview | The panel next to the code (in VS Code or the web editor) where Lean shows results, types, errors and proof goals. In this lab it is the right-hand panel. |

> Lean files end in `.lean`. In VS Code (with the Lean 4 extension) or at live.lean-lang.org, the result of each line appears in the infoview as soon as you type: no compile button. Every card here has an **Open in the Lean playground** button so you can try it.

| File | What it shows |
|---|---|
| [`01a_run_your_first_expression.lean`](step1_first_steps/01a_run_your_first_expression.lean) | Four `#eval` commands: arithmetic, joining two strings with `++`, whole-number division and remainder. |
| [`01b_ask_for_a_type_with_check.lean`](step1_first_steps/01b_ask_for_a_type_with_check.lean) | Asks Lean for the type of five expressions, without running them. |
| [`01c_name_a_value_and_a_function_with_def.lean`](step1_first_steps/01c_name_a_value_and_a_function_with_def.lean) | Defines a named value `greeting` and a function `double`, then uses them. |
| [`01d_let_lean_work_out_the_type.lean`](step1_first_steps/01d_let_lean_work_out_the_type.lean) | Defines two things without writing the result type; Lean infers it. |
| [`01e_local_names_and_string_interpolation.lean`](step1_first_steps/01e_local_names_and_string_interpolation.lean) | Uses `let` for a local name inside a function, and `s!"..."` to put values into a string. |
| [`01f_read_an_error_message.lean`](step1_first_steps/01f_read_an_error_message.lean) | Calls `double` with a `String` instead of a `Nat`, on purpose. |

**Check yourself.** What is the difference between `#eval` and `#check`? — *`#eval` computes the value (`2 + 3` → `5`). `#check` only tells you the type (`2 + 3 : Nat`), without computing.*

**In one sentence:** In Lean everything is an expression with a type; `#eval` runs it, `#check` shows its type.

---

## Step 2 — Functions and Types

*Nat, Int, fun, →*

**The problem.** In many languages you find out that a value has the wrong kind only when the program crashes. And a function that works on lists of numbers has to be written again for lists of strings.

**The idea.** In Lean every function has a type like `Nat → Nat → Nat`: "give me two `Nat`s and I give back a `Nat`". Functions are values: you can pass them to other functions and create them on the spot with `fun`. A **type variable** like `α` lets one function work for every type.

**Think of it like this.** A function type is a plug shape. `Nat → String` only fits a socket that gives a `Nat`, and produces a `String`. Lean refuses to plug the wrong shape in, before anything runs.

| Word | Meaning |
|---|---|
| `Nat` | Natural numbers 0, 1, 2 … No negatives: `3 - 5 = 0`. |
| `Int` | Integers, with negatives: `(3 : Int) - 5 = -2`. |
| `Float`, `Bool`, `Char`, `String` | Decimals, true/false, one character, text. |
| `A → B` | The type of functions from `A` to `B`. `A → B → C` takes two arguments. |
| `fun x => …` | A function without a name (a lambda). `(· + 1)` is a short form. |
| Higher-order function | A function that takes or returns a function, like `List.map`. |
| `α`, `{α : Type}` | A type variable; curly braces mean Lean fills it in by itself (implicit). |

| File | What it shows |
|---|---|
| [`02a_the_basic_types.lean`](step2_functions_and_types/02a_the_basic_types.lean) | Evaluates one example of each basic type. |
| [`02b_functions_with_several_arguments.lean`](step2_functions_and_types/02b_functions_with_several_arguments.lean) | Defines `add` with two arguments, then gives it only one argument. |
| [`02c_functions_without_a_name.lean`](step2_functions_and_types/02c_functions_without_a_name.lean) | Creates functions on the spot with `fun x => …` and the shorter `(· + 1)`. |
| [`02d_functions_that_take_functions.lean`](step2_functions_and_types/02d_functions_that_take_functions.lean) | `twice` takes a function `f` and applies it two times. |
| [`02e_one_function_for_every_type.lean`](step2_functions_and_types/02e_one_function_for_every_type.lean) | Writes functions with a type variable `α`, so they work for any type. |
| [`02f_decide_with_if_then_else.lean`](step2_functions_and_types/02f_decide_with_if_then_else.lean) | Chooses between three answers with `if … then … else`. |

**Check yourself.** Why is `3 - 5` equal to `0` in Lean? — *Without a type annotation the numbers are `Nat`, which has no negatives, so subtraction stops at 0. Write `(3 : Int) - 5` to get `-2`.*

**In one sentence:** Types describe the shape of every value and function; `→` is the arrow from input to output.

---

## Step 3 — Structures and Inductive Types

*structure, inductive, match*

**The problem.** Real data is more than single numbers: a point has x and y; a shape is a circle *or* a rectangle; a search may find something *or* nothing. Using `-1` for "not found" or forgetting one kind of shape are classic bugs.

**The idea.** A **structure** groups named fields (a point = x and y). An **inductive type** lists every possible form a value can have (a shape is either `circle r` or `rect w h`). **Pattern matching** with `match` handles each form, and Lean checks that you did not forget one.

**Think of it like this.** A structure is a form with fixed boxes to fill. An inductive type is a multiple-choice question: the answer is exactly one of the listed options, and `match` must say what to do for every option.

| Word | Meaning |
|---|---|
| `structure` | A type with named fields: `structure Point where x : Float  y : Float`. |
| Constructor | A way to build a value: `{ x := 1, y := 2 }`, `⟨1, 2⟩`, `Shape.circle 3`. |
| `inductive` | A type defined by the list of its constructors. |
| `match … with` | Look at which constructor a value was built with, and take its pieces out. |
| `Option α` | `some x` (there is a value) or `none` (there is not). Replaces null and `-1`. |
| `deriving Repr` | Asks Lean to write the code that prints the type, so `#eval` can show it. |
| Namespace | `def Point.add` lives in `Point`, so `p.add q` works. |

| File | What it shows |
|---|---|
| [`03a_group_fields_with_a_structure.lean`](step3_structures_and_inductive_types/03a_group_fields_with_a_structure.lean) | Defines `Point` with two fields and builds points in two ways. |
| [`03b_functions_on_a_structure_dot_notation.lean`](step3_structures_and_inductive_types/03b_functions_on_a_structure_dot_notation.lean) | Defines functions named `Point.add` and `Point.norm`, and calls them as `p.add p` and `p.norm`. |
| [`03c_list_every_case_an_enumeration.lean`](step3_structures_and_inductive_types/03c_list_every_case_an_enumeration.lean) | Defines a type with exactly seven values, and a function that matches on them. |
| [`03d_cases_that_carry_data.lean`](step3_structures_and_inductive_types/03d_cases_that_carry_data.lean) | A `Shape` is a circle with a radius *or* a rectangle with width and height. |
| [`03e_maybe_a_value_option.lean`](step3_structures_and_inductive_types/03e_maybe_a_value_option.lean) | `safeDiv` returns `some answer` or `none` when dividing by zero; `explain` handles both. |
| [`03f_forget_a_case_and_lean_tells_you.lean`](step3_structures_and_inductive_types/03f_forget_a_case_and_lean_tells_you.lean) | Adds a `triangle` case to `Shape` but does not handle it in `area`. |

**Check yourself.** Why is `Option Nat` safer than returning `-1` for "not found"? — *The type forces whoever calls the function to handle `none`. With `-1` they can forget and use it as a real number.*

**In one sentence:** Structures group data, inductive types list every case, and `match` must handle all of them.

---

## Step 4 — Recursion and Lists

*recursion, List, map/filter*

**The problem.** Lean has no `for` loop inside pure functions and no variables that change. So how do you add up a list or compute a factorial?

**The idea.** With **recursion**: a function that calls itself on a smaller input. A list is either empty `[]` or a first element followed by the rest `x :: xs`, so a function on lists has two cases. Lean checks that every recursive function **terminates**, because a function that never ends could "prove" anything.

**Think of it like this.** Counting a stack of plates: if there are no plates, the answer is 0. Otherwise, take one plate off, count the rest the same way, and add 1.

| Word | Meaning |
|---|---|
| Recursion | A function that uses itself on a smaller input. |
| Base case | The smallest input, answered directly: `0` or `[]`. |
| `x :: xs` | A list with first element `x` and the rest `xs`. |
| `map` / `filter` / `foldl` | Change every element / keep some elements / combine all elements into one value. |
| Termination | The guarantee that the function finishes. Lean checks it, usually automatically. |
| `partial def` | Skip the termination check; the function can then not be used in proofs. |
| Tail recursion | The recursive call is the last thing done; it runs like a loop, without using stack. |

| File | What it shows |
|---|---|
| [`04a_a_recursive_function_on_numbers.lean`](step4_recursion_and_lists/04a_a_recursive_function_on_numbers.lean) | Factorial: `fact 0 = 1`, and `fact (n+1) = (n+1) * fact n`. |
| [`04b_lists_build_and_take_apart.lean`](step4_recursion_and_lists/04b_lists_build_and_take_apart.lean) | Builds a list and uses the basic list functions. |
| [`04c_recursion_on_lists.lean`](step4_recursion_and_lists/04c_recursion_on_lists.lean) | Writes `sum` and `length` ourselves, with the two list cases. |
| [`04d_map_filter_and_fold.lean`](step4_recursion_and_lists/04d_map_filter_and_fold.lean) | Keeps the even numbers, squares every number, adds them all, then chains the three. |
| [`04e_lean_checks_that_functions_end.lean`](step4_recursion_and_lists/04e_lean_checks_that_functions_end.lean) | `loop` calls itself on a *bigger* number and is rejected. `countdown` is accepted with `partial`. |
| [`04f_fast_recursion_with_a_helper.lean`](step4_recursion_and_lists/04f_fast_recursion_with_a_helper.lean) | Fibonacci twice: the direct version, and a version that carries the last two numbers in a helper `go`. |

**Check yourself.** Why does Lean refuse `def loop (n : Nat) : Nat := loop (n + 1)`? — *It never ends. A non-ending function would let you claim any value has any property, so proofs would mean nothing.*

**In one sentence:** Recursion replaces loops: a base case, and a step on a smaller input that Lean can see gets smaller.

---

## Step 5 — Type Classes

*instance, class, deriving*

**The problem.** `+` works on `Nat`, `Int` and `Float`, and `toString` works on almost everything. But your new `Point` type knows nothing: you cannot print it with `s!` or add two points with `+`.

**The idea.** A **type class** is a named set of operations, like `Add` (has `+`) or `ToString` (can become text). An **instance** says how a specific type provides them. When you write `p + q`, Lean finds the `Add Point` instance by itself.

**Think of it like this.** A type class is a job description ("can add"), and an instance is a person hired for it ("this is how Point adds"). Code that needs "someone who can add" accepts any type that has the job.

| Word | Meaning |
|---|---|
| Type class | A set of operations a type can provide: `ToString`, `Add`, `BEq`, `Repr`. |
| Instance | How one particular type provides them: `instance : Add Point where add := …`. |
| `deriving` | Let Lean write a standard instance for you (`Repr`, `BEq`, `Hashable` …). |
| `[Add α]` | In a function signature: "works for any `α` that has an `Add` instance". |
| Instance search | Lean finding the right instance automatically when you use an operation. |

| File | What it shows |
|---|---|
| [`05a_type_classes_you_already_used.lean`](step5_type_classes/05a_type_classes_you_already_used.lean) | Uses `toString` and `+` on several types, and looks at their types. |
| [`05b_teach_lean_to_print_your_type.lean`](step5_type_classes/05b_teach_lean_to_print_your_type.lean) | Writes a `ToString Point` instance, so points can be turned into text. |
| [`05c_give_your_type_a.lean`](step5_type_classes/05c_give_your_type_a.lean) | Writes an `Add Point` instance, so `+` works on points. |
| [`05d_free_instances_with_deriving.lean`](step5_type_classes/05d_free_instances_with_deriving.lean) | Asks Lean to write `Repr` (printing) and `BEq` (`==`) for `Color`. |
| [`05e_one_function_every_type_with.lean`](step5_type_classes/05e_one_function_every_type_with.lean) | `total` adds up a list of any type that has `+` and a zero. |
| [`05f_write_your_own_class.lean`](step5_type_classes/05f_write_your_own_class.lean) | Defines a class `HasArea` with one operation, and instances for two shapes. |

**Check yourself.** What does `[Add α]` in a signature mean? — *The function works for any type `α`, as long as Lean can find an `Add α` instance when it is called.*

**In one sentence:** Type classes let `+`, `==` and `toString` work on your own types, and let one function work on every type that has them.

---

## Step 6 — Real Programs with IO

*main, do, lean --run*

**The problem.** Pure functions always give the same output for the same input, which is great for proofs. But a real program must print, read input and react to the outside world, and those things are not the same every time.

**The idea.** Effects live in the type: an `IO Unit` is a *recipe* for actions (print, read), not the actions themselves. `main : IO Unit` is the recipe the computer runs. Inside a **`do` block** you write steps one after another, and you even get `let mut` and `for` loops.

**Think of it like this.** A pure function is a calculator: same buttons, same answer. An `IO` value is a to-do list for a robot. Writing the list changes nothing; the robot (the runtime) carries it out when you run `main`.

| Word | Meaning |
|---|---|
| `IO α` | An action that may do input/output and produces an `α`. |
| `main` | The entry point: `def main : IO Unit` or `def main (args : List String) : IO Unit`. |
| `do` | A block of steps run in order. |
| `←` | Run an action and take its result: `let line ← stdin.getLine`. |
| `let mut` / `for` | Local variables you may change and loops — allowed inside `do`. |
| `lean --run file.lean` | Compile and run a file's `main` in one command. |
| `lake` | Lean's build tool: `lake new hello`, `lake build`, `lake exe hello`. |

> The programs in this step run with `lean --run file.lean` (the output shown was captured that way). For a real project use **lake**: `lake new hello` creates a project, `lake build` compiles it to a fast native program in `.lake/build/bin/`.

| File | What it shows |
|---|---|
| [`06a_hello_world_as_a_real_program.lean`](step6_real_programs_with_io/06a_hello_world_as_a_real_program.lean) | A complete program: `main` prints one line. Run with `lean --run hello.lean`. |
| [`06b_several_steps_with_do.lean`](step6_real_programs_with_io/06b_several_steps_with_do.lean) | A `do` block with several actions, a pure `let` and an action result taken with `←`. |
| [`06c_loops_and_mutable_variables.lean`](step6_real_programs_with_io/06c_loops_and_mutable_variables.lean) | Adds 1 to 5 with a `for` loop and a variable that changes. |
| [`06d_read_input_from_the_user.lean`](step6_real_programs_with_io/06d_read_input_from_the_user.lean) | Reads one line from the keyboard and answers. (The run here typed `Ada`.) |
| [`06e_command_line_arguments.lean`](step6_real_programs_with_io/06e_command_line_arguments.lean) | `main` receives the command-line arguments as a list of strings. (Run as `lean --run sum.lean 3 4 5`.) |
| [`06f_handle_errors_with_try_and_catch.lean`](step6_real_programs_with_io/06f_handle_errors_with_try_and_catch.lean) | `parseAge` fails with `throw` on bad input; `main` catches the error and goes on. |

**Check yourself.** What is the difference between `let x := e` and `let x ← e` in a `do` block? — *`:=` names a pure value. `←` runs the action `e` (e.g. reading a line) and names its result.*

**In one sentence:** Pure functions compute, `IO` actions talk to the world, and `do` notation lets you write them step by step.

---

## Step 7 — Propositions and Proofs

*Prop, theorem, rfl, decide*

**The problem.** A test can show that `double 2 = 4`. It can never show that `double n = n + n` for *every* `n`: there are infinitely many. We need a way to state facts and have the computer check a proof of them.

**The idea.** **Propositions are types.** A statement such as `2 + 2 = 4` is a type in `Prop`, and a **proof** is a value of that type. Writing `theorem name : statement := proof` asks Lean to check that the proof really has that type. If it type-checks, it is proved. This idea is called **Curry–Howard**.

**Think of it like this.** A statement is a locked box with a certain shape of keyhole, and a proof is a key. Lean does not trust your word; it tries the key. If it fits (type-checks), the box opens.

| Word | Meaning |
|---|---|
| `Prop` | The type of statements (propositions). `2 + 2 = 4 : Prop`. |
| Proof | A value whose type is the statement. If you can build it, the statement is true. |
| `theorem` / `example` | A named proof / an unnamed one (just to check). |
| `rfl` | "Both sides compute to the same thing." Proves `2 + 2 = 4`. |
| `decide` | Lets Lean decide a statement by computing, for things like `10 < 20` or `3 ∣ 12`. |
| `∧` `∨` `→` `¬` | And, or, implies, not. A proof of `p ∧ q` is a pair; a proof of `p → q` is a function. |

| File | What it shows |
|---|---|
| [`07a_statements_are_types.lean`](step7_propositions_and_proofs/07a_statements_are_types.lean) | Asks for the type of a few statements, true and false. |
| [`07b_your_first_theorem_rfl.lean`](step7_propositions_and_proofs/07b_your_first_theorem_rfl.lean) | Proves four equalities with `rfl`: both sides compute to the same value. |
| [`07c_let_lean_decide.lean`](step7_propositions_and_proofs/07c_let_lean_decide.lean) | Proves comparisons, divisibility and even a statement about all `x < 5` by computation. |
| [`07d_a_false_claim_cannot_be_proved.lean`](step7_propositions_and_proofs/07d_a_false_claim_cannot_be_proved.lean) | Tries to prove `2 + 2 = 5` two ways. Both fail. |
| [`07e_and_or_implies_proofs_as_values.lean`](step7_propositions_and_proofs/07e_and_or_implies_proofs_as_values.lean) | Proves three logic facts by building the proof directly: a pair, a choice, a function call. |
| [`07f_prove_facts_about_your_own_code.lean`](step7_propositions_and_proofs/07f_prove_facts_about_your_own_code.lean) | States that `double` distributes over `+` for *all* `a` and `b`, and proves it. |

**Check yourself.** What is a proof of `p → q`, as a value? — *A function: give it a proof of `p` and it returns a proof of `q`.*

**In one sentence:** A statement is a type and a proof is a value of that type; if Lean accepts the value, the statement is true.

---

## Step 8 — Tactics

*by, intro, exact, rw, simp, omega*

**The problem.** Building proof terms by hand like `⟨h.2, h.1⟩` gets hard fast. For a long proof you want to work like on paper: "assume this, now it is enough to show that …".

**The idea.** After `by` you write **tactics**: commands that change the **goal** (what is left to prove) step by step. Lean shows the current goal after every line: the **hypotheses** you may use above, and the target after `⊢`. A proof is done when no goals are left. In this step, press Run to see the goal after each tactic.

**Think of it like this.** A tactic proof is a GPS route. The goal panel says where you are and where you must get to; each tactic is one turn; "no goals" means you have arrived.

| Word | Meaning |
|---|---|
| Goal | What is left to prove: hypotheses on top, `⊢ target` at the bottom. |
| `intro h` | For a goal `p → q`: assume `p` (named `h`), now prove `q`. |
| `exact e` | Finish the goal with the term `e`, which has exactly the goal's type. |
| `apply f` | Use `f : a → b` on a goal `b`; the new goal is `a`. |
| `constructor` | Split a goal `p ∧ q` into two goals: `p`, then `q`. |
| `rcases h with a | b` | Split a hypothesis `h : p ∨ q` into two cases. |
| `rw [h]` | Rewrite: replace the left side of the equation `h` by its right side in the goal. |
| `simp` / `omega` | Automatic: simplify with known facts / solve linear arithmetic on `Nat` and `Int`. |

> Type `⊢` as `\|-`, `→` as `\to`, `∧` as `\and`. The dot `·` (type `\.`) focuses on one goal when there are several.

| File | What it shows |
|---|---|
| [`08a_constructor_and_exact.lean`](step8_tactics/08a_constructor_and_exact.lean) | Proves `p ∧ q` from `hp : p` and `hq : q`, one tactic per line. |
| [`08b_intro_and_apply.lean`](step8_tactics/08b_intro_and_apply.lean) | Chains two implications: from `p → q` and `q → r`, prove `p → r`. |
| [`08c_split_cases_with_rcases.lean`](step8_tactics/08c_split_cases_with_rcases.lean) | Proves that "or" can be swapped by looking at both cases. |
| [`08d_rewrite_with_rw.lean`](step8_tactics/08d_rewrite_with_rw.lean) | Uses two equations to turn `a + 1 = c + 1` into something obviously true. |
| [`08e_let_simp_simplify.lean`](step8_tactics/08e_let_simp_simplify.lean) | `simp` uses hundreds of known facts (like `xs ++ [] = xs`, `a + 0 = a`) to simplify the goal. |
| [`08f_arithmetic_with_omega.lean`](step8_tactics/08f_arithmetic_with_omega.lean) | `omega` solves goals with `+`, `-`, `<`, `≤`, `%` and multiplication by constants on `Nat` and `Int`. |
| [`08g_when_a_tactic_fails.lean`](step8_tactics/08g_when_a_tactic_fails.lean) | Tries to prove `p ∧ q` with only `hp : p`. The second part cannot be done. |

**Check yourself.** After `constructor` on the goal `p ∧ q`, how many goals are there? — *Two: first `p`, then `q`. Each must be closed, often with `·` bullets.*

**In one sentence:** A tactic proof is a conversation with Lean: look at the goal, choose a tactic, repeat until no goals are left.

---

## Step 9 — Induction

*induction, ih, recursive proofs*

**The problem.** `decide` checks finitely many cases, and `omega` only knows arithmetic. To prove something about *every* `n`, or about a recursive function like `mySum`, you need a new idea.

**The idea.** **Induction** mirrors recursion. Prove the statement for `0` (base case), then prove: if it holds for `k` (the **induction hypothesis** `ih`), it holds for `k + 1`. Together they cover every number. For lists: prove it for `[]`, and for `x :: xs` assuming it for `xs`.

**Think of it like this.** Dominoes: show the first one falls, and show every domino knocks over the next one. Then you know they all fall, without watching each one.

| Word | Meaning |
|---|---|
| Induction | Prove P 0, and P k → P (k + 1); then P n holds for all n. |
| Base case | `zero` for numbers, `nil` (`[]`) for lists. |
| Step case | `succ k` for numbers, `cons x xs` for lists. |
| `ih` | The induction hypothesis: the statement for the smaller value, given to you for free. |
| `induction n with` | Starts an induction; `| zero => …` and `| succ k ih => …` handle the two cases. |
| `simp [f]` | Simplify and also unfold the definition of `f`. |

| File | What it shows |
|---|---|
| [`09a_your_first_induction.lean`](step9_induction/09a_your_first_induction.lean) | Proves `0 + n = n` for every `n` by induction. |
| [`09b_prove_a_recursive_function_correct.lean`](step9_induction/09b_prove_a_recursive_function_correct.lean) | Proves Gauss's formula: `1 + 2 + … + n` times 2 equals `n(n+1)`, for every `n`. |
| [`09c_induction_on_lists.lean`](step9_induction/09c_induction_on_lists.lean) | Proves that our `myLength` from step 4 always agrees with the library's `List.length`. |
| [`09d_length_of_two_joined_lists.lean`](step9_induction/09d_length_of_two_joined_lists.lean) | Proves that joining two lists adds their lengths. |
| [`09e_use_a_lemma_in_the_step.lean`](step9_induction/09e_use_a_lemma_in_the_step.lean) | Proves that factorial is always positive, using the library fact `Nat.mul_pos`. |

**Check yourself.** In the step case for `n = k + 1`, what does `ih` say? — *The same statement, for `k`. You use it to prove the statement for `k + 1`.*

**In one sentence:** Induction is recursion for proofs: a base case, and a step that uses the claim for the smaller case.

---

## Step 10 — Verified Programs

*subtypes, dependent types, specs*

**The problem.** Tests and comments say "this index is in range" or "the result is sorted", but nothing enforces it. In Lean, programs and proofs live in the same language, so the promise can be part of the program.

**The idea.** Put the facts in the types. A **subtype** `{ n : Nat // n > 0 }` holds a number *and* a proof that it is positive. An array access `a[i]` needs a proof that `i < a.size`. A **dependent type** like `Vec α n` has its length in the type. And a **specification** is a theorem about your function.

**Think of it like this.** A parcel that only the right address can receive: the type is the address label, the proof is the ID you show at the door. Without the proof, Lean does not hand over the value.

| Word | Meaning |
|---|---|
| Subtype | `{ x : T // P x }`: a value together with a proof that `P` holds for it. |
| `a[i]` | Array access that needs a proof `i < a.size`; `a[i]?` returns an `Option`, `a[i]!` may panic. |
| Dependent type | A type that mentions a value: `Vec α 3` is a vector of exactly 3 elements. |
| Specification | A theorem that says what a function must do. |
| `split` | A tactic that splits a goal containing `if … then … else` into the two cases. |
| `#print axioms` | Shows what a proof depends on. No `sorryAx` means nothing was skipped. |

| File | What it shows |
|---|---|
| [`10a_a_number_with_a_guarantee.lean`](step10_verified_programs/10a_a_number_with_a_guarantee.lean) | `Pos` is a number together with a proof it is positive. `5` works; `0` is rejected. |
| [`10b_array_access_with_a_proof.lean`](step10_verified_programs/10b_array_access_with_a_proof.lean) | Three ways to read an array: with a proof, with `?` (gives an `Option`), with `!` (may panic). |
| [`10c_the_length_inside_the_type.lean`](step10_verified_programs/10c_the_length_inside_the_type.lean) | `Vec α n` is a list whose length `n` is part of its type. |
| [`10d_write_a_specification_and_prove_it.lean`](step10_verified_programs/10d_write_a_specification_and_prove_it.lean) | Two theorems that together say what `maxOf` means: it is at least `a`, and it is one of its inputs. |
| [`10e_a_sorting_function_that_keeps_its_elemen.lean`](step10_verified_programs/10e_a_sorting_function_that_keeps_its_elemen.lean) | Insertion sort, and a proof that it never loses or adds elements (the length stays the same). |
| [`10f_nothing_was_skipped_check_the_axioms.lean`](step10_verified_programs/10f_nothing_was_skipped_check_the_axioms.lean) | Compares a real proof with one that uses `sorry` (a placeholder for "prove later"). |

**Check yourself.** Why does `Vec.head` need no case for the empty vector? — *Its type is `Vec α (n + 1) → α`, so an empty vector (length 0) can never be passed in. Lean knows the case is impossible.*

**In one sentence:** In Lean the program and its proof ship together: the types state the promise and the checker enforces it.

---

## Step 11 — Proof Assistant: How Lean Checks Proofs

*calc, #print, axioms, kernel*

**The problem.** A proof on paper is only as good as the person checking it. Steps get skipped ("clearly …"), and famous published proofs have turned out to be wrong years later. If a computer checks the proof, why should we trust the computer?

**The idea.** A **proof assistant** does two jobs. You *write* the proof with its help (tactics, goals, automation), and it *checks* every step. The tactics you write are turned into a **proof term**, and a small, separate program called the **kernel** checks that term. Only the kernel has to be trusted, together with a short list of **axioms** that `#print axioms` shows for every theorem.

**Think of it like this.** A student (the tactics) can be as clever or lazy as they like when writing the answer; the exam is graded by a strict, simple examiner (the kernel) who checks every line against the rules. You only need to trust the examiner, not the student.

| Word | Meaning |
|---|---|
| Proof assistant | Software that helps you write proofs and checks every step: Lean, Coq/Rocq, Isabelle, Agda. |
| Proof term | The finished proof as a value (a function, a pair …) that tactics produce. `#print thm` shows it. |
| Kernel | The small core of Lean that type-checks proof terms. It is the only part you must trust. |
| `calc` | A chain of equalities, one justified step per line, like a proof on paper. |
| Axiom | A statement accepted without proof. Lean's standard ones: `propext`, `Classical.choice`, `Quot.sound`. |
| `#print axioms` | Lists the axioms a theorem depends on. `sorryAx` means a step was skipped. |
| `native_decide` | Decides by running compiled code: fast, but you also trust the compiler (it shows up as an extra axiom). |
| `warningAsError` | An option that turns warnings, such as "declaration uses sorry", into errors. |

> Big proofs checked this way include the Four Colour Theorem and the Kepler conjecture (in other proof assistants), and in Lean the Liquid Tensor Experiment and the whole Mathlib library. Industry uses the same idea for compilers, cryptography and cloud services.

| File | What it shows |
|---|---|
| [`11a_a_paper_style_proof_checked_line_by_line.lean`](step11_proof_assistant_how_lean_checks_proofs/11a_a_paper_style_proof_checked_line_by_line.lean) | Proves (a + b)² = a² + 2ab + b² as a `calc` chain: each line is one step with its own justification, like on paper. |
| [`11b_what_a_tactic_proof_really_is.lean`](step11_proof_assistant_how_lean_checks_proofs/11b_what_a_tactic_proof_really_is.lean) | Proves two theorems with tactics, then prints the proof terms the tactics built. |
| [`11c_check_a_proof_someone_else_wrote.lean`](step11_proof_assistant_how_lean_checks_proofs/11c_check_a_proof_someone_else_wrote.lean) | Uses two library theorems as proofs, and then tries to use the theorem about `+` to prove a fact about `*`. |
| [`11d_lean_finds_the_bug_in_an_obvious_claim.lean`](step11_proof_assistant_how_lean_checks_proofs/11d_lean_finds_the_bug_in_an_obvious_claim.lean) | Claims that `n - 1 + 1 = n`, which looks obvious. Lean refuses; the fixed version adds `0 < n`. |
| [`11e_what_do_you_have_to_trust.lean`](step11_proof_assistant_how_lean_checks_proofs/11e_what_do_you_have_to_trust.lean) | Proves things four ways and asks Lean what each proof depends on. |
| [`11f_make_unfinished_proofs_fail_the_build.lean`](step11_proof_assistant_how_lean_checks_proofs/11f_make_unfinished_proofs_fail_the_build.lean) | Turns warnings into errors, so a `sorry` stops the file from compiling. |

**Check yourself.** If you trust the kernel and the axioms, do you also have to trust the tactics (like `simp` or `grind`)? — *No. Tactics only build a proof term; the kernel checks that term. A buggy tactic can fail, but it cannot make the kernel accept a false proof.*

**In one sentence:** A proof assistant helps you write proofs and then checks them with a small trusted kernel; `#print axioms` tells you exactly what a proof relies on.

