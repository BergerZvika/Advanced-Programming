# תסריט הרצאה — מעבדת Lean 4

> מסמך עזר למרצה, צמוד למעבדה `lean/index.html`, **קובץ אחרי קובץ** — באותו סדר ובאותם שמות כמו ברשימה בצד שמאל של הדף (`01a`, `01b` ...). הקוד, מספרי השורות ותשובות Lean כאן נלקחו מאותם קבצים בדיוק (`lean/stepN_*/*.lean`).

> כל הקוד הודר עם Lean אמיתי (גרסה 4.36.0); מה שמופיע כאן תחת "מה Lean עונה" הוא הפלט האמיתי. טקסט במירכאות "..." = משפטים שאפשר להגיד כמעט מילה במילה.

**איך להשתמש בדף בזמן ההרצאה:**

- בוחרים קובץ ברשימה משמאל. ההערה בראש כל קובץ (Concept / Why / Look for) היא השלד של מה שאומרים.

- **▶ Run** (או Ctrl+Enter) מציג מה ש-Lean דיווח על הקובץ: ההודעות עם מספר השורה, ובקבצי הוכחה — **המטרה אחרי כל טקטיקה**. לחיצה על הודעה קופצת לשורה בעורך.

- בקבצי שלב 6 (סימן ▶) מוצג פלט הטרמינל של `lean --run`. קבצים שנכשלים בכוונה מסומנים ✖.

- **להריץ שינויים בשידור חי:** בתיקיית `lean/` להריץ `./serve.sh` ולפתוח את http://127.0.0.1:8765/lean/. אז ליד Run מופיע **● live**, וכל Run בודק עם Lean את מה שכתוב כרגע בעורך — כולל שגיאות חדשות, מטרות ופלט תוכנית. מומלץ מאוד בהרצאה: לשנות שורה ולהראות מה Lean עונה. Reset מחזיר למקור.

- **באתר (GitHub Pages) או בלי השרת:** כל קובץ נפתח עם הפלט השמור שלו לצד הקוד. **▶ Run** עובר ל**מצב Live**: ה-Lean playground הרשמי (Lean 4.36) תופס את אזור העורך והפלט — הקוד משמאל ותשובות Lean מימין, ומתעדכנות תוך כדי הקלדה. **← Back to lesson** חוזר לשיעור.

- בטרמינל: `./build.sh` בודק את כל הקבצים, `./run_all.sh` מריץ את תוכניות שלב 6.

**הכנה לפני השיעור (5 דקות):** להתקין `elan` (מנהל הגרסאות של Lean) ואת התוסף **Lean 4** ל-VS Code, או פשוט להשתמש ב-live.lean-lang.org בדפדפן. אין צורך ב-Mathlib — כל הדוגמאות משתמשות רק ב-Lean עצמו.

---

## שלב 1 — First Steps

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**התמונה הגדולה — ששת החלקים של הקורס:**
1. **Program** — `#eval`, `def`, functions (steps 1–2)
2. **Model data** — structures, inductive types (3)
3. **Recurse** — lists and recursion (4)
4. **Generalise and run** — type classes, IO programs (5–6)
5. **Prove** — theorems, tactics, induction (7–9)
6. **Verify and trust** — verified programs, how proofs are checked (10–11)

**הבעיה:** "תוכנות מכילות באגים שבדיקות לא תופסות: טסט בודק כמה קלטים, והבאג מסתתר בקלט שאף אחד לא ניסה. במתמטיקה, הוכחה מכסה *כל* מקרה — אבל רק מורה עייף בודק אותה."

**הרעיון:** "Lean הוא שני דברים: שפת תכנות פונקציונלית — כותבים ומריצים תוכניות; ועוזר הוכחות — כותבים הוכחה והמחשב בודק כל צעד. ב-Lean הכל ביטוי, ולכל ביטוי יש טיפוס. `#eval` מריץ, `#check` מראה טיפוס."

**האתר הרשמי:** https://lean-lang.org/ — התקנה, תיעוד, ספרים חינמיים ו-playground. להראות אותו לכיתה בתחילת השיעור (בדף יש קישור בראש כל קובץ של שלב 1).

**דימוי:** "Lean הוא מחשבון שגם בודק שיעורי בית: כותבים 2+3 ומקבלים 5; כותבים הוכחה ומקבלים ✓, או חץ לשורה המדויקת שבה טעיתם."

**מילים חדשות (לכתוב על הלוח):** **Expression** · **Type** · `#eval` · `#check` · `def` · **Infoview**

> **הערה למרצה:** להראות את ה-Infoview: הפאנל הימני בדף הוא אותו פאנל שרואים ב-VS Code או ב-live.lean-lang.org. אין כפתור קומפילציה — התוצאה מופיעה תוך כדי הקלדה.

### קובץ 01a · Run your first expression

`step1_first_steps/01a_run_your_first_expression.lean`

```lean
31 | #eval 2 + 3 * 4
32 | #eval "Hello, " ++ "Lean!"
33 | #eval 10 / 3
34 | #eval 10 % 3
```

**מה Lean עונה:**

```
line 31:  14
line 32:  "Hello, Lean!"
line 33:  3
line 34:  1
```

**מה להגיד:** "כל שורה עם `#eval` מקבלת תשובה משלה בפאנל. שימו לב ש-`10 / 3` נותן 3 — אלה מספרים טבעיים, אז החילוק מעגל למטה. נחזור לזה כשנדבר על טיפוסים."

### קובץ 01b · Ask for a type with #check

`step1_first_steps/01b_ask_for_a_type_with_check.lean`

```lean
15 | #check 42
16 | #check "hi"
17 | #check true
18 | #check 2 + 2 = 4
19 | #check Nat.add
```

**מה Lean עונה:**

```
line 15:  42 : Nat
line 16:  "hi" : String
line 17:  Bool.true : Bool
line 18:  2 + 2 = 4 : Prop
line 19:  Nat.add : Nat → Nat → Nat
```

**מה להגיד:** "`#check` לא מריץ — רק אומר מה הטיפוס. שימו לב לשתי השורות האחרונות: `2 + 2 = 4` הוא ביטוי מטיפוס `Prop` — טענה. ו-`Nat.add` הוא פונקציה: החץ `→` אומר 'מקבל ומחזיר'. בשלב 7 נראה שטענות הן טיפוסים, וזה הבסיס להוכחות."

### קובץ 01c · Name a value and a function with def

`step1_first_steps/01c_name_a_value_and_a_function_with_def.lean`

```lean
14 | def greeting : String := "Hello"
15 | 
16 | def double (n : Nat) : Nat := n * 2
17 | 
18 | #eval greeting
19 | #eval double 21
20 | #check double
```

**מה Lean עונה:**

```
line 18:  "Hello"
line 19:  42
line 20:  double (n : Nat) : Nat
```

**מה להגיד:** "המבנה: `def` שם, פרמטרים בסוגריים עם טיפוס, נקודתיים וטיפוס התוצאה, ואז `:=` והגוף. קריאה לפונקציה — בלי סוגריים ופסיקים: `double 21`. זה נראה מוזר בהתחלה, ומהר מאוד מתרגלים."

### קובץ 01d · Let Lean work out the type

`step1_first_steps/01d_let_lean_work_out_the_type.lean`

```lean
14 | def answer := 6 * 7
15 | #check answer
16 | 
17 | def shout (s : String) := s.toUpper ++ "!"
18 | #eval shout "lean"
19 | #check shout
```

**מה Lean עונה:**

```
line 15:  answer : Nat
line 18:  "LEAN!"
line 19:  shout (s : String) : String
```

**מה להגיד:** "אפשר לוותר על טיפוס התוצאה ו-Lean יסיק אותו. בפועל — כותבים טיפוסים לפונקציות, זה תיעוד שהמחשב בודק. שימו לב לנקודה: `s.toUpper` זה `String.toUpper s`."

### קובץ 01e · Local names and string interpolation

`step1_first_steps/01e_local_names_and_string_interpolation.lean`

```lean
13 | def describe (name : String) (age : Nat) : String :=
14 |   let nextYear := age + 1
15 |   s!"{name} is {age}, next year {nextYear}"
16 | 
17 | #eval describe "Ada" 36
```

**מה Lean עונה:**

```
line 17:  "Ada is 36, next year 37"
```

**מה להגיד:** "`let` נותן שם מקומי. `s!` עם סוגריים מסולסלים — כמו f-string בפייתון. שימו לב לרווחים: גוף הפונקציה מוזח, Lean רגיש להזחה כמו פייתון."

### קובץ 01f · Read an error message

`step1_first_steps/01f_read_an_error_message.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
15 | def double (n : Nat) : Nat := n * 2
16 | 
17 | #eval double "four"
```

**שגיאה בשורה 17:**

```
Application type mismatch: The argument
  "four"
has type
  String
but is expected to have type
  Nat
in the application
  double "four"
```

**מה להגיד:** "עושים טעות בכוונה. ההודעה אומרת בדיוק מה ציפה ומה קיבל, ומסמנת את המקום המדויק. ב-Lean שגיאות הן לא אויב — הן הדרך שבה המערכת מסבירה לנו. בעוד כמה שלבים, שגיאה בהוכחה תיראה בדיוק כך."

**סוף שלב 1:** "ב-Lean הכל ביטוי עם טיפוס; `#eval` מריץ, `#check` מראה טיפוס."

**שאלה לכיתה:** "מה ההבדל בין `#eval` ל-`#check`?" (`#eval` מחשב את הערך (`2 + 3` ← `5`); `#check` רק אומר את הטיפוס (`2 + 3 : Nat`) בלי לחשב.)

---

## שלב 2 — Functions and Types

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "בהרבה שפות מגלים שערך הוא מהסוג הלא נכון רק כשהתוכנית קורסת. ופונקציה שעובדת על רשימת מספרים צריך לכתוב שוב לרשימת מחרוזות."

**הרעיון:** "לכל פונקציה ב-Lean יש טיפוס כמו `Nat → Nat → Nat`. פונקציות הן ערכים — מעבירים אותן לפונקציות אחרות ויוצרים אותן במקום עם `fun`. משתנה טיפוס `α` נותן פונקציה אחת לכל הטיפוסים."

**דימוי:** "טיפוס של פונקציה הוא צורת תקע: `Nat → String` נכנס רק לשקע שנותן `Nat`, ומוציא `String`. Lean לא מסכים לחבר צורה לא נכונה — עוד לפני שמשהו רץ."

