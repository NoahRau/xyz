"""
Big Data Prime Number Loader and Generator.

This module provides three strategies for obtaining large sets of prime numbers:
1. Load from local cache file
2. Download from online sources
3. Generate using high-performance Sieve of Eratosthenes (Numba-optimized)
"""

import numpy as np
import os
import requests
from numba import jit
from typing import List, Optional
import time


@jit(nopython=True)
def _sieve_of_eratosthenes(limit: int) -> np.ndarray:
    """
    High-performance Sieve of Eratosthenes using Numba JIT compilation.

    Generates all primes up to and including limit in under 2 seconds for limit=10,000,000.

    Parameters:
    -----------
    limit : int
        Upper bound for prime generation

    Returns:
    --------
    np.ndarray
        Array of all prime numbers <= limit
    """
    # Create boolean array, True = potentially prime
    is_prime = np.ones(limit + 1, dtype=np.bool_)
    is_prime[0] = False
    is_prime[1] = False

    # Sieve
    for i in range(2, int(np.sqrt(limit)) + 1):
        if is_prime[i]:
            # Mark all multiples as composite
            for j in range(i * i, limit + 1, i):
                is_prime[j] = False

    # Extract primes
    primes = np.where(is_prime)[0]
    return primes


def generate_primes_fast(limit: int, show_time: bool = True) -> np.ndarray:
    """
    Generate all primes up to limit using optimized sieve.

    Parameters:
    -----------
    limit : int
        Upper bound for prime generation
    show_time : bool
        Whether to print timing information

    Returns:
    --------
    np.ndarray
        Array of prime numbers
    """
    if show_time:
        print(f"Generating primes up to {limit:,} using Sieve of Eratosthenes...")
        start = time.time()

    primes = _sieve_of_eratosthenes(limit)

    if show_time:
        elapsed = time.time() - start
        print(f"Generated {len(primes):,} primes in {elapsed:.3f} seconds")

    return primes


def download_primes(url: str, cache_file: str, timeout: int = 30) -> Optional[np.ndarray]:
    """
    Download prime numbers from URL and cache locally.

    Parameters:
    -----------
    url : str
        URL to download primes from
    cache_file : str
        Local file path to save downloaded data
    timeout : int
        Request timeout in seconds

    Returns:
    --------
    np.ndarray or None
        Array of primes if successful, None if download fails
    """
    try:
        print(f"Downloading primes from {url}...")
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()

        # Save to cache
        with open(cache_file, 'wb') as f:
            f.write(response.content)

        print(f"Downloaded and cached to {cache_file}")

        # Parse the file
        return load_primes_from_file(cache_file)

    except Exception as e:
        print(f"Download failed: {e}")
        return None


def load_primes_from_file(file_path: str) -> Optional[np.ndarray]:
    """
    Load primes from a local file.

    Supports formats:
    - CSV: one prime per line or comma-separated
    - NPY: NumPy binary format

    Parameters:
    -----------
    file_path : str
        Path to file containing primes

    Returns:
    --------
    np.ndarray or None
        Array of primes if successful, None if load fails
    """
    try:
        if file_path.endswith('.npy'):
            primes = np.load(file_path)
            print(f"Loaded {len(primes):,} primes from {file_path}")
            return primes

        # Try CSV/text format
        with open(file_path, 'r') as f:
            content = f.read()

        # Try different delimiters
        for delimiter in [',', '\n', ' ', ';']:
            try:
                primes = np.array([int(x.strip()) for x in content.split(delimiter) if x.strip()], dtype=np.int64)
                if len(primes) > 0 and primes[0] == 2:  # Sanity check
                    print(f"Loaded {len(primes):,} primes from {file_path}")
                    return primes
            except:
                continue

        print(f"Failed to parse {file_path}")
        return None

    except Exception as e:
        print(f"Failed to load from {file_path}: {e}")
        return None


