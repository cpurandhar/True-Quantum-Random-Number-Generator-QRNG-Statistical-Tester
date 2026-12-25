
import math

from qrng_advanced import (
    generate_noisy_bits,
    von_neumann_extractor
)


class QRNGBitPool:

    def __init__(self, bits):
        self.bits = bits
        self.position = 0

    def get_bits(self, number):
        end = self.position + number

        if end > len(self.bits):
            raise ValueError(
                "Not enough random bits remaining. "
                "Generate a larger bit pool."
            )

        result = self.bits[self.position:end]
        self.position = end

        return result

    def randbelow(self, upper_bound):
        """Generate an unbiased integer from 0 to upper_bound-1."""

        if upper_bound <= 0:
            raise ValueError("upper_bound must be positive")

        if upper_bound == 1:
            return 0

        number_of_bits = math.ceil(
            math.log2(upper_bound)
        )

        while True:

            candidate_bits = self.get_bits(number_of_bits)
            candidate = int(candidate_bits, 2)

            # Reject values outside the desired range
            if candidate < upper_bound:
                return candidate

    def randint(self, lower, upper):
        """Generate an integer in the inclusive range [lower, upper]."""

        if lower > upper:
            raise ValueError("Lower bound cannot exceed upper bound")

        return lower + self.randbelow(upper - lower + 1)

    def hexadecimal_token(self, length=32):
        """Generate a hexadecimal string from four-bit groups."""

        if length <= 0:
            raise ValueError("Length must be positive")

        hex_characters = "0123456789abcdef"
        token = ""

        for _ in range(length):
            value = int(self.get_bits(4), 2)
            token += hex_characters[value]

        return token


if __name__ == "__main__":

    print("\nQRNG UTILITY API")
    print("=" * 40)

    # Generate a larger raw bit pool
    raw_bits = generate_noisy_bits(
        n_qubits=8,
        shots=10000
    )

    # Apply Von Neumann extraction
    clean_bits = von_neumann_extractor(raw_bits)

    print("Raw bits:", len(raw_bits))
    print("Extracted bits:", len(clean_bits))

    # Create the utility
    qrng = QRNGBitPool(clean_bits)

    # Generate bounded integers
    print("\nRandom integers between 1 and 100:")

    for i in range(10):
        print(qrng.randint(1, 100))

    # Generate hexadecimal token
    print("\nGenerated hexadecimal token:")

    token = qrng.hexadecimal_token(32)

    print(token)

    print("\nRemaining bits:", len(clean_bits) - qrng.position)
