"""
High-Performance Maass Form Verification Project

A Numba-accelerated implementation for computing Maass form coefficients
using Hecke relations.
"""

from .maass_coefficients import generate_coefficients, get_maass_form_primes

__version__ = "1.0.0"
__all__ = ["generate_coefficients", "get_maass_form_primes"]