**מילים חדשות (לכתוב על הלוח):** `Nat` · `Int` · `Float`, `Bool`, `Char`, `String` · `A → B` · `fun x => …` · **Higher-order function** · `α`, `{α : Type}`

### קובץ 02a · The basic types

`step2_functions_and_types/02a_the_basic_types.lean`

```lean
27 | #eval 3 - 5
28 | #eval (3 : Int) - 5
29 | #eval 7.0 / 2
30 | #eval 'L'
31 | #eval "Lean".length
32 | #eval true && !false
```

**מה Lean עונה:**

```
line 27:  0
line 28:  -2
line 29:  3.500000
line 30:  'L'
line 31:  4
line 32:  true
```

**מה להגיד:** "הדוגמה הכי חשובה: `3 - 5` נותן 0, כי ב-`Nat` אין שליליים. עם `(3 : Int)` מקבלים `-2`. התחביר `(x : T)` אומר ל-Lean באיזה טיפוס אנחנו מתכוונים. זו מלכודת קלאסית."

### קובץ 02b · Functions with several arguments

`step2_functions_and_types/02b_functions_with_several_arguments.lean`

```lean
14 | def add (a b : Nat) : Nat := a + b
15 | 
16 | #check add
17 | #check add 1
18 | #eval add 1 2
19 | 
20 | def inc := add 1
21 | #eval inc 41
```

**מה Lean עונה:**

```
line 16:  add (a b : Nat) : Nat
line 17:  add 1 : Nat → Nat
line 18:  3
line 21:  42
```

**מה להגיד:** "`add 1` הוא לא שגיאה — זו פונקציה חדשה שמחכה לארגומנט השני. זה currying. ככה `inc` נולד מ-`add` בלי לכתוב קוד חדש."

### קובץ 02c · Functions without a name

`step2_functions_and_types/02c_functions_without_a_name.lean`

```lean
13 | #eval (fun x => x * x) 7
14 | #eval [1, 2, 3].map (fun x => x * 10)
15 | #eval [1, 2, 3].map (· + 1)
16 | 
17 | def square : Nat → Nat := fun x => x * x
18 | #eval square 9
```

**מה Lean עונה:**

```
line 13:  49
line 14:  [10, 20, 30]
line 15:  [2, 3, 4]
line 18:  81
```

**מה להגיד:** "`fun x => ...` זו פונקציה בלי שם — lambda. הקיצור עם הנקודה `(· + 1)`: הנקודה היא המקום של הארגומנט. ו-`def square` מראה ש-`def` עם פרמטר זה בעצם שם ל-`fun`."

### קובץ 02d · Functions that take functions

`step2_functions_and_types/02d_functions_that_take_functions.lean`

```lean
12 | def twice (f : Nat → Nat) (x : Nat) : Nat := f (f x)
13 | 
14 | #eval twice (· * 3) 2
15 | #eval twice (fun n => n + 10) 0
16 | #check twice
```

**מה Lean עונה:**

```
line 14:  18
line 15:  20
line 16:  twice (f : Nat → Nat) (x : Nat) : Nat
```

**מה להגיד:** "`twice` מקבלת פונקציה ומפעילה אותה פעמיים. בטיפוס, הסוגריים סביב `Nat → Nat` אומרים: הארגומנט הראשון הוא פונקציה. `twice (· * 3) 2` → 2·3·3 = 18."

### קובץ 02e · One function for every type

`step2_functions_and_types/02e_one_function_for_every_type.lean`

```lean
14 | def identity {α : Type} (x : α) : α := x
15 | 
16 | #eval identity 5
17 | #eval identity "same"
18 | 
19 | def pairUp {α β : Type} (a : α) (b : β) : α × β := (a, b)
20 | #eval pairUp 1 "one"
21 | #check @identity
```

**מה Lean עונה:**

```
line 16:  5
line 17:  "same"
line 20:  (1, "one")
line 21:  @identity : {α : Type} → α → α
```

**מה להגיד:** "`{α : Type}` — משתנה טיפוס בסוגריים מסולסלים, כלומר Lean ממלא אותו לבד מהארגומנט. `@identity` מראה את הארגומנט הנסתר. זה generics, אבל בלי תחביר מיוחד."

### קובץ 02f · Decide with if-then-else

`step2_functions_and_types/02f_decide_with_if_then_else.lean`

```lean
12 | def sign (i : Int) : String :=
13 |   if i < 0 then "negative"
14 |   else if i = 0 then "zero"
15 |   else "positive"
16 | 
17 | #eval sign (-4)
18 | #eval sign 0
19 | #eval sign 9
```

**מה Lean עונה:**

```
line 17:  "negative"
line 18:  "zero"
line 19:  "positive"
```

**מה להגיד:** "`if` ב-Lean הוא ביטוי עם ערך, לכן `else` חובה — אחרת מה הערך? ושימו לב ל-`(-4)` בסוגריים, אחרת זה נקרא כחיסור."

**סוף שלב 2:** "טיפוסים מתארים את הצורה של כל ערך ופונקציה; החץ `→` הולך מהקלט לפלט."

**שאלה לכיתה:** "למה `3 - 5` שווה 0 ב-Lean?" (בלי ציון טיפוס המספרים הם `Nat`, שאין בו שליליים, אז החיסור נעצר ב-0. עם `(3 : Int) - 5` מקבלים `-2`.)

---

## שלב 3 — Structures and Inductive Types

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "נתונים אמיתיים הם יותר ממספר: לנקודה יש x ו-y; צורה היא עיגול *או* מלבן; חיפוש מוצא משהו *או* כלום. להחזיר `-1` כ'לא נמצא' או לשכוח סוג של צורה — באגים קלאסיים."

**הרעיון:** "`structure` מקבצת שדות עם שמות. `inductive` מונה את כל הצורות האפשריות של ערך. `match` מטפל בכל צורה — ו-Lean בודק שלא שכחנו אף אחת."

**דימוי:** "structure היא טופס עם משבצות קבועות. inductive היא שאלה אמריקאית: התשובה היא בדיוק אחת מהאפשרויות, ו-`match` חייב לומר מה לעשות בכל אחת."

**מילים חדשות (לכתוב על הלוח):** `structure` · **Constructor** · `inductive` · `match … with` · `Option α` · `deriving Repr` · **Namespace**

### קובץ 03a · Group fields with a structure

`step3_structures_and_inductive_types/03a_group_fields_with_a_structure.lean`

```lean
29 | structure Point where
30 |   x : Float
31 |   y : Float
32 |   deriving Repr
33 | 
34 | def origin : Point := { x := 0, y := 0 }
35 | def p : Point := ⟨3, 4⟩
36 | 
37 | #eval p
38 | #eval p.x
39 | #eval { p with y := 10 }
```

**מה Lean עונה:**

```
line 37:  { x := 3.000000, y := 4.000000 }
line 38:  3.000000
line 39:  { x := 3.000000, y := 10.000000 }
```

**מה להגיד:** "שתי דרכים לבנות: עם שמות שדות, או בסוגריים זוויתיים לפי הסדר (מקלידים `\<`). `{ p with y := 10 }` לא משנה את p — יוצר עותק חדש. ב-Lean ערכים לא משתנים."

### קובץ 03b · Functions on a structure: dot notation

`step3_structures_and_inductive_types/03b_functions_on_a_structure_dot_notation.lean`

```lean
13 | structure Point where
14 |   x : Float
15 |   y : Float
16 |   deriving Repr
17 | 
18 | def Point.add (a b : Point) : Point := ⟨a.x + b.x, a.y + b.y⟩
19 | def Point.norm (a : Point) : Float := Float.sqrt (a.x * a.x + a.y * a.y)
20 | 
21 | def p : Point := ⟨3, 4⟩
22 | #eval p.add p
23 | #eval p.norm
```

**מה Lean עונה:**

```
line 22:  { x := 6.000000, y := 8.000000 }
line 23:  5.000000
```

**מה להגיד:** "פונקציה בשם `Point.norm` נקראת `p.norm` — Lean מחפש בשם של הטיפוס. זה נראה כמו מתודה, אבל זו פונקציה רגילה."

### קובץ 03c · List every case: an enumeration

`step3_structures_and_inductive_types/03c_list_every_case_an_enumeration.lean`

```lean
13 | inductive Weekday where
14 |   | monday | tuesday | wednesday | thursday | friday | saturday | sunday
15 |   deriving Repr
16 | 
17 | def Weekday.isWeekend : Weekday → Bool
18 |   | .saturday => true
19 |   | .sunday   => true
20 |   | _         => false
21 | 
22 | #eval Weekday.friday.isWeekend
23 | #eval Weekday.sunday.isWeekend
```

**מה Lean עונה:**

```
line 22:  false
line 23:  true
```

**מה להגיד:** "טיפוס עם שבעה ערכים בדיוק — אי אפשר לייצר יום לא חוקי. ה-`_` תופס 'כל השאר'. הנקודה לפני `saturday` — קיצור כש-Lean כבר יודע את הטיפוס."

### קובץ 03d · Cases that carry data

`step3_structures_and_inductive_types/03d_cases_that_carry_data.lean`

```lean
13 | inductive Shape where
14 |   | circle (r : Float)
15 |   | rect (w h : Float)
16 |   deriving Repr
17 | 
18 | def Shape.area : Shape → Float
19 |   | .circle r => 3.14159 * r * r
20 |   | .rect w h => w * h
21 | 
22 | #eval (Shape.circle 1).area
23 | #eval (Shape.rect 3 4).area
```

**מה Lean עונה:**

```
line 22:  3.141590
line 23:  12.000000
```

**מה להגיד:** "כל מקרה נושא נתונים משלו. התבנית `.rect w h` גם בודקת שזה מלבן וגם נותנת שמות לשדות. אין צורך ב-if ו-cast כמו בשפות אחרות."

### קובץ 03e · Maybe a value: Option

`step3_structures_and_inductive_types/03e_maybe_a_value_option.lean`

```lean
13 | def safeDiv (a b : Nat) : Option Nat :=
14 |   if b == 0 then none else some (a / b)
15 | 
16 | #eval safeDiv 10 2
17 | #eval safeDiv 10 0
18 | 
19 | def explain (r : Option Nat) : String :=
20 |   match r with
21 |   | some v => s!"result {v}"
22 |   | none   => "cannot divide by zero"
23 | 
24 | #eval explain (safeDiv 10 0)
```

