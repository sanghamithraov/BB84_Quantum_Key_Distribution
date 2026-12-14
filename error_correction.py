"""
Educational BB84 error reconciliation using the Hamming (7, 4) code.

This is a teaching implementation, not a production QKD error-correction
protocol. It corrects at most one bit error per complete 7-bit block.
The final incomplete block is left unchanged.

Important: parity information disclosed during reconciliation leaks
information about the key. A later privacy-amplification stage must account
for this leakage.
"""


def _to_bits(values, name):
    """Validate and copy a sequence containing only 0 and 1."""
    bits = list(values)
    if any(bit not in (0, 1) for bit in bits):
        raise ValueError(f"{name} must contain only 0 and 1.")
    return [int(bit) for bit in bits]


def _parity(bits, positions):
    """Return XOR parity for the requested 1-based bit positions."""
    value = 0
    for position in positions:
        value ^= bits[position - 1]
    return value


def _syndrome(bits):
    """
    Hamming (7,4) syndrome.

    Parity-check groups:
      p1: positions 1, 3, 5, 7
      p2: positions 2, 3, 6, 7
      p4: positions 4, 5, 6, 7

    The returned integer identifies the erroneous 1-based bit position.
    Zero means no single-bit error was detected.
    """
    p1 = _parity(bits, (1, 3, 5, 7))
    p2 = _parity(bits, (2, 3, 6, 7))
    p4 = _parity(bits, (4, 5, 6, 7))
    return p1 + 2 * p2 + 4 * p4


def reconcile_keys(alice_key, bob_key):
    """
    Use Alice's parity information to correct Bob's key.

    Returns a dictionary containing:
      corrected_bob_key, errors_corrected, remaining_errors,
      complete_blocks, disclosed_parity_bits, and keys_match.

    Only complete 7-bit blocks are processed. Any trailing bits are copied
    unchanged. Multiple errors in one block are not guaranteed to be detected
    or corrected correctly by Hamming (7,4).
    """
    alice = _to_bits(alice_key, "alice_key")
    bob = _to_bits(bob_key, "bob_key")

    if len(alice) != len(bob):
        raise ValueError("Alice's and Bob's keys must have the same length.")

    corrected = bob.copy()
    complete_blocks = len(alice) // 7
    errors_corrected = 0

    for block_index in range(complete_blocks):
        start = block_index * 7
        alice_block = alice[start:start + 7]
        bob_block = corrected[start:start + 7]

        # Alice discloses three parity bits for this block.
        alice_syndrome = _syndrome(alice_block)
        bob_syndrome = _syndrome(bob_block)

        # The difference between syndromes identifies a single-bit error.
        error_position = alice_syndrome ^ bob_syndrome

        if 1 <= error_position <= 7:
            corrected[start + error_position - 1] ^= 1
            errors_corrected += 1

    remaining_errors = sum(a != b for a, b in zip(alice, corrected))

    return {
        "alice_key": alice,
        "bob_key": bob,
        "corrected_bob_key": corrected,
        "errors_corrected": errors_corrected,
        "remaining_errors": remaining_errors,
        "complete_blocks": complete_blocks,
        "disclosed_parity_bits": complete_blocks * 3,
        "keys_match": alice == corrected,
    }


if __name__ == "__main__":
    # Test one bit error in Bob's 7-bit block.
    alice_key = [1, 0, 1, 1, 0, 0, 1]
    bob_key = [1, 0, 0, 1, 0, 0, 1]

    result = reconcile_keys(alice_key, bob_key)

    print("Alice's key:        ", result["alice_key"])
    print("Bob's original key: ", result["bob_key"])
    print("Corrected Bob key:  ", result["corrected_bob_key"])
    print("Errors corrected:   ", result["errors_corrected"])
    print("Remaining errors:   ", result["remaining_errors"])
    print("Keys match:         ", result["keys_match"])
