/-
  Concept: And, or, implies: proofs as values

  Proves three logic facts by building the proof directly: a
  pair, a choice, a function call.

  Why:      Seeing proofs as ordinary values (pairs and
            functions) makes logic concrete.
  Look for: A proof of `p ∧ q` is a pair `⟨_, _⟩`; `h.1` and
            `h.2` take it apart. `hpq hp`: apply the function `p
            → q` to a proof of `p`.
-/

theorem and_swap (p q : Prop) (h : p ∧ q) : q ∧ p :=
  ⟨h.2, h.1⟩

theorem or_intro (p q : Prop) (hp : p) : p ∨ q :=
  Or.inl hp

theorem modus_ponens (p q : Prop) (hp : p) (hpq : p → q) : q :=
  hpq hp

#check and_swap