**מה Lean עונה:**

```
line 16:  some 5
line 17:  none
line 24:  "cannot divide by zero"
```

**מה להגיד:** "`Option` מחליף null ו-`-1`. הטיפוס עצמו אומר 'אולי אין תשובה', ומי שקורא חייב לטפל ב-`none`. זה מבטל קטגוריה שלמה של באגים."

### קובץ 03f · Forget a case and Lean tells you

`step3_structures_and_inductive_types/03f_forget_a_case_and_lean_tells_you.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
15 | inductive Shape where
16 |   | square (side : Nat)
17 |   | rect (w h : Nat)
18 |   | triangle (b h : Nat)
19 | 
20 | def Shape.area : Shape → Nat
21 |   | .square s => s * s
22 |   | .rect w h => w * h
```

**שגיאה בשורה 21:**

```
Missing cases:
(triangle _ _)
```

**מה להגיד:** "הוספנו משולש ושכחנו לטפל בו. בשפות אחרות זה מתקמפל ונופל בפרודקשן. Lean מסרב, ואומר בדיוק איזה מקרה חסר. זו בדיוק ההבטחה של שלב 3."

**סוף שלב 3:** "structure מקבצת נתונים, inductive מונה כל מקרה, ו-`match` חייב לטפל בכולם."

**שאלה לכיתה:** "למה `Option Nat` בטוח יותר מלהחזיר `-1` כ"לא נמצא"?" (הטיפוס מכריח את מי שקורא לפונקציה לטפל ב-`none`. עם `-1` אפשר לשכוח ולהשתמש בו כמספר אמיתי.)

---

## שלב 4 — Recursion and Lists

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "ב-Lean אין לולאת for בתוך פונקציות טהורות ואין משתנים שמשתנים. אז איך מסכמים רשימה או מחשבים עצרת?"

**הרעיון:** "ברקורסיה: פונקציה שקוראת לעצמה על קלט קטן יותר. רשימה היא ריקה `[]` או איבר ראשון ואחריו השאר `x :: xs` — אז לפונקציה על רשימות יש שני מקרים. Lean בודק שכל פונקציה רקורסיבית מסתיימת, כי פונקציה שלא נגמרת יכולה 'להוכיח' כל דבר."

**דימוי:** "לספור ערימת צלחות: אם אין צלחות — 0. אחרת, מורידים צלחת אחת, סופרים את השאר באותה דרך, ומוסיפים 1."

**מילים חדשות (לכתוב על הלוח):** **Recursion** · **Base case** · `x :: xs` · `map` / `filter` / `foldl` · **Termination** · `partial def` · **Tail recursion**

### קובץ 04a · A recursive function on numbers

`step4_recursion_and_lists/04a_a_recursive_function_on_numbers.lean`

```lean
26 | def fact : Nat → Nat
27 |   | 0     => 1
28 |   | n + 1 => (n + 1) * fact n
29 | 
30 | #eval fact 5
31 | #eval fact 20
32 | #eval (List.range 8).map fact
```

**מה Lean עונה:**

```
line 30:  120
line 31:  2432902008176640000
line 32:  [1, 1, 2, 6, 24, 120, 720, 5040]
```

**מה להגיד:** "שני מקרים: 0, ו-n+1. התבנית `n + 1` גם בודקת שהמספר חיובי וגם נותנת את n. `fact 20` מדויק — ל-`Nat` אין overflow. Lean יודע לבד שזה נגמר, כי `n` קטן מ-`n+1`."

### קובץ 04b · Lists: build and take apart

`step4_recursion_and_lists/04b_lists_build_and_take_apart.lean`

```lean
13 | def xs : List Nat := [3, 1, 4, 1, 5]
14 | 
15 | #eval xs.length
16 | #eval 9 :: xs
17 | #eval xs ++ [9, 2]
18 | #eval xs.reverse
19 | #eval xs.head?
20 | #eval ([] : List Nat).head?
```

**מה Lean עונה:**

```
line 15:  5
line 16:  [9, 3, 1, 4, 1, 5]
line 17:  [3, 1, 4, 1, 5, 9, 2]
line 18:  [5, 1, 4, 1, 3]
line 19:  some 3
line 20:  none
```

**מה להגיד:** "`::` מוסיף בהתחלה, `++` משרשר. שימו לב: `head?` מחזיר `Option` — כי לרשימה ריקה אין איבר ראשון. שוב, הטיפוס מכריח לטפל במקרה הריק."

### קובץ 04c · Recursion on lists

`step4_recursion_and_lists/04c_recursion_on_lists.lean`

```lean
12 | def mySum : List Nat → Nat
13 |   | []      => 0
14 |   | x :: xs => x + mySum xs
15 | 
16 | def myLength {α : Type} : List α → Nat
17 |   | []      => 0
18 |   | _ :: xs => 1 + myLength xs
19 | 
20 | #eval mySum [1, 2, 3, 4]
21 | #eval myLength ["a", "b", "c"]
```

**מה Lean עונה:**

```
line 20:  10
line 21:  3
```

**מה להגיד:** "זה דפוס שחוזר בכל פונקציה על רשימות: מקרה לרשימה ריקה, ומקרה ל-`x :: xs`. את `myLength` נוכיח נכונה בשלב 9."

### קובץ 04d · map, filter and fold

`step4_recursion_and_lists/04d_map_filter_and_fold.lean`

```lean
13 | def nums := List.range 11
14 | 
15 | #eval nums.filter (· % 2 == 0)
16 | #eval nums.map (· ^ 2)
17 | #eval nums.foldl (· + ·) 0
18 | #eval nums |>.filter (· % 2 == 0) |>.map (· ^ 2) |>.foldl (· + ·) 0
```

**מה Lean עונה:**

```
line 15:  [0, 2, 4, 6, 8, 10]
line 16:  [0, 1, 4, 9, 16, 25, 36, 49, 64, 81, 100]
line 17:  55
line 18:  220
```

**מה להגיד:** "`filter` משאיר, `map` משנה, `foldl` מצמצם לערך אחד. ה-`|>.` משרשר — קוראים משמאל לימין כמו pipeline. רוב הלולאות בעולם הן צירוף של שלוש אלה."

### קובץ 04e · Lean checks that functions end

`step4_recursion_and_lists/04e_lean_checks_that_functions_end.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
16 | def loop (n : Nat) : Nat := loop (n + 1)
17 | 
18 | partial def countdown (n : Nat) : List Nat :=
19 |   if n == 0 then [0] else n :: countdown (n - 1)
20 | 
21 | #eval countdown 5
```

**מה Lean עונה:**

```
line 21:  [5, 4, 3, 2, 1, 0]
```

**שגיאה בשורה 16:**

```
fail to show termination for
  loop
with errors
failed to infer structural recursion:
Cannot use parameter n:
  failed to eliminate recursive application
    loop (n + 1)
```

**מה להגיד:** "`loop` קורא לעצמו עם מספר גדול יותר — Lean מסרב, כי זה לא נגמר. `partial` מכבה את הבדיקה, במחיר: אי אפשר להשתמש בפונקציה בהוכחות. זה החיבור הראשון בין תכנות להוכחות."

### קובץ 04f · Fast recursion with a helper

`step4_recursion_and_lists/04f_fast_recursion_with_a_helper.lean`

```lean
14 | def fib : Nat → Nat
15 |   | 0     => 0
16 |   | 1     => 1
17 |   | n + 2 => fib n + fib (n + 1)
18 | 
19 | def fibFast (n : Nat) : Nat := go n 0 1
20 | where
21 |   go : Nat → Nat → Nat → Nat
22 |     | 0,     a, _ => a
23 |     | k + 1, a, b => go k b (a + b)
24 | 
25 | #eval fib 25
26 | #eval fibFast 25
27 | #eval fibFast 90
```

**מה Lean עונה:**

```
line 25:  75025
line 26:  75025
line 27:  2880067194370816120
```

**מה להגיד:** "`fib` הישיר מחשב את אותם ערכים שוב ושוב — אקספוננציאלי. `fibFast` נושא את שני המספרים האחרונים בפונקציית עזר `go` שמוגדרת ב-`where`. זו רקורסיית זנב — רצה כמו לולאה."

**סוף שלב 4:** "רקורסיה מחליפה לולאות: מקרה בסיס, וצעד על קלט קטן יותר ש-Lean רואה שהוא קטן יותר."

**שאלה לכיתה:** "למה Lean מסרב ל-`def loop (n : Nat) : Nat := loop (n + 1)`?" (כי זה לא נגמר. פונקציה שלא נגמרת הייתה מאפשרת לטעון כל דבר, וההוכחות היו מאבדות משמעות.)

---

## שלב 5 — Type Classes

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "`+` עובד על `Nat`, `Int` ו-`Float`. אבל הטיפוס החדש `Point` לא יודע כלום — אי אפשר להדפיס אותו או לחבר שתי נקודות."

**הרעיון:** "type class היא קבוצת פעולות עם שם — `Add` (יש `+`), `ToString`. instance אומר איך טיפוס מסוים מספק אותן. כשכותבים `p + q`, Lean מוצא את ה-instance לבד."

**דימוי:** "type class היא תיאור משרה ('יודע לחבר'), ו-instance הוא העובד שהתקבל ('ככה Point מחבר'). קוד שצריך 'מישהו שיודע לחבר' מקבל כל טיפוס שיש לו את המשרה."

**מילים חדשות (לכתוב על הלוח):** **Type class** · **Instance** · `deriving` · `[Add α]` · **Instance search**

### קובץ 05a · Type classes you already used

`step5_type_classes/05a_type_classes_you_already_used.lean`

```lean
27 | #eval toString 42
28 | #eval toString [1, 2, 3]
29 | #eval 2 + 3
30 | #eval 2.5 + 3.0
31 | #check @toString
32 | #check @HAdd.hAdd
```

**מה Lean עונה:**

```
line 27:  "42"
line 28:  "[1, 2, 3]"
line 29:  5
line 30:  5.500000
line 31:  @toString : {α : Type u_1} → [self : ToString α] → α → String
```

**תשובה בשורה 32:**

```
@HAdd.hAdd : {α : Type u_1} → {β : Type u_2} → {γ : outParam (Type u_3)} → [self : HAdd α β γ] → α → β → γ
```

**מה להגיד:** "`toString` ו-`+` עובדים על הרבה טיפוסים — כי לכל אחד יש instance. בטיפוס של `toString` רואים `[ToString α]`: 'לכל α שיש לו ToString'."