def get_primes_up_to(
    limit: int,
    cache_dir: str = "data",
    download_urls: Optional[List[str]] = None,
    force_generate: bool = False
) -> np.ndarray:
    """
    Get primes up to limit using three-tiered strategy:
    1. Try loading from local cache
    2. Try downloading from URLs
    3. Generate using Sieve of Eratosthenes

    Parameters:
    -----------
    limit : int
        Upper bound for primes
    cache_dir : str
        Directory for cached prime files
    download_urls : list of str, optional
        URLs to try downloading from
    force_generate : bool
        If True, skip cache/download and generate directly

    Returns:
    --------
    np.ndarray
        Array of all primes up to limit
    """
    # Create cache directory if needed
    os.makedirs(cache_dir, exist_ok=True)

    cache_file_csv = os.path.join(cache_dir, f"primes_{limit}.csv")
    cache_file_npy = os.path.join(cache_dir, f"primes_{limit}.npy")

    # Strategy 1: Try local cache
    if not force_generate:
        for cache_file in [cache_file_npy, cache_file_csv]:
            if os.path.exists(cache_file):
                print(f"Found cached primes at {cache_file}")
                primes = load_primes_from_file(cache_file)
                if primes is not None and len(primes) > 0:
                    # Filter to limit
                    primes = primes[primes <= limit]
                    if len(primes) > 0:
                        return primes

    # Strategy 2: Try downloading
    if not force_generate and download_urls:
        for url in download_urls:
            primes = download_primes(url, cache_file_csv)
            if primes is not None and len(primes) > 0:
                primes = primes[primes <= limit]
                # Save in efficient binary format
                np.save(cache_file_npy, primes)
                return primes

    # Strategy 3: Generate using sieve (fallback, always works)
    print("Falling back to local generation...")
    primes = generate_primes_fast(limit, show_time=True)

    # Cache the result
    np.save(cache_file_npy, primes)
    print(f"Cached primes to {cache_file_npy}")

    return primes


def get_million_primes(cache_dir: str = "data") -> np.ndarray:
    """
    Get the first ~1 million primes (all primes up to ~15,485,863).

    This is a convenience function for getting a large set of primes.

    Parameters:
    -----------
    cache_dir : str
        Directory for cached files

    Returns:
    --------
    np.ndarray
        Array of approximately 1 million primes
    """
    # First million primes go up to 15,485,863
    # But for simplicity and to ensure we have enough, we'll use 16,000,000
    limit = 16_000_000

    # Try some known sources (these may or may not work)
    download_urls = [
        # Add URLs here if you find reliable sources
        # Example: "https://raw.githubusercontent.com/user/repo/main/primes.csv"
    ]

    return get_primes_up_to(limit, cache_dir, download_urls)


def get_primes_for_maass(n_max: int, cache_dir: str = "data") -> np.ndarray:
    """
    Get all primes up to n_max for Maass form coefficient computation.

    Parameters:
    -----------
    n_max : int
        Maximum n for coefficient computation
    cache_dir : str
        Cache directory

    Returns:
    --------
    np.ndarray
        All primes <= n_max
    """
    return get_primes_up_to(n_max, cache_dir)


if __name__ == "__main__":
    print("="*70)
    print("PRIME NUMBER LOADER - PERFORMANCE TEST")
    print("="*70)

    # Test 1: Generate primes up to 1 million
    print("\nTest 1: Primes up to 1,000,000")
    primes_1m = get_primes_up_to(1_000_000)
    print(f"First 10 primes: {primes_1m[:10]}")
    print(f"Last 10 primes: {primes_1m[-10:]}")

    # Test 2: Generate primes up to 10 million
    print("\nTest 2: Primes up to 10,000,000")
    primes_10m = get_primes_up_to(10_000_000)
    print(f"Count: {len(primes_10m):,}")
    print(f"Largest prime: {primes_10m[-1]:,}")

    # Test 3: Reload from cache (should be instant)
    print("\nTest 3: Reload from cache")
    primes_cached = get_primes_up_to(10_000_000)
    print(f"Loaded {len(primes_cached):,} primes from cache")

    print("\n" + "="*70)
    print("All tests completed!")
    print("="*70)
