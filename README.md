# Quantum Random Number Generator (QRNG) — Internship Project

## Project status
This project implements and evaluates quantum-circuit-based random bit generation in the **Qiskit Aer simulator**, compares it with a classical pseudorandom baseline, models readout noise, applies a Von Neumann extractor, and demonstrates random utility generation.

> **Important scope statement:** The current implementation uses a classical simulator. It is a simulation study of a quantum circuit, not a measurement of physical quantum entropy from a quantum processor. Do not describe the generated output as hardware-originated quantum randomness.

## Modules
- `qrng.py` — ideal Hadamard-circuit simulation, classical PRNG baseline, and statistical analysis.
- `qrng_advanced.py` — readout-noise simulation and Von Neumann extraction.
- `qrng_utilities.py` — bit-pool utilities, rejection-sampled bounded integers, and hexadecimal strings.
- `main.py` — consolidated experiment runner and CSV/plot generation.

The source files above are part of the user's existing working project and should be copied into this folder from the working QRNG_Project directory. They are not reconstructed in this documentation package.

## Experimental configuration
- Quantum circuit: Hadamard gates followed by computational-basis measurement.
- Simulator: Qiskit Aer.
- Noise model: asymmetric readout error; a true `1` is reported as `0` with probability 0.10.
- Extractor: non-overlapping pairs; `01 -> 0`, `10 -> 1`, `00` and `11` discarded.
- Statistical tests: empirical Shannon entropy, Pearson chi-square goodness-of-fit against equal zero/one proportions, and Wald–Wolfowitz runs test.

## Latest observed results
See `results/experiment_summary.csv` and the PNG figures. These are one experimental run and will vary between executions.

## Interpretation cautions
- A p-value above 0.05 means the test did not detect a statistically significant departure under its assumptions; it does not prove randomness.
- Shannon entropy computed from the observed zero/one frequency measures marginal balance, not serial independence or cryptographic unpredictability.
- The Von Neumann extractor reduces static bias under suitable assumptions, especially independent identically distributed input bits. It does not repair arbitrary correlations or certify cryptographic security.
- Python's `random` module is not a cryptographically secure random-number generator.
- Do not use this demonstration to generate production cryptographic keys, passwords, or security tokens.

## Environment
The working environment used Python 3.12 and packages including `qiskit`, `qiskit-aer`, `numpy`, `scipy`, and `matplotlib`. Record the exact installed versions from your machine with:
```bash
python --version
python -m pip show qiskit qiskit-aer numpy scipy matplotlib
```

## Run
From the project directory, activate the virtual environment and execute:
```bash
python main.py
```
