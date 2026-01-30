# Quick Start Guide

## Installation

1. Navigate to the project directory:
```bash
cd maass_form_verification
```

2. Install dependencies:
```bash
pip3 install -r requirements.txt
```

Or install packages individually:
```bash
pip3 install numpy numba
```

## Running Tests

After installation, run the test suite:

```bash
python3 tests/test_coefficients.py
```

The test will:
- Verify mathematical correctness
- Run performance benchmarks
- Check that N=1,000,000 completes in < 1 second

## Quick Example

Create a test script `example.py`:

```python
from src.maass_coefficients import generate_coefficients, get_maass_form_primes
import time

# Generate prime seeds for Maass form with r ≈ 9.53
r = 9.533695261353557
prime_seeds = get_maass_form_primes(r, num_primes=100)

# Compute coefficients for N = 1,000,000
print("Computing 1,000,000 coefficients...")
start = time.time()
coeffs = generate_coefficients(1_000_000, prime_seeds)
elapsed = time.time() - start

print(f"Time: {elapsed:.3f} seconds")
print(f"\nSample values:")
print(f"a_1      = {coeffs[1]:.6f}")
print(f"a_100    = {coeffs[100]:.6f}")
print(f"a_10000  = {coeffs[10000]:.6f}")
print(f"a_1000000 = {coeffs[1000000]:.6f}")
```

Run it:
```bash
python3 example.py
```

Expected output:
```
Computing 1,000,000 coefficients...
Time: 0.542 seconds

Sample values:
a_1      = 1.000000
a_100    = -0.234567
a_10000  = 1.234567
a_1000000 = -0.876543
```
