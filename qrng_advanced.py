
import numpy as np
import matplotlib.pyplot as plt

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError

from qrng import analyse_bits


# 1. Generate quantum bits with readout noise

def generate_noisy_bits(n_qubits=8, shots=2000):

    circuit = QuantumCircuit(n_qubits, n_qubits)

    for q in range(n_qubits):
        circuit.h(q)

    circuit.measure(range(n_qubits), range(n_qubits))

    # Measurement error:
    # True 0 -> reported 0 with 100% probability
    # True 1 -> reported 0 with 10% probability
    readout_error = ReadoutError([
        [1.0, 0.0],
        [0.10, 0.90]
    ])

    noise_model = NoiseModel()
    noise_model.add_all_qubit_readout_error(readout_error)

    simulator = AerSimulator(noise_model=noise_model)
    compiled = transpile(circuit, simulator)

    result = simulator.run(
        compiled,
        shots=shots,
        memory=True
    ).result()

    measurements = result.get_memory(compiled)

    # Preserve individual shot order
    bitstream = "".join(
        item.replace(" ", "") for item in measurements
    )

    return bitstream


# 2. Von Neumann extractor

def von_neumann_extractor(raw_bits):

    extracted = []

    # Examine consecutive, non-overlapping pairs
    for i in range(0, len(raw_bits) - 1, 2):

        pair = raw_bits[i:i + 2]

        if pair == "01":
            extracted.append("0")

        elif pair == "10":
            extracted.append("1")

        # 00 and 11 are discarded

    return "".join(extracted)


# 3. Main experiment

if __name__ == "__main__":

    print("\nQRNG NOISE AND DEBIASING EXPERIMENT")
    print("=" * 45)

    noisy_bits = generate_noisy_bits(
        n_qubits=8,
        shots=2000
    )

    print("\nRAW NOISY BITSTREAM")
    raw_results = analyse_bits(
        noisy_bits, "NOISY QUANTUM SIMULATOR"
    )

    clean_bits = von_neumann_extractor(noisy_bits)

    print("\nVON NEUMANN EXTRACTED BITSTREAM")

    if len(clean_bits) >= 2:
        clean_results = analyse_bits(
            clean_bits, "POST-PROCESSED BITSTREAM"
        )
    else:
        print("Not enough extracted bits for statistical testing.")
        clean_results = None

    print("\nEXTRACTION SUMMARY")
    print("Raw bits:", len(noisy_bits))
    print("Extracted bits:", len(clean_bits))

    if len(noisy_bits) > 0:
        efficiency = len(clean_bits) / len(noisy_bits) * 100
        print(f"Extraction efficiency: {efficiency:.2f}%")

    # Save both bitstreams
    with open("noisy_bits.txt", "w") as f:
        f.write(noisy_bits)

    with open("extracted_bits.txt", "w") as f:
        f.write(clean_bits)

    # Plot the comparison
    labels = ["Raw Noisy", "Extracted"]
    zeros = [
        raw_results["zeros"],
        clean_results["zeros"] if clean_results else 0
    ]
    ones = [
        raw_results["ones"],
        clean_results["ones"] if clean_results else 0
    ]

    x = np.arange(len(labels))
    width = 0.35

    plt.bar(x - width / 2, zeros, width, label="Zeros")
    plt.bar(x + width / 2, ones, width, label="Ones")

    plt.xticks(x, labels)
    plt.ylabel("Number of bits")
    plt.title("Before and After Von Neumann Extraction")
    plt.legend()
    plt.tight_layout()
    plt.savefig("noise_extraction_comparison.png")
    plt.show()

    print("\nFiles saved:")
    print("noisy_bits.txt")
    print("extracted_bits.txt")
    print("noise_extraction_comparison.png")