### קובץ 05b · Teach Lean to print your type

`step5_type_classes/05b_teach_lean_to_print_your_type.lean`

```lean
13 | structure Point where
14 |   x : Int
15 |   y : Int
16 | 
17 | instance : ToString Point where
18 |   toString p := s!"({p.x}, {p.y})"
19 | 
20 | def p : Point := ⟨3, -1⟩
21 | #eval toString p
22 | #eval s!"the point is {p}"
```

**מה Lean עונה:**

```
line 21:  "(3, -1)"
line 22:  "the point is (3, -1)"
```

**מה להגיד:** "כותבים instance: איך להפוך Point לטקסט. מרגע זה `s!` עם נקודה פשוט עובד — Lean מצא את ה-instance לבד."

### קובץ 05c · Give your type a +

`step5_type_classes/05c_give_your_type_a.lean`

```lean
12 | structure Point where
13 |   x : Int
14 |   y : Int
15 |   deriving Repr
16 | 
17 | instance : Add Point where
18 |   add a b := ⟨a.x + b.x, a.y + b.y⟩
19 | 
20 | def a : Point := ⟨1, 2⟩
21 | def b : Point := ⟨10, 20⟩
22 | #eval a + b
23 | #eval a + b + b
```

**מה Lean עונה:**

```
line 22:  { x := 11, y := 22 }
line 23:  { x := 21, y := 42 }
```

**מה להגיד:** "instance של `Add` — ועכשיו `+` עובד על נקודות. זה operator overloading, אבל מסודר דרך type class."

### קובץ 05d · Free instances with deriving

`step5_type_classes/05d_free_instances_with_deriving.lean`

```lean
27 | inductive Color where
28 |   | red | green | blue
29 |   deriving Repr, BEq, DecidableEq, Ord
30 | 
31 | #eval Color.red
32 | #eval Color.red == Color.blue
33 | #eval [Color.red, Color.green].contains Color.green
34 | #eval compare Color.red Color.blue   -- Ord: constructors in the order they are written
35 | 
36 | -- The second way: derive for a type that already exists.
37 | structure Size where
38 |   w : Nat
39 |   h : Nat
40 | 
41 | deriving instance Repr, BEq, Hashable for Size
42 | 
43 | #eval ({ w := 2, h := 3 } : Size)
44 | #eval ({ w := 2, h := 3 } : Size) == ⟨2, 3⟩
45 | #eval hash ({ w := 2, h := 3 } : Size) == hash (⟨2, 3⟩ : Size)
```

**מה Lean עונה:**

```
line 31:  Color.red
line 32:  false
line 33:  true
line 34:  Ordering.lt
line 43:  { w := 2, h := 3 }
line 44:  true
line 45:  true
```

**מה זה deriving (לפי ה-Lean reference):** Lean יודע לייצר instances אוטומטית להרבה מחלקות. כותבים רק את שם המחלקה, ו-*deriving handler* (תוכנית קטנה בתוך Lean) כותב את אותו instance שהיינו כותבים ביד. **שתי דרכים:** פסוקית `deriving` בסוף `inductive` או `structure` (שורה 29), או הפקודה העצמאית `deriving instance C₁, C₂ for T₁, T₂` לטיפוס שכבר הוגדר (שורה 41). **מחלקות עם handler מובנה:** `Repr`, `BEq`, `DecidableEq`, `Hashable`, `Ord`, `Inhabited`, `Nonempty`, `SizeOf`, `TypeName`, `LawfulBEq`, `ReflBEq`. **הקישור (מופיע גם בראש הקובץ בדף):** https://lean-lang.org/doc/reference/latest/Type-Classes/Deriving-Instances/

**מה להגיד:** "`deriving` — Lean כותב את ה-instance בשבילנו. `Repr` להדפסה, `BEq` ל-`==`, `Ord` ל-`compare` — לפי סדר הבנאים, לכן `red` קטן מ-`blue`. בלי `BEq` ה-`contains` לא היה מתקמפל. ואם הטיפוס כבר קיים — `deriving instance … for Size`."

### קובץ 05e · One function, every type with +

`step5_type_classes/05e_one_function_every_type_with.lean`

```lean
11 | def total {α : Type} [Add α] [OfNat α 0] (xs : List α) : α :=
12 |   xs.foldl (· + ·) 0
13 | 
14 | #eval total [1, 2, 3]
15 | #eval total [1.5, 2.25]
16 | #eval total ([-4, 1] : List Int)
```

**מה Lean עונה:**

```
line 14:  6
line 15:  3.750000
line 16:  -3
```

**מה להגיד:** "`[Add α]` — דרישה: צריך חיבור. `[OfNat α 0]` — צריך שיהיה 0. הפונקציה עובדת על כל טיפוס שעומד בדרישות — מספרים טבעיים, שלמים, עשרוניים."

### קובץ 05f · Write your own class

`step5_type_classes/05f_write_your_own_class.lean`

```lean
13 | class HasArea (α : Type) where
14 |   area : α → Float
15 | 
16 | structure Square where side : Float
17 | structure Circle where r : Float
18 | 
19 | instance : HasArea Square where area s := s.side * s.side
20 | instance : HasArea Circle where area c := 3.14159 * c.r * c.r
21 | 
22 | def describeArea {α : Type} [HasArea α] (x : α) : String :=
23 |   s!"area = {HasArea.area x}"
24 | 
25 | #eval describeArea (Square.mk 3)
26 | #eval describeArea (Circle.mk 1)
```

**מה Lean עונה:**

```
line 25:  "area = 9.000000"
line 26:  "area = 3.141590"
```

**מה להגיד:** "מחלקה משלנו: `HasArea`. שני instances. `describeArea` עובדת על כל טיפוס שיש לו שטח — בלי לדעת עליו כלום מראש. דומה ל-interface, אבל אפשר להוסיף instance גם לטיפוס שלא אנחנו כתבנו."

**סוף שלב 5:** "type classes נותנות ל-`+`, `==` ו-`toString` לעבוד על הטיפוסים שלנו, ולפונקציה אחת לעבוד על כל טיפוס שיש לו אותן."

**שאלה לכיתה:** "מה המשמעות של `[Add α]` בחתימה?" (הפונקציה עובדת לכל טיפוס `α`, בתנאי ש-Lean מוצא instance של `Add α` בזמן הקריאה.)

---

## שלב 6 — Real Programs with IO

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "פונקציה טהורה תמיד מחזירה אותה תוצאה לאותו קלט — מצוין להוכחות. אבל תוכנית אמיתית צריכה להדפיס, לקרוא קלט ולהגיב לעולם, ואלה לא אותו דבר בכל פעם."

**הרעיון:** "תופעות לוואי נמצאות בטיפוס: `IO Unit` הוא מתכון לפעולות, לא הפעולות עצמן. `main` הוא המתכון שהמחשב מריץ. בתוך בלוק `do` כותבים צעדים לפי הסדר — כולל `let mut` ולולאות `for`."

**דימוי:** "פונקציה טהורה היא מחשבון. ערך `IO` הוא רשימת משימות לרובוט: לכתוב את הרשימה לא משנה כלום; הרובוט מבצע אותה כשמריצים את `main`."

**מילים חדשות (לכתוב על הלוח):** `IO α` · `main` · `do` · `←` · `let mut` / `for` · `lean --run file.lean` · `lake`

> **הערה למרצה:** כאן כדאי להראות טרמינל אמיתי: `lean --run hello.lean`. ולהזכיר `lake new hello` / `lake build` לפרויקט אמיתי.

### קובץ 06a · Hello, world as a real program

`step6_real_programs_with_io/06a_hello_world_as_a_real_program.lean`

```lean
28 | def main : IO Unit :=
29 |   IO.println "Hello from a real Lean program!"
```

**מה להגיד:** "תוכנית שלמה. מריצים בטרמינל עם `lean --run`. הטיפוס `IO Unit`: פעולה שלא מחזירה ערך מעניין. זה ה-main של Lean."

### קובץ 06b · Several steps with do

`step6_real_programs_with_io/06b_several_steps_with_do.lean`

```lean
13 | def main : IO Unit := do
14 |   let name := "Lean"
15 |   IO.println s!"Hello, {name}!"
16 |   let now ← IO.monoMsNow
17 |   IO.println s!"The clock said {now} ms when this step ran"
18 |   IO.println "Done."
```

**מה להגיד:** "בלוק `do`: צעדים לפי הסדר. ההבדל החשוב: `:=` נותן שם לערך, `←` מריץ פעולה ולוקח את התוצאה שלה."

### קובץ 06c · Loops and mutable variables

`step6_real_programs_with_io/06c_loops_and_mutable_variables.lean`

```lean
12 | def main : IO Unit := do
13 |   let mut total := 0
14 |   for i in [1:6] do
15 |     total := total + i
16 |     IO.println s!"after {i}: total = {total}"
17 |   IO.println s!"sum 1..5 = {total}"
```

**מה להגיד:** "בתוך `do` מותר `let mut` ולולאות. `[1:6]` — 1 עד 5, בלי 6. מאחורי הקלעים Lean הופך את זה לקוד טהור, אז זה עדיין בטוח."

### קובץ 06d · Read input from the user

`step6_real_programs_with_io/06d_read_input_from_the_user.lean` — *⚙ תוכנית אמיתית — `lean --run`*

```lean
15 | def main : IO Unit := do
16 |   let stdin ← IO.getStdin
17 |   IO.print "What is your name? "
18 |   let line ← stdin.getLine
19 |   let name := line.trimAscii.toString
20 |   IO.println s!"Nice to meet you, {name}! Your name has {name.length} letters."
```

**פלט ההרצה:**

```
$ echo "Ada" | lean --run step6_real_programs_with_io/06d_read_input_from_the_user.lean
What is your name? Nice to meet you, Ada! Your name has 3 letters.
```

**מה להגיד:** "קריאת קלט היא פעולה — לכן `←`. `trimAscii` מוריד את ה-Enter בסוף. בהרצה כאן הוקלד Ada."

### קובץ 06e · Command-line arguments

`step6_real_programs_with_io/06e_command_line_arguments.lean` — *⚙ תוכנית אמיתית — `lean --run`*

```lean
14 | def main (args : List String) : IO Unit := do
15 |   IO.println s!"got {args.length} arguments: {args}"
16 |   let nums := args.filterMap String.toNat?
17 |   IO.println s!"their sum is {nums.foldl (· + ·) 0}"
```

