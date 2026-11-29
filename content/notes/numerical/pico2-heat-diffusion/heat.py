"""C4: explicit finite differences (FTCS) for heat diffusion in a silicon slab.

Runs unchanged on a Pico 2 (MicroPython, single precision) and on a PC.
Slab of length L, both faces held at 0. r = D*dt/dx**2.
"""
import math
import time
from array import array

try:
    import micropython
except ImportError:  # on a PC the decorator does nothing
    class micropython:
        @staticmethod
        def native(f):
            return f

D = 9.07e-5  # thermal diffusivity of silicon [m^2/s]
L = 1.0e-3  # slab thickness [m]
N = 20  # number of intervals, dx = 50 um


def step_plain(u, v, r):
    for j in range(1, len(u) - 1):
        v[j] = u[j] + r * (u[j - 1] - 2.0 * u[j] + u[j + 1])


@micropython.native
def step_native(u, v, r):
    for j in range(1, len(u) - 1):
        v[j] = u[j] + r * (u[j - 1] - 2.0 * u[j] + u[j + 1])


def run(u0, r, steps, step=step_plain):
    u = array("f", u0)
    v = array("f", u0)
    for _ in range(steps):
        step(u, v, r)
        u, v = v, u
    return u


def critical_r(n):
    """Largest stable r on a grid of n intervals with both ends fixed."""
    return 1.0 / (2.0 * math.cos(math.pi / (2 * n)) ** 2)


def spike(n):
    u = [0.0] * (n + 1)
    u[n // 2] = 1.0
    return u


def sine(n, mode=1):
    u = [math.sin(mode * math.pi * j / n) for j in range(n + 1)]
    u[0] = u[n] = 0.0
    return u


def accuracy(r, n=N, fourier_time=0.1):
    """Error at the centre for the slowest mode, at time t = fourier_time * L**2 / D."""
    steps = round(fourier_time * n * n / r)
    u = run(sine(n), r, steps)
    t_over = steps * r / (n * n)
    exact = math.exp(-math.pi ** 2 * t_over)
    return steps, u[n // 2] - exact


def ticks():
    if hasattr(time, "ticks_us"):
        return time.ticks_us()
    return time.perf_counter_ns() // 1000


def elapsed(start):
    if hasattr(time, "ticks_us"):
        return time.ticks_diff(ticks(), start)
    return ticks() - start


def main(steps=2000):
    dx = L / N
    print("dx = %.1f um, textbook limit dt = %.2f us" % (dx * 1e6, 0.5 * dx * dx / D * 1e6))
    print("slowest time constant L^2/(pi^2 D) = %.3f ms" % (L * L / (math.pi ** 2 * D) * 1e3))
    print("critical r on this grid = %.6f" % critical_r(N))

    print("\nstability: one hot point, %d steps" % steps)
    for r in (0.25, 0.5, 0.501, 0.51, 0.6):
        count = steps if r < 0.55 else 200  # r = 0.6 overflows single precision near step 270
        peak = max(abs(x) for x in run(spike(N), r, count))
        print("  r=%.3f steps=%4d max|u|=%.3e" % (r, count, peak))

    print("\naccuracy: sine mode at t = 0.1 L^2/D")
    for r in (0.5, 0.25, 1 / 6, 0.1):
        count, error = accuracy(r)
        print("  r=%.4f steps=%4d error=%+.2e" % (r, count, error))

    for name, step in (("plain", step_plain), ("native", step_native)):
        start = ticks()
        run(spike(N), 0.4, steps, step)
        print("\n%s: %.2f us per time step" % (name, elapsed(start) / steps), end="")
    print()


if __name__ == "__main__":
    main()
