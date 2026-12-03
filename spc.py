#!/usr/bin/env python3
"""1-command SPC chart: measurements in, Cpk + control chart PNG out.

Uses the Tallyhaus "SPC & Process Capability Calculator" Actor on Apify for the math
(Cp, Cpk, Pp, Ppk, PPM, normality, control limits, Nelson rules) and matplotlib for the chart.

    python spc.py sample-data.csv --lsl 9.4 --usl 10.6
"""
import argparse
import csv
import json
import os
import sys

ACTOR_ID = "JUmIc6kKQsbuVrbf1"
API = f"https://api.apify.com/v2/acts/{ACTOR_ID}/run-sync-get-dataset-items"


def read_values(path, column=None):
    """Read numbers from a CSV (first numeric column, or the named one) or a plain text file."""
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        raise SystemExit("The file is empty.")
    col = 0
    start = 0
    header = rows[0]
    if column is not None:
        if column not in header:
            raise SystemExit(f'Column "{column}" not found. Columns: {", ".join(header)}')
        col, start = header.index(column), 1
    else:
        try:
            float(header[0])
        except ValueError:
            start = 1
    values = []
    for r in rows[start:]:
        if len(r) > col and r[col].strip():
            values.append(float(r[col]))
    if len(rows) == 1 and len(header) > 1 and column is None:  # one line of comma-separated values
        values = [float(x) for x in header if x.strip()]
    return values


def analyze(values, lsl=None, usl=None, target=None, subgroup=1, token=None):
    import requests

    body = {"data": values, "subgroupSize": subgroup, "includePoints": True}
    for k, v in (("lsl", lsl), ("usl", usl), ("target", target)):
        if v is not None:
            body[k] = v
    res = requests.post(API, json=body, headers={"Authorization": f"Bearer {token}"}, timeout=300)
    res.raise_for_status()
    items = res.json()
    if not items:
        raise SystemExit("No result returned.")
    result = items[0]
    if result.get("status") != "ok":
        raise SystemExit(f"Analysis failed: {result.get('error')}")
    return result


def plot(result, out_png, title="Control chart"):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    charts = result.get("charts", [])
    fig, axes = plt.subplots(len(charts), 1, figsize=(10, 3.2 * len(charts)), squeeze=False)
    for ax, ch in zip(axes[:, 0], charts):
        pts = ch.get("points", [])
        lims = ch.get("limits", [])
        xs = list(range(1, len(pts) + 1))
        ax.plot(xs, pts, marker="o", lw=1, color="#1f4e79", label=ch["name"])
        if lims:
            ax.plot(xs, [l["ucl"] for l in lims], ls="--", color="#c0392b", label="UCL / LCL")
            ax.plot(xs, [l["lcl"] for l in lims], ls="--", color="#c0392b")
            ax.plot(xs, [l["cl"] for l in lims], color="#555555", label="Center")
        bad = sorted({v["index"] for v in ch.get("violations", []) if "index" in v})
        if bad:
            ax.scatter([i + 1 for i in bad], [pts[i] for i in bad], color="#c0392b", zorder=3, s=60, label="Signal")
        if ch["name"] == "Individuals" or ch["name"].startswith("Xbar"):
            for spec, name in ((result.get("lsl"), "LSL"), (result.get("usl"), "USL")):
                if spec is not None:
                    ax.axhline(spec, color="#e67e22", lw=1, ls=":", label=name)
        ax.set_title(ch["name"])
        ax.legend(loc="upper right", fontsize=8)
        ax.grid(alpha=0.3)
    cpk = result.get("cpk")
    fig.suptitle(f"{title}   Cpk={cpk}   Ppk={result.get('ppk')}" if cpk is not None else title)
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    return out_png


def summary(r):
    keys = ["n", "mean", "stdevOverall", "stdevWithin", "cp", "cpk", "pp", "ppk", "ppmExpectedTotal", "normalityPValue", "chartType", "outOfControl", "violationCount"]
    lines = [f"{k:>18}: {r.get(k)}" for k in keys if k in r]
    lines.append(f"{'verdict':>18}: {r.get('verdict')}")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description="Capability and control chart from a CSV, in one command.")
    p.add_argument("file", help="CSV or text file with measurements in time order")
    p.add_argument("--column", help="CSV column name (default: first column)")
    p.add_argument("--lsl", type=float)
    p.add_argument("--usl", type=float)
    p.add_argument("--target", type=float)
    p.add_argument("--subgroup", type=int, default=1, help="Subgroup size (1 = individuals)")
    p.add_argument("--out", default="spc-chart.png")
    p.add_argument("--json", action="store_true", help="Also print the full JSON result")
    a = p.parse_args(argv)
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN (Apify Console > Settings > API & Integrations).")
    values = read_values(a.file, a.column)
    result = analyze(values, a.lsl, a.usl, a.target, a.subgroup, token)
    print(summary(result))
    if a.json:
        print(json.dumps(result, indent=2))
    print(f"Chart saved: {plot(result, a.out, title=os.path.basename(a.file))}")


if __name__ == "__main__":
    main()
