"""Offline test: reads the sample file and draws a chart from a stored result (no API call)."""
import json
import os
import tempfile

import spc

values = spc.read_values(os.path.join(os.path.dirname(__file__), "sample-data.csv"))
assert len(values) == 20 and values[0] == 10.1

with open(os.path.join(os.path.dirname(__file__), "test_result.json")) as f:
    result = json.load(f)
out = os.path.join(tempfile.mkdtemp(), "chart.png")
spc.plot(result, out, "test")
assert os.path.getsize(out) > 10000
assert "cpk" in spc.summary(result)
print("tests passed")
