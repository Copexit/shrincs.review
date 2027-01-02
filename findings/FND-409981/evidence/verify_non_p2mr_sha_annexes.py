#!/usr/bin/env python3
"""Clean-room SHA-256 verification of the bip-wayscript.md non-P2MR 0x00 sha_annexes required-vector gap."""

import hashlib


def compact_size(n: int) -> bytes:
    if not (0 <= n < 253):
        raise ValueError("test model uses single-byte CompactSize")
    return bytes([n])


def sha_annexes_spec(inputs: list[tuple[str, list[bytes]]]) -> tuple[bytes, str]:
    """bip-wayscript.md lines 239-241 and 253-258: every input in order contributes compact_size(|a|)||a, or 0x00."""
    pre = bytearray()
    for spk_type, stack in inputs:
        if spk_type == "P2MR" and len(stack) >= 2 and len(stack[-1]) >= 1 and stack[-1][0] == 0x50:
            annex = stack[-1]
        else:
            annex = b""
        pre += compact_size(len(annex)) + annex
    raw = bytes(pre)
    return raw, hashlib.sha256(raw).hexdigest()


def sha_annexes_omit_non_p2mr(inputs: list[tuple[str, list[bytes]]]) -> tuple[bytes, str]:
    """Faulty writer: iterates P2MR inputs normally (0x00 when unannexed) but skips non-P2MR inputs completely."""
    pre = bytearray()
    for spk_type, stack in inputs:
        if spk_type != "P2MR":
            continue
        if len(stack) >= 2 and len(stack[-1]) >= 1 and stack[-1][0] == 0x50:
            annex = stack[-1]
        else:
            annex = b""
        pre += compact_size(len(annex)) + annex
    raw = bytes(pre)
    return raw, hashlib.sha256(raw).hexdigest()


def sha_annexes_grouped_zeros_last(inputs: list[tuple[str, list[bytes]]]) -> tuple[bytes, str]:
    """FND-361602 comparison writer: emits 0x00 per non-P2MR input, but appends non-P2MR zeros after P2MR inputs."""
    ordered = [x for x in inputs if x[0] == "P2MR"] + [x for x in inputs if x[0] != "P2MR"]
    return sha_annexes_spec(ordered)


def main() -> None:
    p2mr_annex50 = ("P2MR", [b"\x01", b"\xc2", b"\x50"])
    p2mr_noannex = ("P2MR", [b"\x01", b"\xc2"])
    p2tr_plain = ("P2TR", [b"\x11" * 64])
    p2tr_50aa = ("P2TR", [b"\x11" * 64, b"\x50\xaa"])
    p2tr_50bb = ("P2TR", [b"\x11" * 64, b"\x50\xbb"])
    p2wpkh_valid = ("P2WPKH", [b"\x30" * 71, b"\x02" + b"\x22" * 32])

    # 1. All-P2MR transactions (satisfy bullets 1-7 at lines 306-312): omit-non-P2MR matches spec identically.
    for all_p2mr in ([p2mr_noannex], [p2mr_annex50], [p2mr_noannex, p2mr_annex50]):
        assert sha_annexes_spec(all_p2mr) == sha_annexes_omit_non_p2mr(all_p2mr)

    # 2. Mixed [P2TR, P2MR(annex=0x50)]: line 313 relational invariance holds under omit-non-P2MR, while digest diverges.
    spec_variants = [sha_annexes_spec([t, p2mr_annex50]) for t in (p2tr_plain, p2tr_50aa, p2tr_50bb)]
    omit_variants = [sha_annexes_omit_non_p2mr([t, p2mr_annex50]) for t in (p2tr_plain, p2tr_50aa, p2tr_50bb)]
    assert len(set(spec_variants)) == 1
    assert len(set(omit_variants)) == 1
    assert spec_variants[0] == (b"\x00\x01\x50", "9bd0e033712886fcb980d1c11828f7ba7496744106b0b06daa1254bf1ed69ed8")
    assert omit_variants[0] == (b"\x01\x50", "2847213288f0988543a76512fab09684131809d98baa8b93c2cd8a03a0e31d41")

    # 3. Orthogonality to FND-361602: on [P2MR(no annex), P2TR] and [P2MR(annex=0x50), P2TR], FND-361602 grouped writer
    # agrees with spec, whereas omit-non-P2MR still diverges while passing line 313 relational invariance.
    for p2mr_in, expected_spec, expected_omit in [
        (
            p2mr_annex50,
            (b"\x01\x50\x00", "822f51f5dd7f7f269bc9344b0eb6d9f290dad8eb8bcf7f89e92a78f1918d10e1"),
            (b"\x01\x50", "2847213288f0988543a76512fab09684131809d98baa8b93c2cd8a03a0e31d41"),
        ),
        (
            p2mr_noannex,
            (b"\x00\x00", "96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7"),
            (b"\x00", "6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d"),
        ),
    ]:
        tx_plain = [p2mr_in, p2tr_plain]
        tx_50aa = [p2mr_in, p2tr_50aa]
        assert sha_annexes_spec(tx_plain) == sha_annexes_spec(tx_50aa) == expected_spec
        assert sha_annexes_grouped_zeros_last(tx_plain) == expected_spec
        assert sha_annexes_omit_non_p2mr(tx_plain) == sha_annexes_omit_non_p2mr(tx_50aa) == expected_omit

    # 4. Consensus-valid P2WPKH co-input (cannot end witness with 0x50): spec 00 01 50 vs omit-non-P2MR 01 50.
    sp_v0 = sha_annexes_spec([p2wpkh_valid, p2mr_annex50])
    om_v0 = sha_annexes_omit_non_p2mr([p2wpkh_valid, p2mr_annex50])
    assert sp_v0[0] == b"\x00\x01\x50" and om_v0[0] == b"\x01\x50" and sp_v0[1] != om_v0[1]

    print("PASS: all sha_annexes non-P2MR 0x00 placeholder checks verified")
    print(f"  [P2TR, P2MR(0x50)] spec={spec_variants[0][0].hex()} sha256={spec_variants[0][1]}")
    print(f"  [P2TR, P2MR(0x50)] omit={omit_variants[0][0].hex()} sha256={omit_variants[0][1]}")
    print(f"  [P2MR(none), P2TR] spec=0000 sha256=96a296d224f285c67bee93c30f8a309157f0daa35dc5b87e410b78630a09cfc7")
    print(f"  [P2MR(none), P2TR] omit=00   sha256=6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d")


if __name__ == "__main__":
    main()