**פלט ההרצה:**

```
$ lean --run step6_real_programs_with_io/06e_command_line_arguments.lean 3 4 5
got 3 arguments: [3, 4, 5]
their sum is 12
```

**מה להגיד:** "`main` יכול לקבל `List String`. `toNat?` מחזיר Option — כי לא כל מחרוזת היא מספר — ו-`filterMap` משאיר רק את המספרים."

### קובץ 06f · Handle errors with try and catch

`step6_real_programs_with_io/06f_handle_errors_with_try_and_catch.lean`

```lean
14 | def parseAge (s : String) : IO Nat := do
15 |   match s.toNat? with
16 |   | some n => pure n
17 |   | none   => throw <| IO.userError s!"'{s}' is not a number"
18 | 
19 | def main : IO Unit := do
20 |   for input in ["42", "forty"] do
21 |     try
22 |       let age ← parseAge input
23 |       IO.println s!"age = {age}"
24 |     catch e =>
25 |       IO.println s!"error: {e}"
```

**מה להגיד:** "`throw` זורק שגיאה, `try ... catch` תופס. `pure` מחזיר ערך מתוך פעולה. הקלט השני לא מפיל את התוכנית — מדפיסים שגיאה וממשיכים."

**סוף שלב 6:** "פונקציות טהורות מחשבות, פעולות `IO` מדברות עם העולם, ו-`do` נותן לכתוב אותן צעד אחרי צעד."

**שאלה לכיתה:** "מה ההבדל בין `let x := e` ל-`let x ← e` בבלוק `do`?" (`:=` נותן שם לערך טהור. `←` מריץ את הפעולה `e` (למשל קריאת שורה) ונותן שם לתוצאה.)

---

## שלב 7 — Propositions and Proofs

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "טסט יכול להראות ש-`double 2 = 4`. הוא לא יכול להראות ש-`double n = n + n` לכל n — יש אינסוף. צריך דרך לנסח עובדות ולתת למחשב לבדוק הוכחה."

**הרעיון:** "טענות הן טיפוסים. `2 + 2 = 4` הוא טיפוס ב-`Prop`, והוכחה היא ערך מהטיפוס הזה. `theorem name : טענה := הוכחה` מבקש מ-Lean לבדוק שההוכחה באמת מהטיפוס. אם זה עובר בדיקת טיפוסים — זה הוכח. זה Curry–Howard."

**דימוי:** "טענה היא קופסה נעולה עם חור מנעול בצורה מסוימת, והוכחה היא מפתח. Lean לא סומך על המילה שלכם — הוא מנסה את המפתח."

**מילים חדשות (לכתוב על הלוח):** `Prop` · **Proof** · `theorem` / `example` · `rfl` · `decide` · `∧` `∨` `→` `¬`

> **הערה למרצה:** זה הרגע המרכזי של הקורס: לעצור ולוודא שהכיתה הבינה ש-theorem הוא בדיוק כמו def, רק שהטיפוס הוא טענה.

### קובץ 07a · Statements are types

`step7_propositions_and_proofs/07a_statements_are_types.lean`

```lean
27 | #check 2 + 2 = 4
28 | #check 2 + 2 = 5
29 | #check ∀ n : Nat, n + 0 = n
30 | #check ∃ n : Nat, n * n = 49
31 | #check Prop
```

**מה Lean עונה:**

```
line 27:  2 + 2 = 4 : Prop
line 28:  2 + 2 = 5 : Prop
line 29:  ∀ (n : Nat), n + 0 = n : Prop
line 30:  ∃ n, n * n = 49 : Prop
line 31:  Prop : Type
```

**מה להגיד:** "גם `2 + 2 = 5` הוא טיפוס תקין — טענה שקרית היא עדיין טענה. להיות `Prop` זה לא להיות נכון. נכון = יש לו ערך, כלומר הוכחה. `∀` לכל, `∃` קיים (מקלידים `\forall`, `\exists`)."

### קובץ 07b · Your first theorem: rfl

`step7_propositions_and_proofs/07b_your_first_theorem_rfl.lean`

```lean
13 | theorem two_plus_two : 2 + 2 = 4 := rfl
14 | 
15 | example : "Le" ++ "an" = "Lean" := rfl
16 | example : [1, 2] ++ [3] = [1, 2, 3] := rfl
17 | 
18 | def double (n : Nat) : Nat := n * 2
19 | theorem double_21 : double 21 = 42 := rfl
20 | 
21 | #check two_plus_two
```

**מה Lean עונה:**

```
line 21:  two_plus_two : 2 + 2 = 4
```

**מה להגיד:** "`rfl` — שני הצדדים מחשבים לאותו ערך. אין הודעות = הכל התקבל. `#check` על המשפט מראה את הטיפוס שלו — הטענה. משפט הוא ערך כמו כל ערך."

### קובץ 07c · Let Lean decide

`step7_propositions_and_proofs/07c_let_lean_decide.lean`

```lean
14 | example : 10 < 20 := by decide
15 | example : 3 ∣ 12 := by decide
16 | example : 17 ≠ 18 := by decide
17 | example : ∀ x, x < 5 → x * x < 25 := by decide
```

**מה להגיד:** "`decide` — Lean מחשב אם הטענה נכונה. השורה האחרונה היא על כל x קטן מ-5: מספר סופי של מקרים, אז אפשר לבדוק את כולם. על כל המספרים הטבעיים זה כבר לא יעבוד — לשם צריך אינדוקציה, שלב 9."

### קובץ 07d · A false claim cannot be proved

`step7_propositions_and_proofs/07d_a_false_claim_cannot_be_proved.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
14 | example : 2 + 2 = 5 := by decide
15 | 
16 | example : 2 + 2 = 5 := rfl
```

**שגיאה בשורה 14:**

```
Tactic `decide` proved that the proposition
  2 + 2 = 5
is false
```

**שגיאה בשורה 16:**

```
Type mismatch
  rfl
has type
  ?m.16 = ?m.16
but is expected to have type
  2 + 2 = 5
```

**מה להגיד:** "מנסים להוכיח שקר — ונכשלים בשתי הדרכים. זה כל העניין: אין דרך לשכנע את Lean לקבל שקר. ולכן כשהוא כן מקבל — אפשר לסמוך."

### קובץ 07e · And, or, implies: proofs as values

`step7_propositions_and_proofs/07e_and_or_implies_proofs_as_values.lean`

```lean
14 | theorem and_swap (p q : Prop) (h : p ∧ q) : q ∧ p :=
15 |   ⟨h.2, h.1⟩
16 | 
17 | theorem or_intro (p q : Prop) (hp : p) : p ∨ q :=
18 |   Or.inl hp
19 | 
20 | theorem modus_ponens (p q : Prop) (hp : p) (hpq : p → q) : q :=
21 |   hpq hp
22 | 
23 | #check and_swap
```

**מה Lean עונה:**

```
line 23:  and_swap (p q : Prop) (h : p ∧ q) : q ∧ p
```

**מה להגיד:** "הוכחה של 'וגם' היא זוג. הוכחה של 'או' היא בחירה — `Or.inl` אומר 'הצד השמאלי'. והוכחה של גרירה היא פונקציה: `hpq hp` זה פשוט קריאה לפונקציה. לוגיקה = תכנות."

### קובץ 07f · Prove facts about your own code

`step7_propositions_and_proofs/07f_prove_facts_about_your_own_code.lean`

```lean
14 | def double (n : Nat) : Nat := n * 2
15 | 
16 | theorem double_add (a b : Nat) : double (a + b) = double a + double b := by
17 |   unfold double
18 |   omega
19 | 
20 | #eval double (3 + 4)
21 | #eval double 3 + double 4
```

**מה Lean עונה:**

```
line 20:  14
line 21:  14
```

**מה להגיד:** "זה מה שטסט לא יכול: המשפט מכסה כל זוג מספרים. ה-`#eval` בודק מקרה אחד; המשפט — אינסוף. `unfold` ו-`omega` הן טקטיקות, וזה בדיוק השלב הבא."

**סוף שלב 7:** "טענה היא טיפוס והוכחה היא ערך מהטיפוס; אם Lean מקבל את הערך — הטענה נכונה."

**שאלה לכיתה:** "מהי הוכחה של `p → q`, כערך?" (פונקציה: נותנים לה הוכחה של `p` והיא מחזירה הוכחה של `q`.)

---

## שלב 8 — Tactics

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "לבנות הוכחות ביד כמו `⟨h.2, h.1⟩` נהיה קשה מהר. בהוכחה ארוכה רוצים לעבוד כמו על דף: 'נניח את זה, עכשיו מספיק להראות ש...'."

**הרעיון:** "אחרי `by` כותבים טקטיקות: פקודות שמשנות את המטרה — מה שנשאר להוכיח — צעד אחרי צעד. Lean מראה את המטרה אחרי כל שורה: ההנחות למעלה, והיעד אחרי `⊢`. ההוכחה נגמרת כשלא נשארו מטרות."

**דימוי:** "הוכחה בטקטיקות היא מסלול GPS: פאנל המטרה אומר איפה אתם ולאן צריך להגיע; כל טקטיקה היא פנייה; 'no goals' — הגעתם."

**מילים חדשות (לכתוב על הלוח):** **Goal** · `intro h` · `exact e` · `apply f` · `constructor` · `rcases h with a | b` · `rw [h]` · `simp` / `omega`

> **הערה למרצה:** בשלב הזה: בכל כרטיס ללחוץ על שורות ההוכחה (או על ▶ Next step) ולהראות איך המטרה משתנה. זה מה ש-VS Code מראה כשהסמן עומד על השורה.

### קובץ 08a · constructor and exact

`step8_tactics/08a_constructor_and_exact.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
28 | example (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
29 |   constructor
30 |   · exact hp
31 |   · exact hq
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 4 המצבים — המטרה אחרי כל טקטיקה):

```
p q : Prop
hp : p
hq : q
⊢ p ∧ q
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "ללחוץ על כל שורה. בהתחלה מטרה אחת: `p ∧ q`. אחרי `constructor` — שתיים. כל נקודה `·` מתמקדת במטרה אחת ו-`exact` סוגר אותה עם ההנחה המתאימה."

### קובץ 08b · intro and apply

