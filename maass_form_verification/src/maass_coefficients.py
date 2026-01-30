"""
High-Performance Maass Form Coefficient Generator using Hecke Relations.

This module implements the computation of Maass form coefficients a_n
using Hecke relations with Numba JIT compilation for performance.
"""

import numpy as np
from numba import jit
from typing import Dict, Union
import math


@jit(nopython=True)
def _is_prime_power(n, p):
    """Check if n is a power of prime p and return the exponent."""
    if n % p != 0:
        return 0
    k = 0
    temp = n
    while temp % p == 0:
        temp //= p
        k += 1
    if temp == 1:
        return k
    return 0


@jit(nopython=True)
def _gcd(a, b):
    """Compute GCD using Euclidean algorithm."""
    while b:
        a, b = b, a % b
    return a


@jit(nopython=True)
def _generate_coefficients_core(n_max, primes, a_primes):
    """
    Core JIT-compiled function to generate coefficients using Hecke relations.

    Parameters:
    -----------
    n_max : int
        Maximum n for which to compute a_n
    primes : np.ndarray
        Array of prime numbers (sorted)
    a_primes : np.ndarray
        Array of coefficient values a_p for each prime

    Returns:
    --------
    np.ndarray
        Array of coefficients a_n for n = 0, 1, ..., n_max
    """
    # Initialize coefficient array
    coeffs = np.zeros(n_max + 1, dtype=np.float64)
    coeffs[1] = 1.0  # a_1 = 1 by definition

    # Set prime coefficients
    for i in range(len(primes)):
        p = primes[i]
        if p <= n_max:
            coeffs[p] = a_primes[i]

    # Compute coefficients for all prime powers first
    for i in range(len(primes)):
        p = primes[i]
        if p > n_max:
            break

        a_p = a_primes[i]

        # a_{p^2}, a_{p^3}, etc. using recurrence relation:
        # a_{p^k} = a_p * a_{p^{k-1}} - a_{p^{k-2}}
        # where a_{p^0} = 1

        p_power = p * p  # Start with p^2
        a_prev_prev = 1.0  # a_{p^0}
        a_prev = a_p       # a_{p^1}

        while p_power <= n_max:
            a_current = a_p * a_prev - a_prev_prev
            coeffs[p_power] = a_current

            # Update for next iteration
            a_prev_prev = a_prev
            a_prev = a_current

            if p_power > n_max // p:  # Prevent overflow
                break
            p_power *= p

    # Now compute coefficients for composite numbers using multiplicativity
    # For a_n * a_m = a_{nm} when gcd(n,m) = 1
    # We iterate through all n and for each n, compute multiples

    for n in range(2, n_max + 1):
        if coeffs[n] != 0.0:
            # Already computed (prime or prime power)
            # Use it to compute multiples
            for m in range(2, n_max // n + 1):
                if _gcd(n, m) == 1 and coeffs[m] != 0.0:
                    nm = n * m
                    if nm <= n_max and coeffs[nm] == 0.0:
                        coeffs[nm] = coeffs[n] * coeffs[m]

    return coeffs


def generate_coefficients(n_max: int, prime_seeds: Union[Dict[int, float], np.ndarray]) -> np.ndarray:
    """
    Generate Maass form coefficients a_n up to n_max using Hecke relations.

    This function computes coefficients using:
    1. a_{p^k} = a_p * a_{p^{k-1}} - a_{p^{k-2}} for prime powers
    2. a_{nm} = a_n * a_m when gcd(n,m) = 1 (multiplicativity)

    Parameters:
    -----------
    n_max : int
        Maximum index n for computing a_n (e.g., 10_000_000)
    prime_seeds : dict or 2D array
        If dict: {prime: a_p_value, ...}
        If array: Nx2 array where [:, 0] are primes and [:, 1] are a_p values

    Returns:
    --------
    np.ndarray
        Array of shape (n_max + 1,) containing coefficients a_0, a_1, ..., a_{n_max}
        where a_0 = 0 and a_1 = 1

    Example:
    --------
    >>> prime_seeds = {2: 1.618, 3: -0.5, 5: 2.236, 7: -1.414}
    >>> coeffs = generate_coefficients(100, prime_seeds)
    >>> print(f"a_6 = {coeffs[6]:.4f}")  # a_6 = a_2 * a_3 = 1.618 * (-0.5)
    """
    # Parse input
    if isinstance(prime_seeds, dict):
        primes = np.array(sorted(prime_seeds.keys()), dtype=np.int64)
        a_primes = np.array([prime_seeds[p] for p in primes], dtype=np.float64)
    else:
        prime_seeds = np.asarray(prime_seeds)
        if prime_seeds.ndim == 2:
            primes = prime_seeds[:, 0].astype(np.int64)
            a_primes = prime_seeds[:, 1].astype(np.float64)
        else:
            raise ValueError("prime_seeds array must be 2D with shape (n_primes, 2)")

    # Sort by prime value to ensure correct order
    sort_idx = np.argsort(primes)
    primes = primes[sort_idx]
    a_primes = a_primes[sort_idx]

    # Call JIT-compiled core function
    return _generate_coefficients_core(n_max, primes, a_primes)


def get_maass_form_primes(r: float, num_primes: int = 100) -> Dict[int, float]:
    """
    Generate approximate a_p values for a Maass form with spectral parameter r.

    This is a placeholder that generates example values.
    For actual research, these should come from numerical computation.

    Parameters:
    -----------
    r : float
        Spectral parameter (e.g., 9.53)
    num_primes : int
        Number of primes to generate

    Returns:
    --------
    dict
        Dictionary mapping primes to their a_p coefficients
    """
    # Simple sieve to generate primes
    primes = []
    n = 2
    while len(primes) < num_primes:
        is_prime = True
        for p in primes:
            if p * p > n:
                break
            if n % p == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(n)
        n += 1

    # Generate example coefficients (in practice, these come from computation)
    # For demonstration: use a simple formula involving r
    result = {}
    for p in primes:
        # Example: oscillating values that decay with prime size
        # Real Maass form coefficients would come from solving differential equations
        result[p] = math.cos(r * math.log(p)) * (2.0 / math.sqrt(p))

    return result
