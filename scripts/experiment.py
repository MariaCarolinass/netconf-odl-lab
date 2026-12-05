"""Execute uma sequência RESTCONF A/B no mount NETCONF local."""

import argparse
import base64
from datetime import datetime, timezone
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import ProxyHandler, Request, build_opener

from .preflight import NoRedirect, TOPOLOGY, connection_states, local_base


MEDIA_TYPE = "application/yang-data+json"
CONTAINER = "lab-device:device-config"
FIELDS = {"hostname": str, "mtu": int, "enabled": bool}


def request(opener, headers, method, url, data=None):
    body = None if data is None else json.dumps(data).encode()
    req = Request(url, data=body, headers=headers, method=method)
    if body is not None:
        req.add_header("Content-Type", MEDIA_TYPE)
    try:
        with opener.open(req, timeout=10) as response:
            return response.status, response.read()
    except HTTPError as error:
        with error:
            return error.code, error.read()


def settings(body):
    document = json.loads(body)
    container = document.get(CONTAINER) if isinstance(document, dict) else None
    if not isinstance(container, dict) or any(
        type(container.get(name)) is not kind for name, kind in FIELDS.items()
    ):
        raise ValueError("Resposta sem os três campos YANG com os tipos esperados.")
    return {name: container[name] for name in FIELDS}


def initial_absence(status, body):
    if status not in (404, 409):
        return False
    try:
        document = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return False
    if not isinstance(document, dict):
        return False
    errors = document.get("ietf-restconf:errors", document.get("errors"))
    entries = errors.get("error") if isinstance(errors, dict) else None
    return isinstance(entries, list) and bool(entries) and all(
        isinstance(entry, dict) and entry.get("error-tag") == "data-missing"
        for entry in entries
    )


def record(case_id, step, method, url, status, **fields):
    event = {
        "utc_timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "case_id": case_id,
        "step": step,
        "method": method,
        "url": url,
        "http_status": status,
        **fields,
    }
    print(json.dumps(event, ensure_ascii=False), flush=True)


def run(base, node_id, username, password):
    credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
    headers = {"Accept": MEDIA_TYPE, "Authorization": f"Basic {credentials}"}
    opener = build_opener(ProxyHandler({}), NoRedirect())
    node = f"{base}{TOPOLOGY}/node={quote(node_id, safe='')}"
    topology = node + "?content=nonconfig"
    resource = f"{node}/yang-ext:mount/{CONTAINER}"
    config = resource + "?content=config"

    status, body = request(opener, headers, "GET", topology)
    states = connection_states(json.loads(body)) if status == 200 else []
    record("T01", "mount", "GET", topology, status, states=states)
    if states != ["connected"]:
        raise ValueError("O nó NETCONF precisa estar conectado antes da escrita.")

    status, body = request(opener, headers, "GET", config)
    if status == 200:
        try:
            observed = settings(body)
        except ValueError:
            record("T03", "inicial", "GET", config, status, invalid_response=True)
            raise
        record("T03", "inicial", "GET", config, status, observed=observed)
    else:
        missing = initial_absence(status, body)
        record("T03", "inicial", "GET", config, status, data_missing=missing)
        if not missing:
            raise ValueError("Falha ao consultar a configuração inicial.")

    for step, hostname in (("A", "lab-router-a"), ("B", "lab-router-b")):
        expected = {"hostname": hostname, "mtu": 1500, "enabled": True}
        payload = {CONTAINER: expected}
        status, _ = request(opener, headers, "PUT", resource, payload)
        record("T04", step, "PUT", resource, status, payload=payload)
        if not 200 <= status < 300:
            raise ValueError(f"Escrita {step} falhou com HTTP {status}.")

        status, body = request(opener, headers, "GET", config)
        try:
            observed = settings(body) if status == 200 else None
        except ValueError:
            record("T05", step, "GET", config, status, confirmed=False)
            raise
        confirmed = observed == expected
        record("T05", step, "GET", config, status, observed=observed, confirmed=confirmed)
        if not confirmed:
            raise ValueError(f"Leitura {step} divergiu da escrita (HTTP {status}).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--node-id", default="17830-sim-device")
    args = parser.parse_args()
    password = os.getenv("ODL_PASSWORD")
    if not password:
        parser.error("defina ODL_PASSWORD para a conta local do laboratório")

    try:
        base = local_base(os.getenv("ODL_BASE_URL", "http://127.0.0.1:8182/restconf"))
        run(base, args.node_id, os.getenv("ODL_USERNAME", "admin"), password)
    except json.JSONDecodeError:
        print("Experimento interrompido. Resposta RESTCONF fora do formato JSON.", file=sys.stderr)
        return 1
    except (URLError, OSError):
        print("Experimento interrompido. Falha de transporte ou tempo limite.", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Experimento interrompido. {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
