"""
High-Performance Parallel Computation of Maass Form Wave Function.

This module implements parallel, chunk-based computation of:
ψ(z) = √y Σ(n=1 to N) a_n * K_ir(2πny) * cos(2πnx)

where z = x + iy is a point in the upper half-plane.
"""

import numpy as np
from scipy.special import kv, kvp
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import cpu_count
from tqdm import tqdm
from typing import Tuple, Optional
import warnings

# Try to import mpmath for arbitrary precision Bessel functions
try:
    import mpmath
    HAS_MPMATH = True
except ImportError:
    HAS_MPMATH = False


def _compute_bessel_K_ir(r: float, z: np.ndarray, use_mpmath: bool = False) -> np.ndarray:
    """
    Compute modified Bessel function K_ir(z) for imaginary order ir.

    For Maass forms, we need K_{ir}(z) where r is real.
    This uses the fact that K_ir(z) is real for real z and real r.

    Parameters:
    -----------
    r : float
        Real parameter (order is ir)
    z : np.ndarray
        Real array of arguments
    use_mpmath : bool
        If True and mpmath available, use it for high precision (slow)
        If False, use fast approximation (default)

    Returns:
    --------
    np.ndarray
        K_ir(z) values
    """
    if use_mpmath and HAS_MPMATH:
        # Use mpmath for accurate computation with complex order (SLOW)
        result = np.zeros_like(z, dtype=np.complex128)
        for i, zi in enumerate(z):
            try:
                result[i] = complex(mpmath.besselk(1j * r, zi))
            except:
                # Fallback for problematic values
                result[i] = 0.0
        return result
    else:
        # Fast approximation for K_ir(z)
        # For large z: K_ir(z) ≈ sqrt(π/(2z)) * exp(-z) * [cos(r*log(z) - π/4) + O(1/z)]
        # This is the leading asymptotic term

        # Avoid log of very small numbers
        z_safe = np.maximum(z, 1e-10)

        # Asymptotic approximation
        result = np.sqrt(np.pi / (2 * z_safe)) * np.exp(-z) * np.cos(r * np.log(z_safe) - np.pi/4)

        return result


def _compute_chunk(args):
    """
    Worker function to compute a chunk of the sum.

    This runs in a separate process and computes:
    Σ(n=start to end) a_n * K_ir(2πny) * cos(2πnx)

    Parameters:
    -----------
    args : tuple
        (start, end, coeffs_chunk, x, y, r)

    Returns:
    --------
    tuple : (chunk_sum, chunk_error_bound, n_nans)
    """
    start, end, coeffs_chunk, x, y, r = args

    # Create array of indices for this chunk
    n_values = np.arange(start, end + 1)

    # Vectorized computation of arguments
    y_args = 2 * np.pi * n_values * y
    x_args = 2 * np.pi * n_values * x

    # Compute modified Bessel function K_ir for all n in chunk
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        bessel_values = _compute_bessel_K_ir(r, y_args)

    # Compute cosine values
    cos_values = np.cos(x_args)

    # Element-wise multiplication with coefficients
    # Handle NaN/missing coefficients
    valid_mask = ~np.isnan(coeffs_chunk)

    # Compute contribution for valid coefficients
    contributions = coeffs_chunk * bessel_values * cos_values
    chunk_sum = np.sum(contributions[valid_mask])

    # Estimate error bound for missing coefficients
    # Theoretical bound: |a_n| ~ n^(-1/2) (Ramanujan-Petersson bound)
    # Bessel function K_ir(y) ~ e^(-y) for large y
    invalid_indices = n_values[~valid_mask]

    if len(invalid_indices) > 0:
        # Conservative estimate: |a_n| ≤ 2/√n
        estimated_coeffs = 2.0 / np.sqrt(invalid_indices)
        bessel_invalid = np.abs(bessel_values[~valid_mask])
        cos_invalid = np.abs(cos_values[~valid_mask])
        chunk_error_bound = np.sum(estimated_coeffs * bessel_invalid * cos_invalid)
    else:
        chunk_error_bound = 0.0

    n_nans = np.sum(~valid_mask)

    return float(np.real(chunk_sum)), float(chunk_error_bound), int(n_nans)


