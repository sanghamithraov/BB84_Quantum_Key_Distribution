"""Educational BB84 protocol simulation.

This module demonstrates quantum-state preparation, measurement, sifting,
sample-based QBER estimation, and candidate-key acceptance.

IMPORTANT: This is an educational simulator, not a production-secure QKD
implementation. The sample QBER threshold is illustrative and is not a
finite-key security proof.
"""

import secrets

from utils import encode_qubit, measure_qubit
from eavesdropper import intercept_resend


def _validate_positive_integer(value, name):
    """Reject booleans, non-integers, and integers below one."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer.")


def generate_random_bits(n):
    """Generate n cryptographically strong random bits."""
    _validate_positive_integer(n, "n")
    return [secrets.randbits(1) for _ in range(n)]


def generate_random_bases(n):
    """Generate n cryptographically strong random basis choices (0 or 1)."""
    _validate_positive_integer(n, "n")
    return [secrets.randbits(1) for _ in range(n)]


def calculate_qber(alice_key, bob_key):
    """Return (QBER percentage, error count) for two equally sized bit lists."""
    if len(alice_key) != len(bob_key):
        raise ValueError(
            "Alice's and Bob's keys must have the same length to calculate QBER."
        )

    if any(bit not in (0, 1) for bit in alice_key):
        raise ValueError("Alice's key must contain only binary bits (0 or 1).")
    if any(bit not in (0, 1) for bit in bob_key):
        raise ValueError("Bob's key must contain only binary bits (0 or 1).")

    if not alice_key:
        return 0.0, 0

    errors = sum(a != b for a, b in zip(alice_key, bob_key))
    qber = errors / len(alice_key) * 100
    return qber, errors



def calculate_qber_confidence_interval(errors, sample_size, confidence=0.95):
    """Return a Wilson score interval for QBER as percentages.

    This interval describes sampling uncertainty; it is not a finite-key
    security proof for BB84.
    """
    if isinstance(errors, bool) or not isinstance(errors, int) or errors < 0:
        raise ValueError("errors must be a non-negative integer.")
    if (isinstance(sample_size, bool) or not isinstance(sample_size, int)
            or sample_size < 0):
        raise ValueError("sample_size must be a non-negative integer.")
    if errors > sample_size:
        raise ValueError("errors cannot exceed sample_size.")
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between 0 and 1.")

    if sample_size == 0:
        return None, None

    # z=1.959963984540054 is the two-sided 95% normal quantile.
    # Other confidence levels use statistics.NormalDist (Python standard library).
    from statistics import NormalDist
    z = NormalDist().inv_cdf(0.5 + confidence / 2)

    p = errors / sample_size
    z2 = z * z
    denominator = 1 + z2 / sample_size
    centre = (p + z2 / (2 * sample_size)) / denominator
    margin = (
        z * ((p * (1 - p) / sample_size + z2 / (4 * sample_size**2)) ** 0.5)
        / denominator
    )
    lower = max(0.0, centre - margin) * 100
    upper = min(1.0, centre + margin) * 100
    return lower, upper

def _validate_run_parameters(n, sample_fraction, threshold, eve_enabled):
    _validate_positive_integer(n, "n")

    if (isinstance(sample_fraction, bool)
            or not isinstance(sample_fraction, (int, float))
            or not 0 < sample_fraction <= 1):
        raise ValueError("sample_fraction must be greater than 0 and at most 1.")

    if (isinstance(threshold, bool)
            or not isinstance(threshold, (int, float))
            or not 0 <= threshold <= 100):
        raise ValueError("threshold must be between 0 and 100.")

    if not isinstance(eve_enabled, bool):
        raise ValueError("eve_enabled must be True or False.")


def run_bb84(n=100, eve_enabled=False, sample_fraction=0.2,
             threshold=11.0):
    """Run one educational BB84 simulation and return its results.

    The return dictionary preserves the keys used by the project's UI and
    downstream cryptographic-pipeline modules.
    """
    _validate_run_parameters(n, sample_fraction, threshold, eve_enabled)

    alice_bits = generate_random_bits(n)
    alice_bases = generate_random_bases(n)
    bob_bases = generate_random_bases(n)

    eve_bits = []
    eve_bases = []

    if eve_enabled:
        eve_bits, eve_bases, resent_circuits = intercept_resend(
            alice_bits, alice_bases
        )
        if len(resent_circuits) != n:
            raise RuntimeError(
                "Eavesdropper module must return exactly n resent circuits."
            )
    else:
        resent_circuits = [
            encode_qubit(alice_bits[i], alice_bases[i])
            for i in range(n)
        ]

    bob_bits = [
        measure_qubit(resent_circuits[i], bob_bases[i])
        for i in range(n)
    ]

    if len(bob_bits) != n:
        raise RuntimeError("Measurement must return exactly n Bob bits.")

    # 1. Sift: retain positions where Alice and Bob used the same basis.
    sifted_indices = [
        i for i in range(n)
        if alice_bases[i] == bob_bases[i]
    ]

    sifted_alice = [alice_bits[i] for i in sifted_indices]
    sifted_bob = [bob_bits[i] for i in sifted_indices]

    # 2. Randomly select a sample for public security testing.
    sample_size = (
        min(len(sifted_indices), max(
            1, round(len(sifted_indices) * sample_fraction)
        ))
        if sifted_indices else 0
    )

    # SystemRandom uses the operating system's cryptographic random source.
    sample_positions = sorted(
        secrets.SystemRandom().sample(
            range(len(sifted_indices)), sample_size
        )
    )

    sample_alice = [sifted_alice[i] for i in sample_positions]
    sample_bob = [sifted_bob[i] for i in sample_positions]

    # 3. Estimate QBER using only the disclosed sample.
    sample_qber, sample_errors = calculate_qber(
        sample_alice, sample_bob
    )
    qber_ci_lower, qber_ci_upper = calculate_qber_confidence_interval(
        sample_errors, len(sample_alice), confidence=0.95
    )

    # 4. Remove publicly disclosed sample bits.
    sample_position_set = set(sample_positions)

    remaining_alice = [
        bit for i, bit in enumerate(sifted_alice)
        if i not in sample_position_set
    ]
    remaining_bob = [
        bit for i, bit in enumerate(sifted_bob)
        if i not in sample_position_set
    ]

    # 5. Decide whether to accept or reject the candidate key.
    # This is an illustrative threshold decision, not a security proof.
    key_accepted = (
        bool(remaining_alice)
        and sample_qber <= threshold
    )

    return {
        "alice_bits": alice_bits,
        "alice_bases": alice_bases,
        "bob_bases": bob_bases,
        "bob_bits": bob_bits,
        "eve_bits": eve_bits,
        "eve_bases": eve_bases,

        "sifted_alice": sifted_alice,
        "sifted_bob": sifted_bob,
        "sifted_length": len(sifted_alice),

        "sample_positions": sample_positions,
        "sample_alice": sample_alice,
        "sample_bob": sample_bob,
        "sample_size": sample_size,
        "sample_errors": sample_errors,
        "sample_qber": sample_qber,
        "qber_confidence_level": 0.95,
        "qber_ci_lower": qber_ci_lower,
        "qber_ci_upper": qber_ci_upper,

        "remaining_alice": remaining_alice,
        "remaining_bob": remaining_bob,
        "remaining_key_length": len(remaining_alice),

        "errors": sample_errors,
        "qber": sample_qber,
        "key_accepted": key_accepted,
        "threshold": threshold,
        "eve_enabled": eve_enabled
    }


def display_results(results):
    print("\n========== BB84 SECURITY REPORT ==========")
    print("Qubits transmitted:", len(results["alice_bits"]))
    print("Sifted key length:", results["sifted_length"])
    print("Sample disclosed:", results["sample_size"])
    print("Sample errors:", results["sample_errors"])
    print(f"Sample QBER: {results['sample_qber']:.2f}%")
    if results.get("qber_ci_lower") is not None:
        print(
            "95% Wilson QBER interval: "
            f"{results['qber_ci_lower']:.2f}%–"
            f"{results['qber_ci_upper']:.2f}%"
        )
    else:
        print("95% Wilson QBER interval: unavailable (empty sample)")
    print("Remaining candidate key:", results["remaining_key_length"])

    if results["key_accepted"]:
        print("SECURITY VERDICT: ACCEPTED")
    else:
        print("SECURITY VERDICT: REJECTED")

    print("Eavesdropper active:", results["eve_enabled"])


if __name__ == "__main__":
    normal_results = run_bb84(n=200, eve_enabled=False)
    display_results(normal_results)

    eve_results = run_bb84(n=200, eve_enabled=True)
    display_results(eve_results)
