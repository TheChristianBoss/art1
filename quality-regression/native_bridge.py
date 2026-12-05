"""Opt-in JSON subprocess bridge for a trusted native engine test executable.

Request: {"fixture": str, "category": str, "input": any}
Response: {"status":"ok","actual": any}, {"status":"unsupported"},
or {"status":"error","message": str}. One request per invocation.
"""
import json
import subprocess
import math

class NativeBridge:
    def __init__(self, command, timeout=15):
        if not command or isinstance(command,str):
            raise ValueError("command must be a nonempty argument sequence")
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be positive and finite")
        self.command=tuple(command)
        self.timeout=timeout

    def evaluate(self, category, input_data, fixture_name):
        request={"fixture":fixture_name,"category":category,"input":input_data}
        try:
            result=subprocess.run(self.command, input=json.dumps(request,allow_nan=False),
                encoding="utf-8", capture_output=True, timeout=self.timeout, shell=False)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("native engine timeout") from exc
        if result.returncode:
            raise RuntimeError("native engine exit "+str(result.returncode)+": "+result.stderr[-1000:])
        try:
            response=json.loads(result.stdout)
        except ValueError as exc:
            raise RuntimeError("invalid native engine JSON response") from exc
        if not isinstance(response,dict):
            raise RuntimeError("native engine response must be an object")
        status=response.get("status")
        if status=="unsupported":
            raise NotImplementedError("unsupported native operation")
        if status=="error":
            raise RuntimeError(str(response.get("message","native engine error")))
        if status!="ok" or "actual" not in response:
            raise RuntimeError("invalid native engine response status or missing actual")
        return response["actual"]