`step8_tactics/08b_intro_and_apply.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
14 | example (p q r : Prop) (hpq : p → q) (hqr : q → r) : p → r := by
15 |   intro hp
16 |   apply hqr
17 |   apply hpq
18 |   exact hp
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 5 המצבים — המטרה אחרי כל טקטיקה):

```
p q r : Prop
hpq : p → q
hqr : q → r
⊢ p → r
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "`intro` — 'נניח p', וההנחה עולה למעלה. `apply hqr` — כדי להוכיח r מספיק להוכיח q. עובדים אחורה מהיעד, כמו בהוכחה על דף."

### קובץ 08c · Split cases with rcases

`step8_tactics/08c_split_cases_with_rcases.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
12 | example (p q : Prop) : p ∨ q → q ∨ p := by
13 |   intro h
14 |   rcases h with hp | hq
15 |   · exact Or.inr hp
16 |   · exact Or.inl hq
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 5 המצבים — המטרה אחרי כל טקטיקה):

```
p q : Prop
⊢ p ∨ q → q ∨ p
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "עם `p ∨ q` לא יודעים איזה צד נכון — אז מטפלים בשניהם. `rcases` מפצל לשני מקרים; ללחוץ ולראות את ההנחה השונה בכל אחד."

### קובץ 08d · Rewrite with rw

`step8_tactics/08d_rewrite_with_rw.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
14 | example (a b c : Nat) (h1 : a = b) (h2 : b = c) : a + 1 = c + 1 := by
15 |   rw [h1]
16 |   rw [h2]
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 3 המצבים — המטרה אחרי כל טקטיקה):

```
a b c : Nat
h1 : a = b
h2 : b = c
⊢ a + 1 = c + 1
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "`rw [h1]` מחליף כל `a` ב-`b` במטרה. אחרי השני המטרה היא `c + 1 = c + 1`, ו-`rw` סוגר את זה לבד עם rfl. זו ההחלפה של 'שווה בשווה' מאלגברה."

### קובץ 08e · Let simp simplify

`step8_tactics/08e_let_simp_simplify.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
13 | example (xs : List Nat) : (xs ++ []).length = xs.length := by
14 |   simp
15 | 
16 | example (a b : Nat) (h : a = b) : (a + 0) * 1 = b := by
17 |   simp
18 |   exact h
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 5 המצבים — המטרה אחרי כל טקטיקה):

```
xs : List Nat
⊢ (xs ++ []).length = xs.length
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "`simp` משתמש במאות עובדות ידועות כדי לפשט. לפעמים הוא סוגר הכל, לפעמים משאיר משהו פשוט יותר — כמו בהוכחה השנייה, שבה נשאר `a = b`."

### קובץ 08f · Arithmetic with omega

`step8_tactics/08f_arithmetic_with_omega.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
13 | example (x y : Nat) (h : x < y) : x + 1 ≤ y := by
14 |   omega
15 | 
16 | example (n : Nat) (h : n % 2 = 1) : (n + 1) % 2 = 0 := by
17 |   omega
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 4 המצבים — המטרה אחרי כל טקטיקה):

```
x y : Nat
h : x < y
⊢ x + 1 ≤ y
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "`omega` — פותר אריתמטיקה לינארית על `Nat` ו-`Int`. טקטיקה אחת והמטרה נעלמת. מגבלה: לא כפל של שני משתנים."

### קובץ 08g · When a tactic fails

`step8_tactics/08g_when_a_tactic_fails.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
16 | example (p q : Prop) (hp : p) : p ∧ q := by
17 |   constructor
18 |   · exact hp
19 |   · exact hp
```

**שגיאה בשורה 19:**

```
Type mismatch
  hp
has type
  p
but is expected to have type
  q
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 3 המצבים — המטרה אחרי כל טקטיקה):

```
p q : Prop
hp : p
⊢ p ∧ q
```

**מה להגיד:** "מנסים להוכיח `p ∧ q` כשיש רק `p`. השגיאה בשורה האחרונה: המטרה היא `q`, ו-`hp` הוא מטיפוס `p`. פאנל המטרה מראה בדיוק מה חסר — כך מאתרים טעות בהוכחה."

**סוף שלב 8:** "הוכחה בטקטיקות היא שיחה עם Lean: מסתכלים על המטרה, בוחרים טקטיקה, וחוזרים עד שאין מטרות."

**שאלה לכיתה:** "אחרי `constructor` על המטרה `p ∧ q` — כמה מטרות יש?" (שתיים: קודם `p`, אחר כך `q`. כל אחת צריך לסגור, בדרך כלל עם נקודות `·`.)

---

## שלב 9 — Induction

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "`decide` בודק מספר סופי של מקרים, ו-`omega` מכיר רק אריתמטיקה. כדי להוכיח משהו על *כל* n, או על פונקציה רקורסיבית כמו `mySum`, צריך רעיון חדש."

**הרעיון:** "אינדוקציה היא תמונת מראה של רקורסיה. מוכיחים ל-0, ואז: אם נכון ל-k (הנחת האינדוקציה `ih`) — נכון ל-k+1. לרשימות: ל-`[]`, ול-`x :: xs` בהנחה שנכון ל-`xs`."

**דימוי:** "דומינו: מראים שהראשון נופל, ושכל אחד מפיל את הבא. אז כולם נופלים, בלי לראות כל אחד."

**מילים חדשות (לכתוב על הלוח):** **Induction** · **Base case** · **Step case** · `ih` · `induction n with` · `simp [f]`

> **הערה למרצה:** לחזור לשלב 4: הפונקציות שהגדרנו ברקורסיה מוכחות כאן באינדוקציה. אותו מבנה בדיוק — מקרה בסיס ומקרה צעד.

### קובץ 09a · Your first induction

`step9_induction/09a_your_first_induction.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
28 | theorem zero_add' (n : Nat) : 0 + n = n := by
29 |   induction n with
30 |   | zero => rfl
31 |   | succ k ih =>
32 |     rw [Nat.add_succ, ih]
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 3 המצבים — המטרה אחרי כל טקטיקה):

```
n : Nat
⊢ 0 + n = n
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "ללחוץ על השורה שאחרי `succ k ih`: רואים את `ih : 0 + k = k` ואת היעד ל-k+1. `Nat.add_succ` מוציא את ה-+1 החוצה, ו-`ih` מסיים. זו התבנית של כל הוכחה באינדוקציה."

### קובץ 09b · Prove a recursive function correct

`step9_induction/09b_prove_a_recursive_function_correct.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
14 | def sumTo : Nat → Nat
15 |   | 0     => 0
16 |   | n + 1 => (n + 1) + sumTo n
17 | 
18 | theorem sumTo_formula (n : Nat) : 2 * sumTo n = n * (n + 1) := by
19 |   induction n with
20 |   | zero => rfl
21 |   | succ k ih =>
22 |     simp only [sumTo]
23 |     grind
24 | 
25 | #eval (sumTo 100, 100 * 101 / 2)
```

**מה Lean עונה:**

```
line 25:  (5050, 5050)
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 4 המצבים — המטרה אחרי כל טקטיקה):

```
n : Nat
⊢ 2 * sumTo n = n * (n + 1)
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "נוסחת גאוס — לכל n, לא רק ל-100. `simp only [sumTo]` פותח את ההגדרה צעד אחד. `grind` היא טקטיקה אוטומטית חזקה שמשלבת את `ih` עם אלגברה. ה-`#eval` מראה מקרה אחד; המשפט — את כולם."

### קובץ 09c · Induction on lists

`step9_induction/09c_induction_on_lists.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
14 | def myLength {α : Type} : List α → Nat
15 |   | []      => 0
16 |   | _ :: xs => 1 + myLength xs
17 | 
18 | theorem myLength_eq {α : Type} (xs : List α) : myLength xs = xs.length := by
19 |   induction xs with
20 |   | nil => rfl
21 |   | cons x rest ih =>
22 |     simp [myLength, ih]
23 |     omega
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 4 המצבים — המטרה אחרי כל טקטיקה):

```
α : Type
xs : List α
⊢ myLength xs = xs.length
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "אותה פונקציה משלב 4 — עכשיו מוכחת. אינדוקציה על רשימה: `nil` ו-`cons`. ב-`cons` מקבלים `ih` על השאר. כאן כבר רואים: כתבנו קוד, והוכחנו שהוא נכון לכל רשימה."

### קובץ 09d · Length of two joined lists

`step9_induction/09d_length_of_two_joined_lists.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
12 | theorem length_append' {α : Type} (xs ys : List α) :
13 |     (xs ++ ys).length = xs.length + ys.length := by
14 |   induction xs with
15 |   | nil => simp
16 |   | cons x rest ih =>
17 |     simp [ih]
18 |     omega
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 4 המצבים — המטרה אחרי כל טקטיקה):

```
α : Type
xs ys : List α
⊢ (xs ++ ys).length = xs.length + ys.length
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "אינדוקציה על `xs` ולא על `ys` — כי `++` מוגדר ברקורסיה על הרשימה הראשונה. בחירת המשתנה לאינדוקציה היא חלק מהאומנות."

### קובץ 09e · Use a lemma in the step

`step9_induction/09e_use_a_lemma_in_the_step.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
13 | def fact : Nat → Nat
14 |   | 0     => 1
15 |   | n + 1 => (n + 1) * fact n
16 | 
17 | theorem fact_pos (n : Nat) : 0 < fact n := by
18 |   induction n with
19 |   | zero => decide
20 |   | succ k ih =>
21 |     simp only [fact]
22 |     exact Nat.mul_pos (Nat.succ_pos k) ih
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 4 המצבים — המטרה אחרי כל טקטיקה):

```
n : Nat
⊢ 0 < fact n
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "`omega` לא יודע כפל של שני משתנים, אז משתמשים בלמה מהספרייה: `Nat.mul_pos` — מכפלת חיוביים חיובית. נותנים לה שתי הוכחות, ואחת מהן היא `ih`. ככה בונים הוכחות גדולות מקטנות."

**סוף שלב 9:** "אינדוקציה היא רקורסיה להוכחות: מקרה בסיס, וצעד שמשתמש בטענה למקרה הקטן יותר."

**שאלה לכיתה:** "במקרה הצעד, `n = k + 1`, מה אומרת `ih`?" (את אותה טענה, עבור `k`. משתמשים בה כדי להוכיח את הטענה ל-`k + 1`.)

---

## שלב 10 — Verified Programs

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "טסטים והערות אומרים 'האינדקס בטווח' או 'התוצאה ממוינת', אבל שום דבר לא אוכף את זה. ב-Lean תוכניות והוכחות באותה שפה, אז ההבטחה יכולה להיות חלק מהתוכנית."