def compute_psi_parallel(
    z: complex,
    coeffs: np.ndarray,
    r: float,
    n_max: Optional[int] = None,
    chunk_size: int = 50000,
    n_cores: Optional[int] = None,
    show_progress: bool = True
) -> Tuple[complex, float]:
    """
    Compute Maass form wave function ψ(z) using parallel chunk processing.

    ψ(z) = √y Σ(n=1 to N) a_n * K_ir(2πny) * cos(2πnx)

    Parameters:
    -----------
    z : complex
        Point in upper half-plane (Im(z) > 0)
    coeffs : np.ndarray
        Array of Maass form coefficients a_n (index n corresponds to a_n)
        coeffs[0] is ignored, coeffs[1] = a_1, etc.
    r : float
        Spectral parameter
    n_max : int, optional
        Maximum n to sum to (default: len(coeffs) - 1)
    chunk_size : int
        Number of terms to process per chunk (default: 50000)
    n_cores : int, optional
        Number of CPU cores to use (default: all available)
    show_progress : bool
        Whether to show progress bar (default: True)

    Returns:
    --------
    tuple : (psi_value, error_bound)
        - psi_value: computed value of ψ(z)
        - error_bound: estimated error from missing coefficients

    Example:
    --------
    >>> coeffs = generate_coefficients(1000000, prime_seeds)
    >>> z = 0.5 + 0.5j
    >>> r = 9.533695261353557
    >>> psi, error = compute_psi_parallel(z, coeffs, r)
    >>> print(f"ψ({z}) = {psi:.6f} ± {error:.6e}")
    """
    # Validate input
    if z.imag <= 0:
        raise ValueError("z must be in the upper half-plane (Im(z) > 0)")

    x = z.real
    y = z.imag

    if n_max is None:
        n_max = len(coeffs) - 1
    else:
        n_max = min(n_max, len(coeffs) - 1)

    if n_max < 1:
        return 0.0, 0.0

    # Determine number of cores
    if n_cores is None:
        n_cores = cpu_count()

    # Create chunks
    chunks = []
    start = 1
    while start <= n_max:
        end = min(start + chunk_size - 1, n_max)
        coeffs_chunk = coeffs[start:end+1].copy()  # Copy to avoid shared memory issues
        chunks.append((start, end, coeffs_chunk, x, y, r))
        start = end + 1

    n_chunks = len(chunks)

    # Process chunks in parallel
    total_sum = 0.0
    total_error_bound = 0.0
    total_nans = 0

    if show_progress:
        pbar = tqdm(total=n_chunks, desc="Computing ψ(z)", unit="chunk")

    with ProcessPoolExecutor(max_workers=n_cores) as executor:
        # Submit all chunks
        future_to_chunk = {executor.submit(_compute_chunk, chunk): i
                          for i, chunk in enumerate(chunks)}

        # Collect results as they complete
        for future in as_completed(future_to_chunk):
            chunk_sum, chunk_error, chunk_nans = future.result()
            total_sum += chunk_sum
            total_error_bound += chunk_error
            total_nans += chunk_nans

            if show_progress:
                pbar.update(1)

    if show_progress:
        pbar.close()
        if total_nans > 0:
            print(f"Warning: {total_nans} missing coefficients encountered")

    # Multiply by √y prefactor
    psi_value = np.sqrt(y) * total_sum
    error_bound = np.sqrt(y) * total_error_bound

    return psi_value, error_bound


def test_functional_equation(
    z: complex,
    coeffs: np.ndarray,
    r: float,
    n_max: Optional[int] = None,
    chunk_size: int = 50000,
    n_cores: Optional[int] = None,
    show_progress: bool = True
) -> dict:
    """
    Test the functional equation ψ(z) = ψ(-1/z) for a Maass form.

    Parameters:
    -----------
    z : complex
        Point in upper half-plane
    coeffs : np.ndarray
        Maass form coefficients
    r : float
        Spectral parameter
    n_max : int, optional
        Maximum n to sum to
    chunk_size : int
        Chunk size for parallel processing
    n_cores : int, optional
        Number of cores
    show_progress : bool
        Show progress bars

    Returns:
    --------
    dict : Results containing:
        - psi_z: value at z
        - psi_transformed: value at -1/z
        - error_z: error bound at z
        - error_transformed: error bound at -1/z
        - relative_difference: |ψ(z) - ψ(-1/z)| / |ψ(z)|
        - z_original: original z
        - z_transformed: -1/z
    """
    # Compute ψ(z)
    if show_progress:
        print(f"\nComputing ψ(z) at z = {z}")
    psi_z, error_z = compute_psi_parallel(
        z, coeffs, r, n_max, chunk_size, n_cores, show_progress
    )

    # Compute transformed point: -1/z
    # For Maass forms on SL(2,Z), the functional equation is ψ(z) = ψ(-1/z)
    z_transformed = -1.0 / z

    if show_progress:
        print(f"\nComputing ψ(-1/z) at -1/z = {z_transformed}")
    psi_transformed, error_transformed = compute_psi_parallel(
        z_transformed, coeffs, r, n_max, chunk_size, n_cores, show_progress
    )

    # Compute relative difference
    if abs(psi_z) > 1e-10:
        relative_diff = abs(psi_z - psi_transformed) / abs(psi_z)
    else:
        relative_diff = abs(psi_z - psi_transformed)

    return {
        'psi_z': psi_z,
        'psi_transformed': psi_transformed,
        'error_z': error_z,
        'error_transformed': error_transformed,
        'relative_difference': relative_diff,
        'absolute_difference': abs(psi_z - psi_transformed),
        'z_original': z,
        'z_transformed': z_transformed,
        'n_max': n_max if n_max else len(coeffs) - 1
    }


if __name__ == "__main__":
    # Quick test with small N
    print("Testing parallel computation module...")

    # Create simple test coefficients
    n_test = 10000
    coeffs_test = np.ones(n_test + 1)
    coeffs_test[0] = 0

    z_test = 0.5 + 0.5j
    r_test = 9.53

    psi, error = compute_psi_parallel(
        z_test, coeffs_test, r_test,
        chunk_size=1000, show_progress=True
    )

    print(f"\nResult: ψ({z_test}) = {psi:.6f}")
    print(f"Error bound: ±{error:.6e}")
    print("\nModule test completed!")
