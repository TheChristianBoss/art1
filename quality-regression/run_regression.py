#!/usr/bin/env python3
"""Validate fixtures or run them against an explicit engine adapter (Python 3.9+)."""
import argparse
import collections
import importlib.util
import json
import math
import pathlib
import sys
import time
import unittest

def compare(expected, actual, tol, path="$"):
    if isinstance(expected, bool) or expected is None or isinstance(expected, str):
        return None if type(expected) is type(actual) and expected == actual else path + ": value/type mismatch"
    if isinstance(expected, (int, float)):
        if type(actual) not in (int, float):
            return path + ": expected number"
        if not math.isfinite(actual) or abs(expected - actual) > tol:
            return path + ": numeric mismatch"
        return None
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(expected) != len(actual):
            return path + ": array length/type mismatch"
        for i, (a,b) in enumerate(zip(expected,actual)):
            err=compare(a,b,tol,f"{path}[{i}]")
            if err: return err
        return None
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or expected.keys() != actual.keys():
            return path + ": object keys/type mismatch"
        for k in expected:
            err=compare(expected[k],actual[k],tol,f"{path}.{k}")
            if err: return err
        return None
    return path + ": unsupported expected type"

def reject_constant(value):
    raise ValueError("nonfinite JSON constant: " + value)

def unique_object(pairs):
    obj={}
    for k,v in pairs:
        if k in obj: raise ValueError("duplicate JSON key: "+k)
        obj[k]=v
    return obj

def finite_tree(value):
    if isinstance(value,float) and not math.isfinite(value): raise ValueError("nonfinite number")
    if isinstance(value,list):
        for v in value: finite_tree(v)
    if isinstance(value,dict):
        for v in value.values(): finite_tree(v)

def load_fixture(path):
    data=json.loads(path.read_text(encoding="utf-8"),parse_constant=reject_constant,object_pairs_hook=unique_object)
    finite_tree(data)
    if type(data.get("schemaVersion")) is not int or data["schemaVersion"] != 1: raise ValueError("unsupported schema")
    tol=data.get("tolerance",1e-9)
    if type(tol) not in (int,float) or tol < 0: raise ValueError("invalid tolerance")
    cases=data["cases"]
    if not isinstance(cases,list) or not cases: raise ValueError("empty or invalid cases")
    ids=set()
    counts=collections.Counter()
    for c in cases:
        for key in ("id","category"):
            if not isinstance(c.get(key),str) or not c[key]: raise ValueError("invalid "+key)
        if c["id"] in ids: raise ValueError("duplicate case ID: "+c["id"])
        ids.add(c["id"])
        counts[c["category"]]+=1
        if "input" not in c or "expected" not in c: raise ValueError("missing input or expected")
    if dict(counts)!=data["counts"]: raise ValueError("category counts mismatch")
    return cases,tol

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=pathlib.Path,default=pathlib.Path(__file__).resolve().parent)
    parser.add_argument("--adapter",type=pathlib.Path,help="Trusted Python file exposing evaluate(category, input, fixture_name); raise NotImplementedError for unsupported cases.")
    parser.add_argument("--pattern",default="batch-*.json")
    parser.add_argument("--report",type=pathlib.Path)
    args=parser.parse_args()
    paths=sorted(args.root.glob(args.pattern))
    if not paths: parser.error("no fixtures matched")
    evaluate=None
    if args.adapter:
        spec=importlib.util.spec_from_file_location("cg_adapter",args.adapter)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        evaluate=module.evaluate
        if not callable(evaluate): parser.error("adapter evaluate is not callable")
    totals=collections.Counter()
    details=[]
    for path in paths:
        try:
            cases,tol=load_fixture(path)
        except Exception as exc:
            totals["invalid_files"]+=1
            details.append({"file":path.name,"status":"invalid","error":str(exc)})
            continue
        totals["valid_files"]+=1
        totals["validated_cases"]+=len(cases)
        if evaluate is None: continue
        for c in cases:
            start=time.perf_counter()
            entry={"file":path.name,"id":c["id"],"category":c["category"]}
            try:
                actual=evaluate(c["category"],c["input"],path.name)
                err=compare(c["expected"],actual,tol)
                entry["status"]="failed" if err else "passed"
                if err: entry["error"]=err
            except NotImplementedError:
                entry["status"]="unsupported"
            except Exception as exc:
                entry.update(status="error",error=str(exc))
            entry["elapsedMs"]=(time.perf_counter()-start)*1000
            totals[entry["status"]]+=1
            details.append(entry)
    report={"mode":"adapter" if evaluate else "validation-only","totals":dict(totals),"details":details}
    if args.report:
        args.report.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
    print(json.dumps(report["totals"],indent=2))
    if totals["invalid_files"] or totals["failed"] or totals["error"]: return 1
    if evaluate and totals["unsupported"]: return 2
    return 0

if __name__=="__main__":
    sys.exit(main())
