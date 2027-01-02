(* The four lemmas that the pinned generator prints for row 67 once its public key cell is blank.
   Proved against the pinned specification alone, without Fast.v. *)
From Stdlib Require Import ZArith List String Ascii.
Require Import Secp521r1Schnorr.
Import ListNotations.
Local Open Scope Z_scope.
Definition sk_67 : list Z := [].
Lemma vector_67_PubKey : PubKey sk_67 = None.
Proof. vm_compute. reflexivity. Qed.
Lemma vector_67_Sign_with : forall cxof m aux, Sign_with cxof sk_67 m aux = None.
Proof.
  intros cxof m aux. unfold Sign_with.
  destruct ((len m >=? 2 ^ 32 - 132) || negb (len aux =? 32))%bool; [reflexivity|].
  replace (scalar_from_bytes_nonzero_checked sk_67) with (@None Z) by (vm_compute; reflexivity).
  reflexivity.
Qed.
Lemma vector_67_Sign : forall m aux, Sign sk_67 m aux = None.
Proof. intros. apply vector_67_Sign_with. Qed.
Print Assumptions vector_67_PubKey.
Print Assumptions vector_67_Sign_with.
Print Assumptions vector_67_Sign.
