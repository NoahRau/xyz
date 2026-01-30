"""
Tests for Maass form coefficient generation with performance benchmarks.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import numpy as np
import time
from maass_coefficients import generate_coefficients, get_maass_form_primes


def test_basic_properties():
    """Test basic mathematical properties of the coefficients."""
    print("\n" + "="*60)
    print("TEST 1: Basic Properties")
    print("="*60)

    prime_seeds = {2: 1.5, 3: -0.8, 5: 2.0}
    coeffs = generate_coefficients(30, prime_seeds)

    # Test a_1 = 1
    assert coeffs[1] == 1.0, "a_1 must be 1"
    print("✓ a_1 = 1.0")

    # Test prime values are set correctly
    assert coeffs[2] == 1.5, "a_2 should match input"
    assert coeffs[3] == -0.8, "a_3 should match input"
    assert coeffs[5] == 2.0, "a_5 should match input"
    print("✓ Prime coefficients set correctly")

    # Test prime power relation: a_{p^2} = a_p * a_p - 1
    # (since a_{p^0} = 1)
    a_4 = 1.5 * 1.5 - 1.0  # a_4 = a_2 * a_2 - a_{2^0}
    assert abs(coeffs[4] - a_4) < 1e-10, f"a_4 = {coeffs[4]}, expected {a_4}"
    print(f"✓ a_4 = a_2² - 1 = {coeffs[4]:.6f}")

    # Test multiplicativity: a_6 = a_2 * a_3 (since gcd(2,3) = 1)
    a_6 = 1.5 * (-0.8)
    assert abs(coeffs[6] - a_6) < 1e-10, f"a_6 = {coeffs[6]}, expected {a_6}"
    print(f"✓ a_6 = a_2 * a_3 = {coeffs[6]:.6f}")

    # Test a_10 = a_2 * a_5
    a_10 = 1.5 * 2.0
    assert abs(coeffs[10] - a_10) < 1e-10, f"a_10 = {coeffs[10]}, expected {a_10}"
    print(f"✓ a_10 = a_2 * a_5 = {coeffs[10]:.6f}")

    print("\n✓ All basic property tests passed!")


def test_prime_power_recurrence():
    """Test the prime power recurrence relation in detail."""
    print("\n" + "="*60)
    print("TEST 2: Prime Power Recurrence")
    print("="*60)

    prime_seeds = {2: 1.414, 3: 1.732}
    coeffs = generate_coefficients(100, prime_seeds)

    # For p=2: a_{2^k} = a_2 * a_{2^{k-1}} - a_{2^{k-2}}
    a_2 = 1.414
    a_2_0 = 1.0  # a_1
    a_2_1 = a_2  # a_2
    a_2_2 = a_2 * a_2_1 - a_2_0  # a_4
    a_2_3 = a_2 * a_2_2 - a_2_1  # a_8

    print(f"a_2  = {coeffs[2]:.6f} (expected {a_2_1:.6f})")
    print(f"a_4  = {coeffs[4]:.6f} (expected {a_2_2:.6f})")
    print(f"a_8  = {coeffs[8]:.6f} (expected {a_2_3:.6f})")

    assert abs(coeffs[4] - a_2_2) < 1e-10, "a_4 recurrence failed"
    assert abs(coeffs[8] - a_2_3) < 1e-10, "a_8 recurrence failed"

    print("\n✓ Prime power recurrence relation verified!")


def test_performance_1M():
    """Performance test for n_max = 1,000,000 (must be < 1 second)."""
    print("\n" + "="*60)
    print("TEST 3: Performance Benchmark - N = 1,000,000")
    print("="*60)

    # Use realistic prime seeds for Maass form with r ≈ 9.53
    r = 9.533695261353557  # Example spectral parameter
    prime_seeds = get_maass_form_primes(r, num_primes=100)

    n_max = 1_000_000

    print(f"Computing coefficients up to n = {n_max:,}")
    print(f"Using {len(prime_seeds)} prime seeds")

    # First run (includes JIT compilation)
    print("\nFirst run (includes JIT compilation)...")
    start = time.time()
    coeffs = generate_coefficients(n_max, prime_seeds)
    elapsed_first = time.time() - start
    print(f"Time (with JIT compilation): {elapsed_first:.3f} seconds")

    # Second run (JIT compiled)
    print("\nSecond run (JIT already compiled)...")
    start = time.time()
    coeffs = generate_coefficients(n_max, prime_seeds)
    elapsed_second = time.time() - start
    print(f"Time (JIT compiled): {elapsed_second:.3f} seconds")

    # Check some values
    print(f"\nSample coefficients:")
    for n in [1, 2, 6, 100, 1000, 10000, 100000, 1000000]:
        print(f"  a_{n:7d} = {coeffs[n]:12.6f}")

    # Count how many coefficients are non-zero
    non_zero = np.count_nonzero(coeffs)
    print(f"\nNon-zero coefficients: {non_zero:,} out of {n_max:,} ({100*non_zero/n_max:.2f}%)")

    # Performance requirement
    if elapsed_second < 1.0:
        print(f"\n✓ PERFORMANCE TEST PASSED! ({elapsed_second:.3f}s < 1.0s)")
    else:
        print(f"\n✗ PERFORMANCE TEST FAILED! ({elapsed_second:.3f}s >= 1.0s)")

    assert elapsed_second < 1.0, f"Performance requirement not met: {elapsed_second:.3f}s >= 1.0s"

    return coeffs


def test_performance_10M():
    """Performance test for n_max = 10,000,000 (stretch goal)."""
    print("\n" + "="*60)
    print("TEST 4: Performance Benchmark - N = 10,000,000 (Stretch Goal)")
    print("="*60)

    r = 9.533695261353557
    prime_seeds = get_maass_form_primes(r, num_primes=200)

    n_max = 10_000_000

    print(f"Computing coefficients up to n = {n_max:,}")
    print(f"Using {len(prime_seeds)} prime seeds")
    print("This may take several seconds...")

    # JIT-compiled run
    start = time.time()
    coeffs = generate_coefficients(n_max, prime_seeds)
    elapsed = time.time() - start

    print(f"\nTime: {elapsed:.3f} seconds")

    # Sample output
    print(f"\nSample coefficients:")
    for n in [1, 100, 10000, 1000000, 5000000, 10000000]:
        print(f"  a_{n:8d} = {coeffs[n]:12.6f}")

    non_zero = np.count_nonzero(coeffs)
    print(f"\nNon-zero coefficients: {non_zero:,} out of {n_max:,} ({100*non_zero/n_max:.2f}%)")

    return coeffs


def run_all_tests():
    """Run all tests in sequence."""
    print("\n" + "="*70)
    print("MAASS FORM COEFFICIENT GENERATION - TEST SUITE")
    print("="*70)

    try:
        test_basic_properties()
        test_prime_power_recurrence()
        test_performance_1M()

        # Optional: run 10M test (only if running interactively)
        if sys.stdin.isatty():
            response = input("\nRun 10M test? (y/n): ").strip().lower()
            if response == 'y':
                test_performance_10M()
        else:
            print("\nSkipping 10M test (non-interactive mode)")

        print("\n" + "="*70)
        print("ALL TESTS PASSED! ✓")
        print("="*70)

    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        raise
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        raise


if __name__ == "__main__":
    run_all_tests()
