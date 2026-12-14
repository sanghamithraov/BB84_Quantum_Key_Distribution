import random
from utils import encode_qubit, measure_qubit


def intercept_resend(alice_bits, alice_bases):
    """
    Eve intercepts each qubit, measures it in a random basis,
    and prepares a new qubit using her measurement result.
    """

    eve_bases = [
        random.randint(0, 1) for _ in alice_bits
    ]

    eve_bits = []
    resent_circuits = []

    for i in range(len(alice_bits)):
        # Alice prepares the original qubit
        circuit = encode_qubit(
            alice_bits[i],
            alice_bases[i]
        )

        # Eve measures it using her chosen basis
        eve_bit = measure_qubit(
            circuit,
            eve_bases[i]
        )

        eve_bits.append(eve_bit)

        # Eve prepares a replacement qubit
        resent_circuit = encode_qubit(
            eve_bit,
            eve_bases[i]
        )

        resent_circuits.append(resent_circuit)

    return eve_bits, eve_bases, resent_circuits