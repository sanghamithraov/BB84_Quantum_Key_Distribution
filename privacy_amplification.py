"""
Educational BB84 privacy amplification using a Toeplitz universal hash.

This module compresses a reconciled bit string using a Toeplitz matrix over GF(2).
It is a teaching implementation, not a complete finite-key security proof.

Important:
- The caller must choose output_length using a justified security analysis.
- The helper estimate_output_length() is only a conservative classroom
  illustration, not a composable-security parameter calculation.
- This module does not itself prove secrecy or authenticate communication.
"""

import hashlib
import secrets


def _validate_bits(bits, name="bits"):
    values = list(bits)
    if any(bit not in (0, 1) for bit in values):
        raise ValueError(f"{name} must contain only 0 and 1.")
    return [int(bit) for bit in values]


def _toeplitz_seed_length(input_length, output_length):
    if input_length < 1 or output_length < 1:
        raise ValueError("Input and output lengths must both be positive.")
    return input_length + output_length - 1


def _bits_from_seed(seed, required_length):
    seed_bits = _validate_bits(seed, "seed")
    if len(seed_bits) != required_length:
        raise ValueError(
            f"Toeplitz seed must contain exactly {required_length} bits."
        )
    return seed_bits


def toeplitz_hash(input_bits, output_length, seed=None):
    """
    Hash input_bits to output_length bits using a Toeplitz matrix over GF(2).

    A Toeplitz matrix is constant along each descending diagonal. For an
    m-by-n matrix, n + m - 1 seed bits define all its entries.

    Returns:
        {
            "output_bits": list[int],
            "seed_bits": list[int],
            "input_length": int,
            "output_length": int
        }
    """
    bits = _validate_bits(input_bits, "input_bits")
    n = len(bits)
    m = int(output_length)

    if n == 0:
        raise ValueError("input_bits cannot be empty.")
    if m <= 0:
        raise ValueError("output_length must be positive.")
    if m > n:
        raise ValueError("output_length cannot exceed input length.")

    seed_length = _toeplitz_seed_length(n, m)
    if seed is None:
        seed_bits = [secrets.randbits(1) for _ in range(seed_length)]
    else:
        seed_bits = _bits_from_seed(seed, seed_length)

    output = []
    # Matrix entry T[row, col] = seed[row - col + n - 1].
    for row in range(m):
        value = 0
        for col in range(n):
            value ^= seed_bits[row - col + n - 1] & bits[col]
        output.append(value)

    return {
        "output_bits": output,
        "seed_bits": seed_bits,
        "input_length": n,
        "output_length": m,
    }


def bits_to_string(bits):
    """Convert a bit sequence into a string such as '10101'."""
    return "".join(str(bit) for bit in _validate_bits(bits))


def estimate_output_length(
    input_length,
    disclosed_bits=0,
    security_margin_bits=16,
):
    """
    Return an illustrative output length after subtracting disclosed bits
    and a user-selected margin.

    This is NOT a formal QKD security bound. Do not use it to claim a
    production-secure key length.
    """
    input_length = int(input_length)
    disclosed_bits = int(disclosed_bits)
    security_margin_bits = int(security_margin_bits)

    if input_length < 0 or disclosed_bits < 0 or security_margin_bits < 0:
        raise ValueError("Lengths and margins cannot be negative.")

    return max(0, input_length - disclosed_bits - security_margin_bits)


def run_demo():
    """Run a deterministic example and a few basic checks."""
    reconciled_key = [1, 0, 1, 1, 0, 0, 1, 0]
    output_length = 4

    # For n=8 and m=4, a Toeplitz seed has n + m - 1 = 11 bits.
    fixed_seed = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0]

    result = toeplitz_hash(
        reconciled_key,
        output_length=output_length,
        seed=fixed_seed,
    )

    print("Reconciled key:       ", bits_to_string(reconciled_key))
    print("Toeplitz seed:        ", bits_to_string(result["seed_bits"]))
    print("Privacy-amplified key:", bits_to_string(result["output_bits"]))
    print("Input length:         ", result["input_length"])
    print("Output length:        ", result["output_length"])

    illustrative_length = estimate_output_length(
        input_length=64,
        disclosed_bits=12,
        security_margin_bits=16,
    )
    print("Illustrative output length for 64 input bits:", illustrative_length)

    assert len(result["output_bits"]) == output_length
    assert len(result["seed_bits"]) == len(reconciled_key) + output_length - 1
    print("Self-test: PASSED")


if __name__ == "__main__":
    run_demo()
