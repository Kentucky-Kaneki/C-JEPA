"""Build an offline, dependency-free lab from the recorded development runs."""
from pathlib import Path
import json

base = Path(__file__).resolve().parent
read = lambda name: (base/name).read_text(encoding="utf-8")
recording = json.loads(read("recording.json"))
for run, dwell, clears in zip(recording["runs"], [123, 167], [1, 0]):
    fs = run["frames"]
    assert len(fs)==29 and sum(len(f["after"]) for f in fs)==dwell
    assert sum(len(f["clears"]) for f in fs)==clears
    assert sum(len(f["requests"]) for f in fs)==3
    assert sorted(fs[4]["requests"])==sorted(fs[8]["executions"])
    for f in fs:
        assert set(f["hosts"])==set(recording["ids"])
        for h in f["hosts"].values():
            assert len(h["z"])==4 and all(len(v)==64 for v in h["z"]+[h["target"]])
html=read("lab.html").replace("/*STYLE*/",read("lab.css")+"\n"+read("circuit.css")).replace("/*APP*/","\n".join(read(x) for x in ["art.js","lab.js","lessons.js","challenge.js","circuit.js"])).replace("/*DATA*/",read("recording.json"))
(base.parents[1]/"Cyber-JEPA.html").write_text(html,encoding="utf-8")
