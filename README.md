# Power electronics in Python

Design buck, boost and buck-boost converters from the textbook formulas, then check every formula against a switch-by-switch simulation. Includes the harmonics of an H-bridge inverter.

[![tests](https://github.com/AhmedUAwad/power-electronics-python/actions/workflows/tests.yml/badge.svg)](https://github.com/AhmedUAwad/power-electronics-python/actions/workflows/tests.yml)

<img src="docs/buck.png" alt="Simulated inductor current and output voltage of a 24 V to 12 V buck converter" width="100%">

## Try it

```console
$ pip install -r requirements.txt
$ python examples.py
Buck converter, 24 V to 12 V, 60 W, 100 kHz
  duty 0.50   L 40.0 uH   C 15.6 uF
                    formula  simulation
  output voltage      12.00       12.00 V
  inductor ripple      1.50        1.51 A
  output ripple      120.00      120.43 mV
```

Or design your own:

```python
from converters import design

d = design("boost", vin=12, vout=24, p_out=48, fs=100e3)
print(d.duty, d.L, d.C)
```

## Formulas

For ideal converters in continuous conduction mode:

| Converter | Duty cycle | Inductor ripple | Output ripple |
| --- | --- | --- | --- |
| Buck | $D = V_o / V_{in}$ | $\dfrac{(V_{in}-V_o)D}{f_s L}$ | $\dfrac{\Delta i_L}{8 f_s C}$ |
| Boost | $D = 1 - V_{in}/V_o$ | $\dfrac{V_{in}D}{f_s L}$ | $\dfrac{I_o D}{f_s C}$ |
| Buck-boost | $D = \dfrac{V_o}{V_{in}+V_o}$ | $\dfrac{V_{in}D}{f_s L}$ | $\dfrac{I_o D}{f_s C}$ |

`L_crit` in the result is the smallest inductor that keeps the converter in continuous conduction.

## Inverter harmonics

Holding the output at zero for 30° on each side of the half cycle removes the third harmonic, and total harmonic distortion falls from 48.3% to 31.1%.

<img src="docs/inverter.png" alt="Square and quasi-square inverter voltages with their harmonics" width="100%">

## Files

| File | What it holds |
| --- | --- |
| [`converters.py`](converters.py) | Design formulas |
| [`simulate.py`](simulate.py) | Time-domain simulation |
| [`inverter.py`](inverter.py) | Harmonics and THD |
| [`examples.py`](examples.py) | The numbers and figures on this page |
| [`test_converters.py`](test_converters.py) | Formula against simulation, plus one example solved by hand |

## Limits

Switches, diodes, inductors and capacitors are ideal: no losses, no ESR, no control loop. Use it for learning and first estimates, not for a final design.

## License

[MIT](LICENSE)
