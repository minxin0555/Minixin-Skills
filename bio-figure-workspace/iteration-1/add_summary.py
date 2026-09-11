"""Compute and inject summary={pass_rate,passed,failed,total} into each grading.json."""
import json
from pathlib import Path

ROOT = Path(__file__).parent

for gp in sorted(ROOT.glob("eval-*/*/run-*/grading.json")):
    obj = json.loads(gp.read_text())
    exps = obj.get("expectations", [])
    total = len(exps)
    passed = sum(1 for e in exps if e.get("passed"))
    failed = total - passed
    obj["summary"] = {
        "pass_rate": passed / total if total else 0.0,
        "passed": passed,
        "failed": failed,
        "total": total,
    }
    gp.write_text(json.dumps(obj, indent=2))
    print(f"{gp.relative_to(ROOT)}: {passed}/{total} = {passed/total:.0%}")
