"""Harmonics of a single-phase H-bridge inverter."""
import numpy as np


def quasi_square(n, vdc, alpha_deg=0.0):
    """Peak of harmonic n for a quasi-square wave with zero level of alpha at each side."""
    if n % 2 == 0:
        return 0.0
    return 4 * vdc / (n * np.pi) * abs(np.cos(n * np.radians(alpha_deg)))


def thd(vdc, alpha_deg=0.0):
    """Total harmonic distortion of the voltage, as a fraction of the fundamental."""
    if not 0 <= alpha_deg < 90:
        raise ValueError("alpha must be from 0 up to 90 degrees")
    v1 = quasi_square(1, vdc, alpha_deg) / np.sqrt(2)
    rms = vdc * np.sqrt(1 - 2 * alpha_deg / 180)
    return np.sqrt(rms**2 - v1**2) / v1


def waveform(theta, vdc, alpha_deg=0.0):
    """Quasi-square output voltage at angle theta (radians)."""
    s = np.sin(theta)
    return np.where(np.abs(s) >= np.sin(np.radians(alpha_deg)), np.sign(s) * vdc, 0.0)