**הרעיון:** "שמים את העובדות בטיפוסים. subtype `{ n : Nat // n > 0 }` מחזיק מספר וגם הוכחה שהוא חיובי. גישה למערך `a[i]` דורשת הוכחה ש-`i < a.size`. טיפוס תלוי כמו `Vec α n` — האורך בתוך הטיפוס. ו-specification הוא משפט על הפונקציה."

**דימוי:** "חבילה שרק הכתובת הנכונה יכולה לקבל: הטיפוס הוא התווית, וההוכחה היא תעודת הזהות שמראים בדלת."

**מילים חדשות (לכתוב על הלוח):** **Subtype** · `a[i]` · **Dependent type** · **Specification** · `split` · `#print axioms`

> **הערה למרצה:** לסיים בשאלה: איפה בעולם האמיתי זה בשימוש? — מהדרים מאומתים, קריפטוגרפיה, מערכות AWS, ו-Mathlib — ספריית מתמטיקה ענקית שנבדקה כולה ב-Lean.

### קובץ 10a · A number with a guarantee

`step10_verified_programs/10a_a_number_with_a_guarantee.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
30 | def Pos := { n : Nat // n > 0 }
31 | 
32 | def five : Pos := ⟨5, by decide⟩
33 | #eval five.val
34 | 
35 | def safeDivide (a : Nat) (b : Pos) : Nat := a / b.val
36 | #eval safeDivide 20 five
37 | 
38 | def zero : Pos := ⟨0, by decide⟩
```

**מה Lean עונה:**

```
line 33:  5
line 36:  4
```

**שגיאה בשורה 38:**

```
Tactic `decide` proved that the proposition
  0 > 0
is false
```

**מה להגיד:** "`Pos` = מספר + הוכחה שהוא חיובי. `safeDivide` לא יכולה לחלק באפס — הטיפוס לא מאפשר. והשגיאה בשורה האחרונה: אי אפשר אפילו לייצר אפס מסוג `Pos`."

### קובץ 10b · Array access with a proof

`step10_verified_programs/10b_array_access_with_a_proof.lean`

```lean
14 | def a : Array Nat := #[10, 20, 30]
15 | 
16 | #eval a[1]
17 | #eval a[7]?
18 | #eval a[7]!
19 | 
20 | def getChecked (xs : Array Nat) (i : Nat) (h : i < xs.size) : Nat := xs[i]
21 | 
22 | #eval getChecked a 2 (by decide)
```

**מה Lean עונה:**

```
line 16:  20
line 17:  none
line 18:  Error: index out of bounds
line 18:  0
line 22:  30
```

**מה להגיד:** "שלוש דרכים: עם הוכחה, עם `?` שמחזיר Option, ועם `!` שעלול לקרוס. `getChecked` מקבלת את ההוכחה כפרמטר — בפנים אין אפשרות לחרוג. את `a[1]` Lean מוכיח לבד."

### קובץ 10c · The length inside the type

`step10_verified_programs/10c_the_length_inside_the_type.lean`

```lean
12 | inductive Vec (α : Type) : Nat → Type where
13 |   | nil  : Vec α 0
14 |   | cons : α → Vec α n → Vec α (n + 1)
15 | 
16 | def Vec.head : Vec α (n + 1) → α
17 |   | .cons x _ => x
18 | 
19 | def Vec.toList : Vec α n → List α
20 |   | .nil => []
21 |   | .cons x xs => x :: xs.toList
22 | 
23 | def v : Vec String 2 := .cons "a" (.cons "b" .nil)
24 | #eval v.head
25 | #eval v.toList
26 | #check v
```

**מה Lean עונה:**

```
line 24:  "a"
line 25:  ["a", "b"]
line 26:  v : Vec String 2
```

**מה להגיד:** "האורך הוא חלק מהטיפוס. ל-`Vec.head` אין מקרה של רשימה ריקה — ו-Lean מסכים, כי וקטור באורך 0 לא יכול להיכנס. השגיאה הכי נפוצה בעולם — head של רשימה ריקה — פשוט לא קיימת."

### קובץ 10d · Write a specification and prove it

`step10_verified_programs/10d_write_a_specification_and_prove_it.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
14 | def maxOf (a b : Nat) : Nat := if a ≥ b then a else b
15 | 
16 | theorem maxOf_ge_left (a b : Nat) : a ≤ maxOf a b := by
17 |   unfold maxOf
18 |   split
19 |   · omega
20 |   · omega
21 | 
22 | theorem maxOf_is_one (a b : Nat) : maxOf a b = a ∨ maxOf a b = b := by
23 |   unfold maxOf
24 |   split <;> simp
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 8 המצבים — המטרה אחרי כל טקטיקה):

```
a b : Nat
⊢ a ≤ maxOf a b
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "ספסיפיקציה — שני משפטים שאומרים מה זה מקסימום. `split` מפצל את ה-if לשני מקרים, ו-`<;>` מריץ את הטקטיקה הבאה על כל המטרות. ללחוץ ולראות את שני המקרים."

### קובץ 10e · A sorting function that keeps its elements

`step10_verified_programs/10e_a_sorting_function_that_keeps_its_elemen.lean` — *⊢ הוכחה — לעבור על המטרות שורה-שורה*

```lean
14 | def ins (x : Nat) : List Nat → List Nat
15 |   | []      => [x]
16 |   | y :: ys => if x ≤ y then x :: y :: ys else y :: ins x ys
17 | 
18 | def isort : List Nat → List Nat
19 |   | []      => []
20 |   | x :: xs => ins x (isort xs)
21 | 
22 | theorem ins_length (x : Nat) (xs : List Nat) :
23 |     (ins x xs).length = xs.length + 1 := by
24 |   induction xs with
25 |   | nil => rfl
26 |   | cons y ys ih =>
27 |     simp only [ins]
28 |     split <;> simp [ih]
29 | 
30 | theorem isort_length (xs : List Nat) : (isort xs).length = xs.length := by
31 |   induction xs with
32 |   | nil => rfl
33 |   | cons x rest ih =>
34 |     simp [isort, ins_length, ih]
35 | 
36 | #eval isort [5, 2, 9, 1, 5, 6]
```

**מה Lean עונה:**

```
line 36:  [1, 2, 5, 5, 6, 9]
```

**המטרה בהתחלה** (בדף, אחרי ▶ Run, מוצגים כל 7 המצבים — המטרה אחרי כל טקטיקה):

```
x : Nat
xs : List Nat
⊢ (ins x xs).length = xs.length + 1
```

**בסוף:** No goals — ההוכחה הושלמה.

**מה להגיד:** "כל המעבדה בכרטיס אחד: פונקציה רקורסיבית, אינדוקציה, `split`, למה, ו-`#eval`. משפט אחד על `ins` משמש כלמה במשפט על `isort`. שאלה לכיתה: מה עוד צריך להוכיח כדי לדעת שזה באמת מיון? (שהתוצאה ממוינת ושהיא פרמוטציה של הקלט.)"

### קובץ 10f · Nothing was skipped: check the axioms

`step10_verified_programs/10f_nothing_was_skipped_check_the_axioms.lean`

```lean
15 | theorem honest (n : Nat) : n + 0 = n := by simp
16 | 
17 | theorem cheat (n : Nat) : n * 0 = 1 := by sorry
18 | 
19 | #print axioms honest
20 | #print axioms cheat
```

**מה Lean עונה:**

```
line 19:  'honest' depends on axioms: [propext]
line 20:  'cheat' depends on axioms: [sorryAx]
```

**אזהרה בשורה 17:**

```
declaration uses `sorry`
```

**מה להגיד:** "`sorry` הוא 'אוכיח אחר כך' — שימושי לשרטוט, אבל הוא מוכיח הכל, גם שקר. `#print axioms` חושף אותו: `cheat` תלוי ב-`sorryAx`. ככה בודקים שפרויקט באמת מוכח עד הסוף."

**סוף שלב 10:** "ב-Lean התוכנית וההוכחה שלה נשלחות יחד: הטיפוסים מנסחים את ההבטחה, והבודק אוכף אותה."

**שאלה לכיתה:** "למה ל-`Vec.head` אין מקרה של וקטור ריק?" (הטיפוס שלה הוא `Vec α (n + 1) → α`, אז וקטור באורך 0 לא יכול להיכנס. Lean יודע שהמקרה בלתי אפשרי.)

---

## שלב 11 — Proof Assistant: How Lean Checks Proofs

**פתיח לשלב** (מופיע גם ב-README ובהערה של הקובץ הראשון בשלב):

**הבעיה:** "הוכחה על דף טובה כמו מי שבודק אותה. מדלגים על צעדים ('ברור ש...'), והוכחות מפורסמות התגלו כשגויות אחרי שנים. ואם מחשב בודק — למה לסמוך על המחשב?"

**הרעיון:** "עוזר הוכחות עושה שתי עבודות: עוזר *לכתוב* — טקטיקות, מטרות, אוטומציה — ו*בודק* כל צעד. הטקטיקות הופכות ל-proof term, ותוכנית קטנה ונפרדת — ה-kernel — בודקת אותו. צריך לסמוך רק על ה-kernel ועל רשימה קצרה של אקסיומות, ש-`#print axioms` מציג לכל משפט."

**דימוי:** "התלמיד (הטקטיקות) יכול להיות חכם או עצלן כמה שירצה בזמן הכתיבה; את המבחן בודק בוחן קפדן ופשוט (ה-kernel) שעובר על כל שורה. צריך לסמוך רק על הבוחן."

**מילים חדשות (לכתוב על הלוח):** **Proof assistant** · **Proof term** · **Kernel** · `calc` · **Axiom** · `#print axioms` · `native_decide` · `warningAsError`

> **הערה למרצה:** שלב סיכום: זה מסביר *למה* כל מה שעשינו בשלבים 7–10 אמין. כדאי לספר על משפט ארבעת הצבעים, השערת קפלר, ו-Mathlib — וגם על שימוש בתעשייה (מהדרים, קריפטוגרפיה, AWS).

### קובץ 11a · A paper-style proof, checked line by line

`step11_proof_assistant_how_lean_checks_proofs/11a_a_paper_style_proof_checked_line_by_line.lean`

