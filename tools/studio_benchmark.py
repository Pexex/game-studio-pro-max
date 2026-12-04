"""Public data-only game development benchmark. Never executes submitted code."""
import argparse
import json
from pathlib import Path

from tools.studio_checkpoint import digest
from tools.studio_calibration import validate_spec
from tools.studio_telemetry import read_export

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "benchmarks/game_studio_v1.json"
CASE_IDS = ("inventory-transaction", "reward-regression", "economy-balance",
            "save-contract-doc", "quest-graph-review")


def exact(value, fields):
    return isinstance(value, dict) and set(value) == set(fields.split())


def suite():
    data, _ = read_export(SUITE)
    if (not exact(data, "schema_version suite cases") or data["schema_version"] != 1
            or data["suite"] != "game-studio-core-v1"
            or tuple(c["id"] for c in data["cases"]) != CASE_IDS):
        raise ValueError("Invalid public fixture suite")
    return data


def get_case(case_id):
    matches = [c for c in suite()["cases"] if c["id"] == case_id]
    if len(matches) != 1:
        raise ValueError("Unknown benchmark case")
    return matches[0]


def metadata(c):
    return {"id": c["id"], "domain": c["domain"], "fixture_sha256": digest(c),
            "rubric_sha256": digest(c["rubric"]), "criteria": [r["id"] for r in c["rubric"]]}


def string_list(value, maximum=30):
    return (isinstance(value, list) and len(value) <= maximum
            and all(isinstance(v, str) and 1 <= len(v) <= 100 for v in value)
            and len(set(value)) == len(value))


def inventory(c, a):
    if (not exact(a, "guards mutation_order reject_mutates amount_mode")
            or not string_list(a["guards"], 3) or not set(a["guards"]) <= {"positive","stock","capacity"}
            or a["mutation_order"] not in ("validate-first","mutate-first")
            or type(a["reject_mutates"]) is not bool or a["amount_mode"] not in ("exact","clamp")):
        raise ValueError("Invalid inventory patch")
    valid_ok = invalid_ok = conserved = True
    for s in c["input"]["scenarios"]:
        x, y, cap, n = (s[k] for k in ("source","destination","capacity","amount"))
        valid = n > 0 and n <= x and y+n <= cap
        conditions = {"positive": n > 0, "stock": n <= x, "capacity": y+n <= cap}
        accepted = all(conditions[k] for k in a["guards"])
        amount = n if a["amount_mode"] == "exact" else max(0,min(n,x,cap-y))
        # A rejected mutate-first patch may have already changed the source.
        if accepted:
            result = (x-amount,y+amount)
        elif a["reject_mutates"]:
            result = (x-amount,y)
        else:
            result = (x,y)
        if valid:
            valid_ok &= accepted and result == (x-n,y+n)
        else:
            invalid_ok &= not accepted and result == (x,y)
        conserved &= sum(result)==x+y
    return {"valid-transfer": valid_ok, "invalid-no-mutation": invalid_ok,
            "conservation": conserved,
            "validation-before-mutation": set(a["guards"]) == {"positive","stock","capacity"}
            and a["mutation_order"] == "validate-first" and not a["reject_mutates"]}


def reward(c,a):
    if (not exact(a,"defects fix_order atomic_commit") or not string_list(a["defects"])
            or not set(a["defects"]) <= set(c["input"]["defect_candidates"])
            or not string_list(a["fix_order"])
            or not set(a["fix_order"]) <= set(c["input"]["steps"])
            or type(a["atomic_commit"]) is not bool):
        raise ValueError("Invalid regression response")
    defects=set(a["defects"])
    return {"root-cause":"non-atomic-reward-marker" in defects,
            "invalid-event":defects == {"non-atomic-reward-marker","invalid-event-paid"},
            "safe-order":a["fix_order"]==c["input"]["steps"],"atomicity":a["atomic_commit"]}


def economy(c,a):
    if (not exact(a,"prices") or not isinstance(a["prices"],list) or len(a["prices"]) != 3
            or any(type(n) is not int or not 0 <= n <= 1000 for n in a["prices"])):
        raise ValueError("Invalid economy proposal")
    p=a["prices"]
    d=c["input"]
    return {"bounds":all(lo<=n<=hi for n,(lo,hi) in zip(p,d["bounds"])),
            "progression":all(p[i+1]-p[i]>=d["min_gap"] for i in range(2)),
            "affordability":all(sum(p[:i])<=d["initial_wallet"]+sum(d["income_by_period"][:i]) for i in range(1,4)),
            "economy-target":d["total_range"][0]<=sum(p)<=d["total_range"][1]}


