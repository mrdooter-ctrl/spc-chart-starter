# SPC Chart Starter

One command turns a CSV of measurements into a capability readout (Cp, Cpk, Pp, Ppk, PPM, normality) and a control chart PNG with spec limits and Nelson-rule signals.

```bash
pip install -r requirements.txt
export APIFY_TOKEN=your_apify_api_token
python spc.py sample-data.csv --lsl 9.4 --usl 10.6
```

Output:
```
                 n: 20
              mean: 10.015
               cpk: 0.9719
               ppk: 1.2735
           verdict: Marginal (1.00 to 1.33). Reduce variation or re-center.
Chart saved: spc-chart.png
```

The math runs on the [SPC & Process Capability Calculator](https://apify.com/ethical_catbird/spc-capability-calculator) Actor on Apify (pay per analysis, about a cent). This script only reads your file, calls it and draws the chart, so it is easy to read and change.

## Options
| Flag | Meaning |
|---|---|
| `--column NAME` | CSV column to use (default: first column) |
| `--lsl`, `--usl` | Spec limits. Give one or both. Leave both out for a chart only. |
| `--target` | Target value, adds Cpm |
| `--subgroup N` | Subgroup size. 1 = I-MR chart, 2 to 10 = Xbar-R, 11 to 25 = Xbar-S |
| `--out FILE` | PNG path (default `spc-chart.png`) |
| `--json` | Print the full JSON result too |

## Use the result elsewhere
Every number is in the JSON (`--json`). Pipe it into a report, a dashboard or a quality database.

## Test
```bash
python test_spc.py
```

MIT licensed. Results are decision support, not a substitute for engineering judgment.
