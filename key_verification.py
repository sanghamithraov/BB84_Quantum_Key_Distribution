"""
Educational final-key verification for a BB84 demonstration.

Alice and Bob independently compute a short SHA-256 verification tag from
their reconciled/privacy-amplified keys. They compare tags over the public
classical channel.

IMPORTANT:
- The classical channel must be authenticated in a real QKD system.
- This demo does not implement authentication or a complete QKD security proof.
- A short tag has a non-zero collision probability. Choose tag length based
  on a formal security target in a real implementation.
"""

import hashlib
import hmac


def _validate_bits(bits, name="key_bits"):
    values = list(bits)
    if not values:
        raise ValueError(f"{name} cannot be empty.")
    if any(bit not in (0, 1) for bit in values):
        raise ValueError(f"{name} must contain only 0 and 1.")
    return [int(bit) for bit in values]


def _key_bytes(bits):
    """Pack a bit sequence into bytes, preserving its original bit length."""
    bit_string = "".join(str(bit) for bit in bits)
    byte_length = (len(bit_string) + 7) // 8
    padded = bit_string.ljust(byte_length * 8, "0")
    return len(bit_string).to_bytes(8, "big") + int(padded, 2).to_bytes(
        byte_length, "big"
    )


def create_verification_tag(key_bits, tag_length=16):
    """
    Create a truncated SHA-256 tag.

    tag_length is measured in bytes (16 bytes = 128 bits).
    This is a teaching example, not a message-authentication protocol.
    """
    bits = _validate_bits(key_bits)
    tag_length = int(tag_length)

    if not 1 <= tag_length <= 32:
        raise ValueError("tag_length must be between 1 and 32 bytes.")

    digest = hashlib.sha256(_key_bytes(bits)).digest()
    return digest[:tag_length].hex()


def verify_final_keys(alice_key, bob_key, tag_length=16):
    """
    Compare Alice's and Bob's final keys using SHA-256 verification tags.

    Returns a dictionary containing the tags and verification result.
    """
    alice_bits = _validate_bits(alice_key, "alice_key")
    bob_bits = _validate_bits(bob_key, "bob_key")

    alice_tag = create_verification_tag(alice_bits, tag_length)
    bob_tag = create_verification_tag(bob_bits, tag_length)

    keys_match = hmac.compare_digest(alice_tag, bob_tag)

    return {
        "alice_tag": alice_tag,
        "bob_tag": bob_tag,
        "keys_match": keys_match,
        "status": "VERIFIED" if keys_match else "MISMATCH",
        "key_length": len(alice_bits) if len(alice_bits) == len(bob_bits) else None,
        "alice_key_length": len(alice_bits),
        "bob_key_length": len(bob_bits),
        "tag_length_bytes": int(tag_length),
        "authentication_note": (
            "Assumes an authenticated classical channel; authentication "
            "is not implemented by this module."
        ),
    }


def run_demo():
    """Run matching-key and mismatching-key tests."""
    alice_final_key = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1]
    bob_matching_key = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1]
    bob_different_key = [1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1]

    matching = verify_final_keys(alice_final_key, bob_matching_key)
    mismatching = verify_final_keys(alice_final_key, bob_different_key)

    print("MATCHING KEY TEST")
    print("Alice tag:", matching["alice_tag"])
    print("Bob tag:  ", matching["bob_tag"])
    print("Status:   ", matching["status"])
    assert matching["keys_match"] is True

    print("\nMISMATCHING KEY TEST")
    print("Alice tag:", mismatching["alice_tag"])
    print("Bob tag:  ", mismatching["bob_tag"])
    print("Status:   ", mismatching["status"])
    assert mismatching["keys_match"] is False

    print("\nSelf-test: PASSED")


if __name__ == "__main__":
    run_demo()
