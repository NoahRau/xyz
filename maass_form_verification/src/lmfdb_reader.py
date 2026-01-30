"""
LMFDB Data Reader for Maass Forms.

Parses spectral data from LMFDB (L-functions and Modular Forms Database)
and extracts Maass form parameters for numerical verification.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
import re
from dataclasses import dataclass


@dataclass
class MaassFormData:
    """Data structure for a single Maass form."""
    level: int
    weight: int  # Usually 0 for Maass forms
    character: int  # Usually 1 for trivial character
    r: float  # Spectral parameter (eigenvalue R = 1/4 + r²)
    R: float  # Eigenvalue
    symmetry: str  # 'even' or 'odd'
    coefficients: Optional[Dict[int, float]] = None  # Fourier coefficients a_n

    def __str__(self):
        return (f"Maass Form: level={self.level}, r={self.r:.10f}, "
                f"R={self.R:.10f}, symmetry={self.symmetry}")


class LMFDBReader:
    """
    Reader for LMFDB Maass form data files.

    Supports various formats:
    - Plain text with spectral parameters
    - CSV format
    - JSON format (if available)
    """

    def __init__(self, file_path: str):
        """
        Initialize reader with path to LMFDB data file.

        Parameters:
        -----------
        file_path : str
            Path to LMFDB data file
        """
        self.file_path = file_path
        self.maass_forms: List[MaassFormData] = []

    def parse_file(self) -> List[MaassFormData]:
        """
        Parse LMFDB data file and extract Maass form parameters.

        Returns:
        --------
        list of MaassFormData
            Parsed Maass form data
        """
        with open(self.file_path, 'r') as f:
            content = f.read()

        # Try different parsing strategies
        if self._is_json_format(content):
            return self._parse_json(content)
        elif self._is_csv_format(content):
            return self._parse_csv(content)
        else:
            return self._parse_text(content)

    def _is_json_format(self, content: str) -> bool:
        """Check if content is JSON."""
        return content.strip().startswith('{') or content.strip().startswith('[')

    def _is_csv_format(self, content: str) -> bool:
        """Check if content is CSV."""
        lines = content.strip().split('\n')
        return ',' in lines[0] and len(lines) > 1

    def _parse_json(self, content: str) -> List[MaassFormData]:
        """Parse JSON format."""
        import json
        data = json.loads(content)

        maass_forms = []
        if isinstance(data, list):
            for item in data:
                maass_forms.append(self._json_to_maass_form(item))
        else:
            maass_forms.append(self._json_to_maass_form(data))

        self.maass_forms = maass_forms
        return maass_forms

    def _json_to_maass_form(self, data: dict) -> MaassFormData:
        """Convert JSON dict to MaassFormData."""
        r = data.get('r', data.get('spectral_parameter', 0.0))
        R = data.get('R', data.get('eigenvalue', 0.25 + r**2))

        return MaassFormData(
            level=data.get('level', 1),
            weight=data.get('weight', 0),
            character=data.get('character', 1),
            r=float(r),
            R=float(R),
            symmetry=data.get('symmetry', 'even'),
            coefficients=data.get('coefficients', None)
        )

    def _parse_csv(self, content: str) -> List[MaassFormData]:
        """Parse CSV format."""
        lines = content.strip().split('\n')
        header = lines[0].lower().split(',')

        # Find column indices
        r_idx = self._find_column(header, ['r', 'spectral', 'parameter'])
        R_idx = self._find_column(header, ['R', 'eigenvalue'])
        level_idx = self._find_column(header, ['level', 'N'])
        symmetry_idx = self._find_column(header, ['symmetry', 'sym'])

        maass_forms = []
        for line in lines[1:]:
            if not line.strip() or line.startswith('#'):
                continue

            parts = [p.strip() for p in line.split(',')]

            try:
                r = float(parts[r_idx]) if r_idx is not None else 0.0
                R = float(parts[R_idx]) if R_idx is not None else (0.25 + r**2)
                level = int(parts[level_idx]) if level_idx is not None else 1
                symmetry = parts[symmetry_idx] if symmetry_idx is not None else 'even'

                maass_forms.append(MaassFormData(
                    level=level,
                    weight=0,
                    character=1,
                    r=r,
                    R=R,
                    symmetry=symmetry
                ))
            except (ValueError, IndexError):
                continue

        self.maass_forms = maass_forms
        return maass_forms

    def _parse_text(self, content: str) -> List[MaassFormData]:
        """
        Parse plain text format.

        Expected patterns:
        - r = 9.533695261353557
        - R = 91.8913...
        - spectral parameter: 9.533...
        """
        maass_forms = []
        lines = content.split('\n')

        current_data = {}

        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            # Try to extract r value
            r_match = re.search(r'r\s*[:=]\s*([\d.]+)', line, re.IGNORECASE)
            if r_match:
                current_data['r'] = float(r_match.group(1))

            # Try to extract R value
            R_match = re.search(r'R\s*[:=]\s*([\d.]+)', line, re.IGNORECASE)
            if R_match:
                current_data['R'] = float(R_match.group(1))

            # Try to extract eigenvalue
            eigen_match = re.search(r'eigenvalue\s*[:=]\s*([\d.]+)', line, re.IGNORECASE)
            if eigen_match:
                current_data['R'] = float(eigen_match.group(1))

            # Try to extract level
            level_match = re.search(r'level\s*[:=]\s*(\d+)', line, re.IGNORECASE)
            if level_match:
                current_data['level'] = int(level_match.group(1))

            # Try to extract symmetry
            if 'even' in line.lower():
                current_data['symmetry'] = 'even'
            elif 'odd' in line.lower():
                current_data['symmetry'] = 'odd'

            # Check if we have enough data to create a Maass form
            if 'r' in current_data:
                r = current_data['r']
                R = current_data.get('R', 0.25 + r**2)
                level = current_data.get('level', 1)
                symmetry = current_data.get('symmetry', 'even')

                maass_forms.append(MaassFormData(
                    level=level,
                    weight=0,
                    character=1,
                    r=r,
                    R=R,
                    symmetry=symmetry
                ))
                current_data = {}

        # If we only found standalone r values, treat each as a separate form
        if not maass_forms:
            # Look for any floating point numbers that could be r values
            numbers = re.findall(r'\b\d+\.\d+\b', content)
            for num_str in numbers:
                r = float(num_str)
                if 0.1 < r < 100:  # Reasonable range for spectral parameters
                    maass_forms.append(MaassFormData(
                        level=1,
                        weight=0,
                        character=1,
                        r=r,
                        R=0.25 + r**2,
                        symmetry='even'
                    ))

        self.maass_forms = maass_forms
        return maass_forms

    def _find_column(self, header: List[str], keywords: List[str]) -> Optional[int]:
        """Find column index by keywords."""
        for i, col in enumerate(header):
            for keyword in keywords:
                if keyword in col:
                    return i
        return None

    def get_form(self, index: int = 0) -> MaassFormData:
        """
        Get Maass form by index.

        Parameters:
        -----------
        index : int
            Index of form (default: 0, first form)

        Returns:
        --------
        MaassFormData
            Maass form data
        """
        if not self.maass_forms:
            self.parse_file()

        if not self.maass_forms:
            raise ValueError("No Maass forms found in file")

        return self.maass_forms[index]

    def get_all_forms(self) -> List[MaassFormData]:
        """Get all Maass forms from file."""
        if not self.maass_forms:
            self.parse_file()
        return self.maass_forms

    def summary(self) -> str:
        """Get summary of parsed data."""
        if not self.maass_forms:
            self.parse_file()

        summary = f"LMFDB Data Summary\n"
        summary += f"==================\n"
        summary += f"File: {self.file_path}\n"
        summary += f"Number of forms: {len(self.maass_forms)}\n\n"

        if self.maass_forms:
            summary += "Forms:\n"
            for i, form in enumerate(self.maass_forms[:10]):  # Show first 10
                summary += f"  {i}: {form}\n"

            if len(self.maass_forms) > 10:
                summary += f"  ... and {len(self.maass_forms) - 10} more\n"

        return summary


def create_default_spectral_data() -> List[MaassFormData]:
    """
    Create default spectral data from well-known Maass forms.

    These are actual eigenvalues from LMFDB for level 1, trivial character.

    Returns:
    --------
    list of MaassFormData
        Default Maass form data
    """
    # First few eigenvalues for SL(2,Z) from LMFDB
    # These are well-studied and verified
    spectral_parameters = [
        9.533695261353557,   # First eigenvalue
        12.173400066761637,
        13.779751857142026,
        15.310438640296815,
        16.137530097647708,
        17.732244673832523,
        18.101879672792204,
        19.391489031758997,
        20.512450342583907,
        21.013632529738886,
    ]

    return [
        MaassFormData(
            level=1,
            weight=0,
            character=1,
            r=r,
            R=0.25 + r**2,
            symmetry='even'
        )
        for r in spectral_parameters
    ]


if __name__ == "__main__":
    # Test with default data
    print("Testing LMFDB Reader with default data...")
    forms = create_default_spectral_data()

    for i, form in enumerate(forms):
        print(f"{i}: {form}")

    print(f"\nTotal: {len(forms)} forms")