```lean
33 | theorem square_of_sum (a b : Nat) :
34 |     (a + b) * (a + b) = a * a + 2 * a * b + b * b := by
35 |   calc (a + b) * (a + b)
36 |       = a * (a + b) + b * (a + b) := by rw [Nat.add_mul]
37 |     _ = a * a + a * b + (b * a + b * b) := by rw [Nat.mul_add, Nat.mul_add]
38 |     _ = a * a + 2 * a * b + b * b := by
39 |         rw [Nat.mul_comm b a, Nat.mul_assoc, Nat.two_mul]
40 |         omega
41 | 
42 | #eval (3 + 4) * (3 + 4) == 3 * 3 + 2 * 3 * 4 + 4 * 4
```

**מה Lean עונה:**

```
line 42:  true
```

**מה להגיד:** "זו הוכחה כמו על הלוח: שרשרת שוויונות, ולכל שורה הצדקה משלה. אין 'ברור ש...' — כל צעד נבדק. לנסות בשידור: למחוק כלל מאחד ה-rw ולראות ש-Lean מצביע בדיוק על הצעד הזה."

### קובץ 11b · What a tactic proof really is

`step11_proof_assistant_how_lean_checks_proofs/11b_what_a_tactic_proof_really_is.lean`

```lean
14 | theorem and_swap (p q : Prop) : p ∧ q → q ∧ p := by
15 |   intro h
16 |   exact ⟨h.2, h.1⟩
17 | 
18 | #print and_swap
19 | 
20 | theorem two_plus_two : 2 + 2 = 4 := by decide
21 | 
22 | #print two_plus_two
```

**תשובה בשורה 18:**

```
theorem and_swap : ∀ (p q : Prop), p ∧ q → q ∧ p :=
fun p q h => ⟨h.right, h.left⟩
```

**תשובה בשורה 22:**

```
theorem two_plus_two : 2 + 2 = 4 :=
of_decide_eq_true (id (Eq.refl true))
```

**מה להגיד:** "`#print` מראה מה הטקטיקות בנו: `and_swap` הפך ל-`fun p q h => ⟨h.right, h.left⟩` — בדיוק מה שכתבנו ביד בשלב 7. הטקטיקות הן כלי כתיבה; מה שנבדק הוא ה-term."

### קובץ 11c · Check a proof someone else wrote

`step11_proof_assistant_how_lean_checks_proofs/11c_check_a_proof_someone_else_wrote.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
17 | #check Nat.add_comm
18 | #check @Nat.le_trans
19 | 
20 | example (a b : Nat) : a + b = b + a := Nat.add_comm a b
21 | example (x y z : Nat) (h1 : x ≤ y) (h2 : y ≤ z) : x ≤ z := Nat.le_trans h1 h2
22 | 
23 | example (a b : Nat) : a * b = b * a := Nat.add_comm a b
```

**מה Lean עונה:**

```
line 17:  Nat.add_comm (n m : Nat) : n + m = m + n
line 18:  @Nat.le_trans : ∀ {n m k : Nat}, n ≤ m → m ≤ k → n ≤ k
```

**שגיאה בשורה 23:**

```
Type mismatch
  Nat.add_comm a b
has type
  a + b = b + a
but is expected to have type
  a * b = b * a
```

**מה להגיד:** "משתמשים במשפטים מהספרייה בלי לקרוא את ההוכחה שלהם — הטיפוס נבדק בכל שימוש. בשורה האחרונה ניסינו 'להוכיח' עובדה על כפל עם משפט על חיבור, ו-Lean תפס את זה מיד. שאלה לכיתה: מה צריך לכתוב? (`Nat.mul_comm a b`)"

### קובץ 11d · Lean finds the bug in an "obvious" claim

`step11_proof_assistant_how_lean_checks_proofs/11d_lean_finds_the_bug_in_an_obvious_claim.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
17 | theorem pred_then_succ : ∀ n, n < 10 → n - 1 + 1 = n := by
18 |   decide
19 | 
20 | theorem pred_then_succ_fixed (n : Nat) (h : 0 < n) : n - 1 + 1 = n := by
21 |   omega
22 | 
23 | #eval (0 - 1 + 1, 5 - 1 + 1)
```

**מה Lean עונה:**

```
line 23:  (1, 5)
```

**שגיאה בשורה 18:**

```
Tactic `decide` proved that the proposition
  ∀ (n : Nat), n < 10 → n - 1 + 1 = n
is false
```

**מה להגיד:** "טענה 'ברורה': n - 1 + 1 = n. Lean מסרב — כי ב-n = 0 התוצאה היא 1. זו בדיוק טעות שבודק אנושי מפספס. התיקון: להוסיף הנחה `0 < n`. ככה עוזר הוכחות מוצא באגים בטענות, לא רק בהוכחות."

### קובץ 11e · What do you have to trust?

`step11_proof_assistant_how_lean_checks_proofs/11e_what_do_you_have_to_trust.lean`

```lean
16 | theorem by_decide : 2 ^ 20 = 1048576 := by decide
17 | theorem by_native : 2 ^ 20 = 1048576 := by native_decide
18 | theorem by_classical (p : Prop) : p ∨ ¬p := Classical.em p
19 | theorem by_sorry : 1 = 2 := by sorry
20 | 
21 | #print axioms by_decide
22 | #print axioms by_native
23 | #print axioms by_classical
24 | #print axioms by_sorry
```

**מה Lean עונה:**

```
line 21:  'by_decide' does not depend on any axioms
line 24:  'by_sorry' depends on axioms: [sorryAx]
```

**תשובה בשורה 22:**

```
'by_native' depends on axioms: [by_native._native.native_decide.ax_1_1]
```

**תשובה בשורה 23:**

```
'by_classical' depends on axioms: [propext, Classical.choice, Quot.sound]
```

**אזהרה בשורה 19:**

```
declaration uses `sorry`
```

**מה להגיד:** "`#print axioms` הוא ביקורת על ההוכחה. `decide` — בלי אקסיומות בכלל. לוגיקה קלאסית — שלוש האקסיומות הסטנדרטיות. `native_decide` — אקסיומה נוספת: סומכים על המהדר. ו-`sorry` — 'הוכיח' ש-1 = 2. לכן בודקים axioms לפני שסומכים על פרויקט."

### קובץ 11f · Make unfinished proofs fail the build

`step11_proof_assistant_how_lean_checks_proofs/11f_make_unfinished_proofs_fail_the_build.lean` — *✖ נכשל בכוונה — לקרוא את השגיאה*

```lean
17 | set_option warningAsError true
18 | 
19 | theorem done_right (n : Nat) : n + 0 = n := by simp
20 | 
21 | theorem not_done (n : Nat) : n * 1 = n := by
22 |   sorry
```

**שגיאה בשורה 21:**

```
declaration uses `sorry`
```

**מה להגיד:** "ברירת המחדל: `sorry` הוא רק אזהרה והקובץ עובר. עם `warningAsError` — זו שגיאה, וה-build נכשל. ככה מגדירים CI לפרויקט הוכחות: אי אפשר למזג הוכחה לא גמורה. חיבור יפה למעבדת ה-CI/CD."

**סוף שלב 11:** "עוזר הוכחות עוזר לכתוב הוכחות ואז בודק אותן עם kernel קטן שסומכים עליו; `#print axioms` אומר בדיוק על מה ההוכחה נשענת."

**שאלה לכיתה:** "אם סומכים על ה-kernel ועל האקסיומות — צריך לסמוך גם על הטקטיקות (כמו `simp` או `grind`)?" (לא. טקטיקות רק בונות proof term, וה-kernel בודק אותו. טקטיקה עם באג יכולה להיכשל, אבל לא לגרום ל-kernel לקבל הוכחה שגויה.)

---

## סיכום הקורס (5 דקות)

**לחזור לששת החלקים של הקורס:**

1. **לתכנת** — ביטויים, טיפוסים ופונקציות (שלבים 1–2).

2. **למדל נתונים** — structure, inductive ו-`match` שלא שוכח מקרה (שלב 3).

3. **רקורסיה** — במקום לולאות, ו-Lean בודק שהיא נגמרת (שלב 4).

4. **להכליל ולהריץ** — type classes ותוכניות IO אמיתיות (שלבים 5–6).

5. **להוכיח** — טענות הן טיפוסים, טקטיקות, אינדוקציה (שלבים 7–9).

6. **לאמת** — תוכנית וההוכחה שלה נשלחות יחד (שלב 10).

7. **לסמוך** — איך עוזר הוכחות בודק: proof term, kernel, `#print axioms` ו-build שנכשל על `sorry` (שלב 11).

**שלושה משפטים לצאת איתם:**

1. "**טענה היא טיפוס, הוכחה היא ערך.** אם Lean מקבל — זה נכון."

2. "**טסט בודק מקרים; משפט מכסה את כולם.**"

3. "**הטיפוסים הם ההבטחה, והבודק אוכף אותה** — בלי `sorry`."

**להמשך:** *Functional Programming in Lean* ו-*Theorem Proving in Lean 4* (חינם באתר lean-lang.org), המשחק *Natural Number Game*, וספריית Mathlib.

## נספח — טעויות נפוצות

| טעות | תסמין | פתרון | קובץ |

|---|---|---|---|

| חיסור ב-`Nat` | `3 - 5 = 0` | לכתוב `(3 : Int)` | 02a |

| קריאה לפונקציה עם סוגריים ופסיקים | שגיאת תחביר | `f a b`, לא `f(a, b)` | 01c |

| מספר שלילי כארגומנט | `sign -4` נקרא כחיסור | `sign (-4)` | 02f |

| מקרה חסר ב-`match` | `Missing cases` | להוסיף ענף, או `_` | 03f |

| רקורסיה שלא קטנה | `fail to show termination` | לוודא שהקלט קטן, או `partial` | 04e |

| `omega` על כפל משתנים | omega נכשל | למה כמו `Nat.mul_pos`, או `grind` | 09e |

| שכחו לפתוח הגדרה | `simp` לא מתקדם | `simp [f]` או `unfold f` | 09b |

| נשאר `sorry` | אזהרה `declaration uses sorry` | `#print axioms` לבדיקה, `warningAsError` ב-CI | 10f, 11f |

| טענה "ברורה" עם `Nat` | Lean מסרב (למשל `n - 1 + 1 = n`) | לבדוק את n = 0, להוסיף הנחה | 11d |

| משפט מהספרייה הלא נכון | `Type mismatch` | לבדוק את הטיפוס עם `#check` | 11c |
