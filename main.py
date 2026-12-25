
import csv
import os

import matplotlib.pyplot as plt

from qrng import (
    generate_quantum_bits,
    generate_classical_bits,
    analyse_bits
)

from qrng_advanced import (
    generate_noisy_bits,
    von_neumann_extractor
)


# Create output folder
os.makedirs("results", exist_ok=True)


def save_bits(filename, bits):

    path = os.path.join("results", filename)

    with open(path, "w") as file:
        file.write(bits)


def run_experiment():

    print("=" * 55)
    print("QUANTUM RANDOM NUMBER GENERATOR")
    print("COMPLETE EXPERIMENTAL EVALUATION")
    print("=" * 55)

    # 1. Ideal quantum simulator
    print("\n[1] GENERATING IDEAL QUANTUM BITS")

    quantum_bits, circuit = generate_quantum_bits(
        n_qubits=8,
        shots=5000
    )

    save_bits("quantum_bits.txt", quantum_bits)

    # 2. Classical PRNG
    print("\n[2] GENERATING CLASSICAL RANDOM BITS")

    classical_bits = generate_classical_bits(
        len(quantum_bits)
    )

    save_bits("classical_bits.txt", classical_bits)

    # 3. Noisy quantum simulator
    print("\n[3] GENERATING NOISY QUANTUM BITS")

    noisy_bits = generate_noisy_bits(
        n_qubits=8,
        shots=5000
    )

    save_bits("noisy_bits.txt", noisy_bits)

    # 4. Von Neumann extraction
    print("\n[4] APPLYING VON NEUMANN EXTRACTION")

    extracted_bits = von_neumann_extractor(noisy_bits)

    save_bits("extracted_bits.txt", extracted_bits)

    # 5. Statistical analysis
    datasets = [
        ("Ideal Quantum Simulator", quantum_bits),
        ("Classical PRNG", classical_bits),
        ("Noisy Quantum Simulator", noisy_bits),
        ("Von Neumann Extracted", extracted_bits)
    ]

    results = []

    for name, bits in datasets:

        print("\n" + "-" * 55)

        result = analyse_bits(bits, name)

        result["source"] = name
        result["total_bits"] = len(bits)

        results.append(result)

    # 6. Save CSV report
    csv_path = os.path.join(
        "results", "experiment_summary.csv"
    )

    fields = [
        "source",
        "total_bits",
        "zeros",
        "ones",
        "entropy",
        "chi_p",
        "runs_p"
    ]

    with open(csv_path, "w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()

        for result in results:
            writer.writerow({field: result[field] for field in fields})

    # 7. Generate comparison graph
    labels = [result["source"] for result in results]

    zero_percentages = [
        result["zeros"] / result["total_bits"] * 100
        for result in results
    ]

    one_percentages = [
        result["ones"] / result["total_bits"] * 100
        for result in results
    ]

    entropies = [
        result["entropy"] for result in results
    ]

    fig, axes = plt.subplots(1, 2, figsize=(15, 6))

    x = range(len(labels))

    axes[0].bar(
        x, zero_percentages,
        label="Zeros"
    )

    axes[0].bar(
        x, one_percentages,
        bottom=zero_percentages,
        label="Ones"
    )

    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(
        labels, rotation=20, ha="right"
    )
    axes[0].set_ylabel("Percentage")
    axes[0].set_title("Zero and One Distribution")
    axes[0].legend()

    axes[1].bar(labels, entropies)
    axes[1].set_ylim(0, 1.05)
    axes[1].set_ylabel("Entropy (bits/bit)")
    axes[1].set_title("Shannon Entropy Comparison")
    axes[1].tick_params(axis="x", rotation=20)

    plt.tight_layout()

    graph_path = os.path.join(
        "results", "qrng_comparison.png"
    )

    plt.savefig(graph_path, dpi=300)
    plt.show()

    print("\n" + "=" * 55)
    print("EXPERIMENT COMPLETED")
    print("=" * 55)

    print("Results saved in the results folder.")
    print("CSV report:", csv_path)
    print("Comparison graph:", graph_path)


if __name__ == "__main__":
    run_experiment()
