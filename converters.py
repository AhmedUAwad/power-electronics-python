"""Steady-state design of ideal DC-DC converters in continuous conduction mode (CCM).

SI units everywhere: volts, amps, ohms, hertz, henries, farads.
"""
from dataclasses import dataclass

KINDS = ("buck", "boost", "buck-boost")


@dataclass(frozen=True)
class Design:
    kind: str
    vin: float
    vout: float      # magnitude; a buck-boost output is inverted
    duty: float
    i_out: float
    i_l: float       # average inductor current
    di_l: float      # peak-to-peak inductor ripple
    dv_out: float    # peak-to-peak output ripple
    L: float
    C: float
    L_crit: float    # below this the converter leaves CCM
    fs: float
    R: float


def duty_cycle(kind, vin, vout):
    """Duty cycle from volt-second balance on the inductor."""
    if vin <= 0 or vout <= 0:
        raise ValueError("vin and vout must be positive")
    if kind == "buck":
        if vout >= vin:
            raise ValueError("a buck converter needs vout < vin")
        return vout / vin
    if kind == "boost":
        if vout <= vin:
            raise ValueError("a boost converter needs vout > vin")
        return 1 - vin / vout
    if kind == "buck-boost":
        return vout / (vin + vout)
    raise ValueError(f"unknown converter {kind!r}, choose from {KINDS}")


def design(kind, vin, vout, p_out, fs, ripple_i=0.3, ripple_v=0.01):
    """Pick L and C for the wanted ripple.

    ripple_i: inductor ripple as a fraction of its average current
    ripple_v: output ripple as a fraction of vout
    """
    if min(p_out, fs, ripple_i, ripple_v) <= 0:
        raise ValueError("power, frequency and ripple must be positive")
    D = duty_cycle(kind, vin, vout)
    i_out = p_out / vout
    R = vout / i_out
    # The switch puts vin across L while it is on, minus vout for a buck.
    v_on = vin - vout if kind == "buck" else vin
    i_l = i_out if kind == "buck" else i_out / (1 - D)
    di = ripple_i * i_l
    dv = ripple_v * vout
    L = v_on * D / (fs * di)
    if kind == "buck":
        C = di / (8 * fs * dv)           # the capacitor absorbs only the ripple current
    else:
        C = i_out * D / (fs * dv)        # the capacitor feeds the load alone while the switch is on
    L_crit = v_on * D / (fs * 2 * i_l)   # ripple reaches zero current at its valley
    return Design(kind, vin, vout, D, i_out, i_l, di, dv, L, C, L_crit, fs, R)
