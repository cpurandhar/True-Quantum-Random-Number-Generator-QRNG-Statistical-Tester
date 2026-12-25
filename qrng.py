
import random
import numpy as np
import matplotlib.pyplot as plt

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from scipy.stats import chisquare, norm


# -------------------------------------------------
# 1. QUANTUM RANDOM BIT GENERATOR
# -------------------------------------------------

def generate_quantum_bits(n_qubits=8, shots=1000):
    circuit = QuantumCircuit(n_qubits, n_qubits)

    # Put every qubit into equal superposition
    for qubit in range(n_qubits):
        circuit.h(qubit)

    # Measure every qubit
    circuit.measure(range(n_qubits), range(n_qubits))

    simulator = AerSimulator()
    compiled_circuit = transpile(circuit, simulator)

    # memory=True preserves individual shot outcomes
    result = simulator.run(
        compiled_circuit,
        shots=shots,
        memory=True
    ).result()

    measurements = result.get_memory(compiled_circuit)

    # Combine the individual measurements into a bitstream
    bitstream = "".join(measurements)

    return bitstream, circuit


# -------------------------------------------------
# 2. CLASSICAL RANDOM BIT GENERATOR
# -------------------------------------------------

def generate_classical_bits(number_of_bits):
    return "".join(
        random.choice("01") for _ in range(number_of_bits)
    )


# -------------------------------------------------
# 3. RANDOMNESS TESTS
# -------------------------------------------------

def analyse_bits(bitstream, name):
    import math
    from scipy.stats import chisquare, norm

    bitstream = ''.join(bitstream.split())

    if not bitstream or any(bit not in "01" for bit in bitstream):
        raise ValueError("Bitstream must contain only 0s and 1s.")

    total = len(bitstream)
    zeros = bitstream.count("0")
    ones = bitstream.count("1")

    zero_percentage = (zeros / total) * 100
    one_percentage = (ones / total) * 100

    # Shannon entropy
    entropy = 0.0

    for count in (zeros, ones):
        if count > 0:
            probability = count / total
            entropy -= probability * math.log2(probability)

    # Pearson Chi-square test for equal proportions
    chi_p = chisquare([zeros, ones], f_exp=[total / 2, total / 2]).pvalue

    # Wald-Wolfowitz Runs test
    runs = 1 + sum(
        bitstream[i] != bitstream[i - 1]
        for i in range(1, total)
    )

    if zeros == 0 or ones == 0 or total < 2:
        runs_p = 0.0
    else:
        expected_runs = 1 + (2 * zeros * ones) / total

        variance = (
            2 * zeros * ones * (2 * zeros * ones - total)
            / (total**2 * (total - 1))
        )

        if variance <= 0:
            runs_p = 0.0
        else:
            # Continuity-corrected normal approximation
            z_score = max(0, abs(runs - expected_runs) - 0.5) / math.sqrt(variance)
            runs_p = 2 * norm.sf(z_score)

    print(f"\n--- {name} RESULTS ---")
    print(f"Total bits: {total}")
    print(f"Zeros: {zeros}")
    print(f"Ones: {ones}")
    print(f"Zero percentage: {zero_percentage:.2f}%")
    print(f"One percentage: {one_percentage:.2f}%")
    print(f"Shannon entropy: {entropy:.6f} bits/bit")
    print(f"Chi-square p-value: {chi_p:.3e}")
    print(f"Runs test p-value: {runs_p:.6f}")

    return {
        "name": name,
        "zeros": zeros,
        "ones": ones,
        "entropy": entropy,
        "chi_p": chi_p,
        "runs_p": runs_p
    }

# -------------------------------------------------
# 4. MAIN PROGRAM
# -------------------------------------------------

if __name__ == "__main__":

    print("QUANTUM RANDOM NUMBER GENERATOR")
    print("--------------------------------")

    quantum_bits, circuit = generate_quantum_bits(
        n_qubits=8,
        shots=1000
    )

    classical_bits = generate_classical_bits(
        len(quantum_bits)
    )

    print("\nQuantum Circuit:")
    print(circuit.draw())

    print("\nFirst 80 Quantum Bits:")
    print(quantum_bits[:80])

    quantum_results = analyse_bits(
        quantum_bits, "QUANTUM SIMULATOR"
    )

    classical_results = analyse_bits(
        classical_bits, "CLASSICAL PRNG"
    )

    # Save generated quantum bitstream
    with open("quantum_bits.txt", "w") as file:
        file.write(quantum_bits)

    # Compare zero and one frequencies
    labels = ["Quantum Simulator", "Classical PRNG"]
    zero_values = [
        quantum_results["zeros"],
        classical_results["zeros"]
    ]
    one_values = [
        quantum_results["ones"],
        classical_results["ones"]
    ]

    x = np.arange(len(labels))
    width = 0.35

    plt.bar(x - width / 2, zero_values, width, label="Zeros")
    plt.bar(x + width / 2, one_values, width, label="Ones")

    plt.xticks(x, labels)
    plt.ylabel("Number of bits")
    plt.title("QRNG and Classical PRNG Comparison")
    plt.legend()
    plt.tight_layout()
    plt.savefig("randomness_comparison.png")
    plt.show()

    print("\nBitstream saved as quantum_bits.txt")
    print("Graph saved as randomness_comparison.png")
    print("\nQRNG experiment completed.")
