"""e and pi from cleanliness under U (§6), in exact and high-precision arithmetic."""
from decimal import Decimal, getcontext
from fractions import Fraction as Q
from math import factorial

from .exact import bernoulli


def pi_decimal(digits: int = 80) -> Decimal:
    """pi by Machin's formula, pi = 16 atan(1/5) - 4 atan(1/239)."""
    getcontext().prec = digits + 10

    def atan_inv(x: int) -> Decimal:
        x = Decimal(x)
        term = total = 1 / x
        x2 = x * x
        k = 1
        while True:
            term = -term / x2
            delta = term / (2 * k + 1)
            if abs(delta) < Decimal(10) ** -(digits + 5):
                return total
            total += delta
            k += 1
    return 16 * atan_inv(5) - 4 * atan_inv(239)


def expected_first_defect_birth(terms: int = 40) -> Q:
    """E tau = sum_{n>=0} 1/(n+1)!  (partial sum; tends to e - 1)."""
    return sum(Q(1, factorial(n + 1)) for n in range(terms))


def odd_power_sum(m: int, pi: Decimal) -> Decimal:
    """H_m = sum over odd j of j^(-2m) = (1 - 4^-m) zeta(2m), with zeta(2m) from the Bernoulli numbers."""
    b = abs(bernoulli(2 * m))
    zeta = Decimal(b.numerator) / Decimal(b.denominator) * (2 * pi) ** (2 * m) / (2 * Decimal(factorial(2 * m)))
    return (1 - Decimal(4) ** (-m)) * zeta


def persistence_reading(n: int, T) -> Decimal:
    """2 sqrt(b_n / a_n), with a_n = 1/(n+1) and b_n = n T_{n-1} / T_n."""
    return 2 * (Decimal(n * (n + 1)) * Decimal(T[n - 1]) / Decimal(T[n])).sqrt()


def persistence_reading_closed_form(n: int, pi: Decimal) -> Decimal:
    """pi sqrt(2n/(2n+1)) sqrt(H_n / H_{n+1})."""
    return pi * (Decimal(2 * n) / Decimal(2 * n + 1)).sqrt() * (odd_power_sum(n, pi) / odd_power_sum(n + 1, pi)).sqrt()


def clean_share(n: int, T) -> Q:
    """p_n = T_n / (n! (n+1)!), the chance that a uniform word with n births is clean."""
    return Q(T[n], factorial(n) * factorial(n + 1))


def clean_ratio_closed_form(n: int, pi: Decimal) -> Decimal:
    """p_{n+1}/p_n = (2n+4)(2n+3) H_{n+2} / (pi^2 (n+1)(n+2) H_{n+1})."""
    return (Decimal((2 * n + 4) * (2 * n + 3)) * odd_power_sum(n + 2, pi)
            / (pi ** 2 * Decimal((n + 1) * (n + 2)) * odd_power_sum(n + 1, pi)))
