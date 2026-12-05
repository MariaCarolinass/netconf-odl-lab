"""Colete ciclos sequenciais PUT/GET e execute o caso inválido T06."""

import argparse
import base64
import csv
from datetime import datetime, timezone
from functools import partial
import json
import os
from pathlib import Path
import time
from http.client import HTTPException
from urllib.parse import quote
from urllib.request import ProxyHandler, build_opener

from .experiment import CONTAINER, MEDIA_TYPE, request, settings
from .preflight import NoRedirect, TOPOLOGY, connection_states, local_base


FIELDS = (
    "run_id", "utc_timestamp", "case_id", "iteration", "operation", "http_status",
    "elapsed_ms", "expected_value", "observed_value", "success", "error_category",
)
HTTP_ERRORS = {
    "invalid-value", "malformed-message", "operation-failed",
    "data-missing", "access-denied", "bad-element",
}


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def http_error_tags(body):
    try:
        document = json.loads(body)
        errors = document.get("ietf-restconf:errors", document.get("errors"))
        return [
            entry["error-tag"] if entry["error-tag"] in HTTP_ERRORS else "other"
            for entry in errors["error"]
        ]
    except (AttributeError, KeyError, TypeError, ValueError):
        return []


def measure(send, method, url, expected, payload=None):
    started = utc_now()
    start = time.perf_counter()
    try:
        status, body = send(method, url, payload)
    except (OSError, HTTPException):
        return {"utc_timestamp": started, "http_status": None,
                "elapsed_ms": round((time.perf_counter() - start) * 1000, 6),
                "observed_value": None, "success": False, "error_category": "transport"}, b""
    elapsed_ms = round((time.perf_counter() - start) * 1000, 6)

    observed = None
    error = "" if 200 <= status < 300 else "http"
    if not error and method == "GET":
        try:
            observed = settings(body)
            if observed != expected:
                error = "mismatch"
        except ValueError:
            error = "invalid_response"
    return {"utc_timestamp": started, "http_status": status, "elapsed_ms": elapsed_ms,
            "observed_value": observed, "success": not error, "error_category": error}, body


def collect(path, send, resource, count, offset):
    with path.open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS)
        writer.writeheader()
        for iteration in range(1, count + 1):
            host = "lab-router-a" if (iteration + offset) % 2 else "lab-router-b"
            expected = {"hostname": host, "mtu": 1500, "enabled": True}
            put, _ = measure(send, "PUT", resource, expected, {CONTAINER: expected})
            write_row(writer, path.parent.name, iteration, "T04", "PUT", expected, put)
            output.flush()
            if put["success"]:
                get, _ = measure(send, "GET", resource + "?content=config", expected)
            else:
                get = {"utc_timestamp": utc_now(), "success": False,
                       "error_category": "skipped_after_put_failure"}
            write_row(writer, path.parent.name, iteration, "T05", "GET", expected, get)
            output.flush()


def write_row(writer, run_id, iteration, case_id, method, expected, result):
    row = dict(result)
    observed = row.get("observed_value")
    row.update(run_id=run_id, iteration=iteration, case_id=case_id, operation=method,
               expected_value=json.dumps(expected, sort_keys=True),
               observed_value=json.dumps(observed, sort_keys=True) if observed is not None else "",
               success=int(row["success"]))
    writer.writerow(row)


def invalid_case(send, resource):
    started = utc_now()
    config = resource + "?content=config"
    status, body = send("GET", config)
    if status != 200:
        return {"case_id": "T06", "utc_start": started, "utc_end": utc_now(),
                "before_http_status": status, "confirmed": False, "error_category": "baseline_http"}
    before = settings(body)
    invalid = {**before, "mtu": 575}
    put, body = measure(send, "PUT", resource, invalid, {CONTAINER: invalid})
    after, _ = measure(send, "GET", config, before)
    tags = http_error_tags(body)
    rejected = put["http_status"] == 400 and "invalid-value" in tags
    return {"case_id": "T06", "utc_start": started, "utc_end": utc_now(),
            "before_http_status": status, "before": before, "sent": invalid,
            "put_http_status": put["http_status"], "put_error_tags": tags,
            "get_http_status": after["http_status"], "after": after["observed_value"],
            "confirmed": rejected and after["success"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Diretório novo para a execução.")
    parser.add_argument("--node-id", default="17830-sim-device")
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--cycles", type=int, default=30)
    args = parser.parse_args()
    password = os.getenv("ODL_PASSWORD")
    if not password or args.cycles < 1 or args.warmup < 0:
        parser.error("Defina ODL_PASSWORD, --cycles ≥ 1 e --warmup ≥ 0.")

    try:
        base = local_base(os.getenv("ODL_BASE_URL", "http://127.0.0.1:8182/restconf"))
        user = os.getenv("ODL_USERNAME", "admin")
        auth = base64.b64encode(f"{user}:{password}".encode()).decode()
        send = partial(request, build_opener(ProxyHandler({}), NoRedirect()),
                       {"Accept": MEDIA_TYPE, "Authorization": f"Basic {auth}"})
        node = f"{base}{TOPOLOGY}/node={quote(args.node_id, safe='')}"
        status, body = send("GET", node + "?content=nonconfig")
        if status != 200 or connection_states(json.loads(body)) != ["connected"]:
            parser.exit(1, f"O nó NETCONF precisa estar conectado. HTTP {status}.\n")

        resource = f"{node}/yang-ext:mount/{CONTAINER}"
        args.output.mkdir()
        collect(args.output / "warmup.csv", send, resource, args.warmup, 0)
        collect(args.output / "metrics.csv", send, resource, args.cycles, args.warmup)
        result = invalid_case(send, resource)
        (args.output / "invalid.json").write_text(json.dumps(result, indent=2) + "\n")
    except (ValueError, OSError, HTTPException) as error:
        parser.exit(1, f"Coleta interrompida ({type(error).__name__}).\n")
    print(f"Medições em {args.output}. T06 confirmado: {result['confirmed']}.")
    return 0 if result["confirmed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
