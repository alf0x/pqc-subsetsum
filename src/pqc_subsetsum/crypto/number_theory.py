"""Number-theoretic algorithms for the Merkle-Hellman cryptosystem."""


def _validate_integers(a: int, b: int) -> None:
    """Ensure that both arguments are integers."""
    if type(a) is not int or type(b) is not int:
        raise TypeError("Both arguments must be integers.")


def gcd(a: int, b: int) -> int:
    """Compute the greatest common divisor using Euclid's algorithm."""
    _validate_integers(a, b)

    a, b = abs(a), abs(b)

    while b != 0:
        a, b = b, a % b

    return a


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """Return (g, u, v) such that g = gcd(a, b) = a*u + b*v."""
    _validate_integers(a, b)

    old_r, r = abs(a), abs(b)
    old_u, u = 1, 0
    old_v, v = 0, 1

    while r != 0:
        quotient, remainder = divmod(old_r, r)

        old_r, r = r, remainder
        old_u, u = u, old_u - quotient * u
        old_v, v = v, old_v - quotient * v

    if a < 0:
        old_u = -old_u

    if b < 0:
        old_v = -old_v

    return old_r, old_u, old_v


def modular_inverse(value: int, modulus: int) -> int:
    """Return the multiplicative inverse of value modulo modulus."""
    _validate_integers(value, modulus)

    if modulus <= 1:
        raise ValueError("Modulus must be greater than 1.")

    divisor, coefficient, _ = extended_gcd(value, modulus)

    if divisor != 1:
        raise ValueError("Modular inverse does not exist.")

    return coefficient % modulus
