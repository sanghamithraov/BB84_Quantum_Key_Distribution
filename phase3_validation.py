"""
BEYOND THE CLASSICAL — Phase 3 combined validation
Run from the project folder:
    python phase3_validation.py

Tests the existing error_correction.py, privacy_amplification.py,
and key_verification.py modules together.
Educational validation only; not a production QKD security proof.
"""
import random

from error_correction import reconcile_keys
from privacy_amplification import toeplitz_hash, estimate_output_length
from key_verification import verify_final_keys


def check(label, condition):
    if not condition:
        raise AssertionError(f"FAILED: {label}")
    print(f"[PASS] {label}")


def expect_value_error(label, fn):
    try:
        fn()
    except ValueError:
        print(f"[PASS] {label}")
    else:
        raise AssertionError(f"FAILED: {label} (ValueError was not raised)")


def main():
    print("\n=== PHASE 3: CRYPTOGRAPHIC PIPELINE VALIDATION ===\n")

    # 1. Error reconciliation
    alice = [1, 0, 1, 1, 0, 0, 1]
    for position in range(7):
        bob = alice.copy()
        bob[position] ^= 1
        result = reconcile_keys(alice, bob)
        check(
            f"Hamming corrects a single error at bit position {position + 1}",
            result["keys_match"] and result["errors_corrected"] == 1
            and result["remaining_errors"] == 0,
        )

    identical = reconcile_keys(alice, alice)
    check("Identical keys remain identical", identical["keys_match"])
    expect_value_error(
        "Error correction rejects unequal key lengths",
        lambda: reconcile_keys([0, 1], [0]),
    )
    expect_value_error(
        "Error correction rejects invalid bit values",
        lambda: reconcile_keys([0, 2], [0, 1]),
    )

    # 2. Toeplitz privacy amplification
    source_key = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1]
    output_length = 6
    public_seed = [i % 2 for i in range(len(source_key) + output_length - 1)]
    hash_a = toeplitz_hash(source_key, output_length, public_seed)
    hash_b = toeplitz_hash(source_key, output_length, public_seed)
    check("Toeplitz output has requested length", len(hash_a["output_bits"]) == output_length)
    check(
        "Toeplitz seed has n + m - 1 bits",
        len(hash_a["seed_bits"]) == len(source_key) + output_length - 1,
    )
    check(
        "Same input and public seed produce identical output",
        hash_a["output_bits"] == hash_b["output_bits"],
    )
    expect_value_error(
        "Toeplitz hashing rejects an incorrectly sized seed",
        lambda: toeplitz_hash(source_key, output_length, public_seed[:-1]),
    )
    expect_value_error(
        "Toeplitz hashing rejects empty input",
        lambda: toeplitz_hash([], 1),
    )
    check(
        "Illustrative output-length estimator",
        estimate_output_length(100, 21, 16) == 63,
    )
    expect_value_error(
        "Output estimator rejects negative deductions",
        lambda: estimate_output_length(10, -1, 0),
    )

    # 3. Final key verification
    final_key = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1]
    matched = verify_final_keys(final_key, final_key.copy())
    check("Matching final keys are VERIFIED", matched["keys_match"] and matched["status"] == "VERIFIED")
    altered_key = final_key.copy()
    altered_key[-1] ^= 1
    mismatched = verify_final_keys(final_key, altered_key)
    check("Different final keys are rejected", not mismatched["keys_match"] and mismatched["status"] == "MISMATCH")
    expect_value_error(
        "Key verification rejects empty keys",
        lambda: verify_final_keys([], [1]),
    )

    # 4. Integrated end-to-end post-processing path
    rng = random.Random(42)
    alice_long = [rng.randrange(2) for _ in range(140)]
    bob_noisy = alice_long.copy()

    # Inject exactly one error into each of 20 complete Hamming blocks.
    for block in range(20):
        bob_noisy[block * 7 + (block % 7)] ^= 1

    reconciliation = reconcile_keys(alice_long, bob_noisy)
    check(
        "Integrated Hamming reconciliation fixes all 20 injected errors",
        reconciliation["keys_match"] and reconciliation["errors_corrected"] == 20,
    )

    compressed_length = estimate_output_length(
        len(alice_long),
        reconciliation["disclosed_parity_bits"],
        16,
    )
    alice_hash = toeplitz_hash(alice_long, compressed_length)
    bob_hash = toeplitz_hash(
        reconciliation["corrected_bob_key"],
        compressed_length,
        alice_hash["seed_bits"],
    )
    final_check = verify_final_keys(alice_hash["output_bits"], bob_hash["output_bits"])
    check(
        "Integrated correction → privacy amplification → verification",
        final_check["keys_match"] and final_check["status"] == "VERIFIED",
    )

    print("\n=== PHASE 3 RESULT: ALL TESTS PASSED ===")
    print(f"Integrated input key: {len(alice_long)} bits")
    print(f"Parity bits disclosed: {reconciliation['disclosed_parity_bits']}")
    print(f"Illustrative output key: {compressed_length} bits")
    print("Final demonstration keys: MATCH")
    print("\nNote: output-length deduction is illustrative, not a finite-key security bound.")
    print("Note: SHA-256 tags do not authenticate the classical channel.")
    print("Note: Hamming (7,4) is a teaching code, not production QKD reconciliation.")


if __name__ == "__main__":
    main()