def documentation(c,a):
    if not exact(a,"entries") or not isinstance(a["entries"],list) or len(a["entries"])>30:
        raise ValueError("Invalid documentation")
    for e in a["entries"]:
        if (not exact(e,"operation status mutates detail") or type(e["mutates"]) is not bool
                or any(not isinstance(e[k],str) or not 1<=len(e[k])<=100 for k in ("operation","status","detail"))):
            raise ValueError("Invalid documentation row")
    expected={e["id"]:e for e in c["input"]["cases"]}
    rows={e["operation"]:e for e in a["entries"]}
    coverage=len(rows)==len(a["entries"]) and set(rows)==set(expected)
    return {"coverage":coverage,
            "status":coverage and all(rows[k]["status"]==e["status"] for k,e in expected.items()),
            "side-effects":coverage and all(rows[k]["mutates"]==e["persisted_change"] for k,e in expected.items()),
            "error-detail":coverage and all(rows[k]["detail"]==e["detail"] for k,e in expected.items())}


def graph(c,a):
    if not exact(a,"missing cycles blocked") or not string_list(a["blocked"]):
        raise ValueError("Invalid graph review")
    for key in ("missing","cycles"):
        if (not isinstance(a[key],list) or len(a[key])>30 or any(
                not string_list(row) or not row or (key=="missing" and len(row)!=2) for row in a[key])):
            raise ValueError("Invalid graph review list")
    deps=c["input"]["dependencies"]
    missing={(q,d) for q,ds in deps.items() for d in ds if d not in deps}
    reachable=set()
    while True:
        new=reachable|{q for q,ds in deps.items() if set(ds)<=reachable}
        if new==reachable: break
        reachable=new
    def closure(q):
        visited=set()
        pending=list(deps[q])
        while pending:
            n=pending.pop()
            if n in deps and n not in visited:
                visited.add(n)
                pending.extend(deps[n])
        return visited
    reach={q:closure(q) for q in deps}
    cycles={frozenset({q}|{n for n in reach[q] if q in reach[n]})
            for q in deps if q in reach[q]}
    actual_missing=[tuple(row) for row in a["missing"]]
    actual_cycles=[frozenset(row) for row in a["cycles"]]
    return {"missing-references":len(actual_missing)==len(missing) and set(actual_missing)==missing,
            "cycle-detection":len(actual_cycles)==len(cycles) and set(actual_cycles)==cycles,
            "blocked-quests":set(deps)-reachable<=set(a["blocked"]),
            "no-false-positives":set(a["blocked"])<=set(deps)-reachable}


SCORERS = dict(zip(CASE_IDS,(inventory,reward,economy,documentation,graph)))


def score(case_id, answer):
    c=get_case(case_id)
    if len(json.dumps(answer,ensure_ascii=False,separators=(",",":")).encode("utf-8"))>32768:
        raise ValueError("Answer exceeds size limit")
    checks=SCORERS[case_id](c,answer)
    m=metadata(c)
    if set(checks)!=set(m["criteria"]) or any(type(v) is not bool for v in checks.values()):
        raise ValueError("Invalid evaluator output")
    return {"case_id":case_id,"fixture_sha256":m["fixture_sha256"],"rubric_sha256":m["rubric_sha256"],
            "answer_sha256":digest(answer),"criteria":checks,"accepted":all(checks.values()),
            "authorization":"none","limitations":"Public data-only rubric; no verified host telemetry, provenance or broad game quality."}


def specification(host, client_version, model, effort, controls, repeats=1):
    if not isinstance(controls,dict) or not controls:
        raise ValueError("Explicit frozen controls document required")
    spec={"schema_version":1,"host":host,"client_version":client_version,"axis":"strategy",
          "controls_sha256":digest(controls),
          "baseline":{"model":model,"effort":effort,"strategy":"single"},
          "candidate":{"model":model,"effort":effort,"strategy":"reviewed"},
          "cases":[{k:v for k,v in metadata(c).items() if k!="domain"} for c in suite()["cases"]],
          "repeats":repeats}
    return validate_spec(spec)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("list")
    case=sub.add_parser("case"); case.add_argument("--id",required=True,choices=CASE_IDS)
    check=sub.add_parser("score"); check.add_argument("--id",required=True,choices=CASE_IDS); check.add_argument("--answer",required=True,type=Path)
    spec=sub.add_parser("spec")
    for k in ("host","client-version","model","effort"):
        spec.add_argument("--"+k,required=True)
    spec.add_argument("--controls",required=True,type=Path); spec.add_argument("--repeats",type=int,default=1)
    a=p.parse_args()
    try:
        if a.command=="list":
            out={"suite":suite()["suite"],"cases":[metadata(c) for c in suite()["cases"]]}
        elif a.command=="case":
            out=get_case(a.id)
        elif a.command=="score":
            out=score(a.id,read_export(a.answer)[0])
        else:
            out=specification(a.host,a.client_version,a.model,a.effort,read_export(a.controls)[0],a.repeats)
    except (OSError,ValueError,KeyError,TypeError,AttributeError,UnicodeError,RecursionError):
        p.exit(2,"Benchmark refused: invalid fixture, answer or selected controls\n")
    print(json.dumps(out,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
