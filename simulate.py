"""Switch-by-switch simulation of the same converters, used to check the formulas."""
import numpy as np


def simulate(d, periods=1500, steps=1000):
    """Simulate `periods` switching cycles from rest. Returns t, i_l and v_out arrays."""
    dt = 1 / (d.fs * steps)
    on = round(d.duty * steps)
    n = periods * steps
    i_l, v = np.empty(n + 1), np.empty(n + 1)
    i = u = 0.0
    i_l[0] = v[0] = 0.0
    for k in range(n):
        closed = k % steps < on
        if d.kind == "buck":
            v_l, i_c = (d.vin if closed else 0.0) - u, i
        elif closed:
            v_l, i_c = d.vin, 0.0
        else:
            v_l, i_c = (d.vin if d.kind == "boost" else 0.0) - u, i
        i = max(i + v_l / d.L * dt, 0.0)      # the diode blocks negative current
        u += (i_c - u / d.R) / d.C * dt
        i_l[k + 1], v[k + 1] = i, u
    return np.arange(n + 1) * dt, i_l, v


def measure(d, i_l, v, steps=1000, last=20):
    """Average and ripple over the last few periods."""
    w = slice(-last * steps, None)
    one = slice(-steps - 1, None)
    return {"v_out": v[w].mean(), "i_l": i_l[w].mean(),
            "di_l": np.ptp(i_l[one]), "dv_out": np.ptp(v[one])}
