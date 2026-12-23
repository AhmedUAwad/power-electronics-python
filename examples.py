"""Print one design and draw the figures used in the README."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from converters import design
from inverter import quasi_square, thd, waveform
from simulate import measure, simulate

NIGHT, TEAL, PINK, LAV = "#0a0830", "#62d3e4", "#ff8fb3", "#d6d3ff"
plt.rcParams.update({
    "figure.facecolor": NIGHT, "axes.facecolor": NIGHT, "savefig.facecolor": NIGHT, "font.size": 12,
    "text.color": "white", "axes.labelcolor": LAV, "xtick.color": LAV, "ytick.color": LAV,
    "axes.edgecolor": "#3b3780", "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlelocation": "left", "axes.titlesize": 14, "axes.titlepad": 12})


def buck():
    d = design("buck", vin=24, vout=12, p_out=60, fs=100e3)
    t, i_l, v = simulate(d)
    m = measure(d, i_l, v)
    print("Buck converter, 24 V to 12 V, 60 W, 100 kHz")
    print(f"  duty {d.duty:.2f}   L {d.L * 1e6:.1f} uH   C {d.C * 1e6:.1f} uF")
    print(f"  {'':16}{'formula':>9}{'simulation':>12}")
    for name, a, b, unit in [("output voltage", d.vout, m["v_out"], "V"), ("inductor ripple", d.di_l, m["di_l"], "A"),
                             ("output ripple", d.dv_out * 1e3, m["dv_out"] * 1e3, "mV")]:
        print(f"  {name:<16}{a:>9.2f}{b:>12.2f} {unit}")
    w = slice(-4000, None)
    us = (t[w] - t[w][0]) * 1e6
    fig, (a, b) = plt.subplots(2, 1, figsize=(9, 4.8), sharex=True, layout="constrained")
    a.plot(us, i_l[w], color=TEAL, lw=2.4)
    a.set(title="Inductor current", ylabel="A")
    b.plot(us, v[w], color=PINK, lw=2.4)
    b.set(title="Output voltage", ylabel="V", xlabel="time (µs)", xlim=(0, 40))
    b.ticklabel_format(useOffset=False)
    fig.savefig("docs/buck.png", dpi=150)


def inverter():
    th = np.linspace(0, 2 * np.pi, 4000)
    n = np.arange(1, 16, 2)
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    for alpha, c, off in [(0, PINK, -.35), (30, TEAL, .35)]:
        a.plot(np.degrees(th), waveform(th, 100, alpha), color=c, lw=2.4)
        b.bar(n + off, [quasi_square(k, 100, alpha) for k in n], .65, color=c,
              label=f"α = {alpha}°, THD {thd(100, alpha):.1%}")
    a.set(title="Output voltage", xlabel="angle (degrees)", ylabel="V", xticks=[0, 90, 180, 270, 360])
    b.set(title="Harmonics", xlabel="order", ylabel="peak (V)", xticks=n)
    b.legend(frameon=False)
    fig.savefig("docs/inverter.png", dpi=150)
    print(f"\nInverter THD: square wave {thd(100):.1%}, with alpha = 30 degrees {thd(100, 30):.1%}")


if __name__ == "__main__":
    buck()
    inverter()
