"""
High-Precision LMFDB Data Parser.

Parses LMFDB Maass form data with full precision:
- Spectral parameter r with ~80+ decimal places
- Fourier coefficients a_n with error bounds

Uses Python's Decimal for arbitrary precision arithmetic.
"""

import json
import re
from decimal import Decimal, getcontext
from typing import List, Tuple, Dict
import numpy as np

# Set high precision for Decimal arithmetic
getcontext().prec = 100  # 100 decimal places


class LMFDBPreciseData:
    """High-precision Maass form data from LMFDB."""

    def __init__(self, json_file: str, coeff_file: str):
        """
        Initialize with LMFDB data files.

        Parameters:
        -----------
        json_file : str
            Path to JSON metadata file (e.g., maass.1.0.1.1.1.txt)
        coeff_file : str
            Path to coefficients file (e.g., maass.1.0.1.1.1.coefficients.txt)
        """
        self.json_file = json_file
        self.coeff_file = coeff_file

        # Parse data
        self.metadata = self._parse_json()
        self.coefficients, self.errors = self._parse_coefficients()

        # Extract key parameters
        self.r = Decimal(self.metadata['spectral_parameter'])
        self.R = Decimal('0.25') + self.r**2  # Eigenvalue
        self.level = self.metadata['level']
        self.symmetry = self.metadata['symmetry']

    def _parse_json(self) -> Dict:
        """Parse JSON metadata file."""
        with open(self.json_file, 'r') as f:
            # Skip comment line
            for line in f:
                if line.strip().startswith('{'):
                    return json.loads(line)
        raise ValueError("No JSON data found in file")

    def _parse_coefficients(self) -> Tuple[List[Decimal], List[Decimal]]:
        """
        Parse coefficients from text file.

        Format: [value +- error]

        Returns:
        --------
        tuple
            (coefficients, errors) as lists of Decimal
        """
        coefficients = []
        errors = []

        with open(self.coeff_file, 'r') as f:
            for line in f:
                line = line.strip()

                # Skip comments and empty lines
                if not line or line.startswith('#'):
                    continue

                # Parse format: [value +- error, value +- error, ...]
                # Extract all [value +- error] patterns
                pattern = r'\[([-\d.]+)\s+\+-\s+([\d.]+)'
                matches = re.findall(pattern, line)

                for value_str, error_str in matches:
                    try:
                        value = Decimal(value_str)
                        error = Decimal(error_str)
                        coefficients.append(value)
                        errors.append(error)
                    except:
                        continue

        return coefficients, errors

    def get_coefficients_as_float64(self, n_max: int = None) -> np.ndarray:
        """
        Get coefficients as float64 numpy array.

        Parameters:
        -----------
        n_max : int, optional
            Maximum number of coefficients

        Returns:
        --------
        array
            Coefficients as float64
        """
        if n_max is None:
            n_max = len(self.coefficients)
        else:
            n_max = min(n_max, len(self.coefficients))

        return np.array([float(c) for c in self.coefficients[:n_max]],
                       dtype=np.float64)

    def get_r_float64(self) -> float:
        """Get spectral parameter as float64."""
        return float(self.r)

    def summary(self) -> str:
        """Get data summary."""
        summary = "LMFDB High-Precision Data\n"
        summary += "=" * 60 + "\n"
        summary += f"Label: {self.metadata.get('maass_label', 'N/A')}\n"
        summary += f"Level: {self.level}\n"
        summary += f"Symmetry: {self.symmetry}\n"
        summary += f"\nSpectral Parameter r (full precision):\n"
        summary += f"  {self.r}\n"
        summary += f"\nEigenvalue R = 1/4 + r²:\n"
        summary += f"  {self.R}\n"
        summary += f"\nSpectral Error:\n"
        summary += f"  {self.metadata.get('spectral_error', 'N/A')}\n"
        summary += f"\nNumber of coefficients: {len(self.coefficients)}\n"
        summary += f"\nFirst 5 coefficients:\n"
        for i in range(min(5, len(self.coefficients))):
            summary += f"  a_{i+1} = {self.coefficients[i]:.20f} ± {self.errors[i]:.2e}\n"

        return summary

    def get_coefficient_precision(self, n: int) -> int:
        """
        Get number of significant decimal places for coefficient a_n.

        Parameters:
        -----------
        n : int
            Coefficient index (1-indexed)

        Returns:
        --------
        int
            Number of decimal places
        """
        if n < 1 or n > len(self.errors):
            return 0

        error = self.errors[n-1]
        if error == 0:
            return 100  # Maximum precision

        # Number of decimals = -log10(error)
        import math
        return max(0, int(-math.log10(float(error))))


def load_lmfdb_precise_data(
    json_file: str = "maass.1.0.1.1.1.txt",
    coeff_file: str = "maass.1.0.1.1.1.coefficients.txt"
) -> LMFDBPreciseData:
    """
    Load LMFDB data with full precision.

    Parameters:
    -----------
    json_file : str
        Path to JSON file
    coeff_file : str
        Path to coefficients file

    Returns:
    --------
    LMFDBPreciseData
        Parsed data
    """
    return LMFDBPreciseData(json_file, coeff_file)


if __name__ == "__main__":
    # Test parser
    print("Testing LMFDB High-Precision Parser...")
    print("=" * 70)

    try:
        data = load_lmfdb_precise_data()
        print(data.summary())

        print("\n" + "=" * 70)
        print("Precision Analysis:")
        print("=" * 70)

        print(f"\nSpectral parameter r has {len(str(data.r).split('.')[-1])} decimal places")

        print(f"\nCoefficient precisions (first 10):")
        for i in range(1, min(11, len(data.coefficients) + 1)):
            prec = data.get_coefficient_precision(i)
            print(f"  a_{i}: {prec} significant decimals")

        print("\n" + "=" * 70)
        print("Parser test completed!")

    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please ensure maass.1.0.1.1.1.txt and")
        print("maass.1.0.1.1.1.coefficients.txt are in the current directory")
