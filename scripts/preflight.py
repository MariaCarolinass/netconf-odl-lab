"""Local diagnostics; no configuration changes, no raw response logging."""
import argparse
import base64
import json
import os
import shutil
import socket
import subprocess
import sys
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.error import HTTPError, URLError

TOPOLOGY = "/data/network-topology:network-topology/topology=topology-netconf"


def local_base(url):
    parsed = urlsplit(url)
    if (parsed.scheme not in ("http", "https") or parsed.hostname not in
            ("localhost", "127.0.0.1", "::1") or parsed.username or parsed.password
            or parsed.query or parsed.fragment):
        raise ValueError("Use apenas URL HTTP(S) local, sem credenciais ou query.")
    return url.rstrip("/")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def connection_states(obj):
    """Return only safe status values, never topology credentials."""
    states = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key.split(":")[-1] == "connection-status" and isinstance(value, str):
                states.append(value if value in {"connected", "connecting", "unable-to-connect"} else "outro")
            elif isinstance(value, (dict, list)):
                states.extend(connection_states(value))
    elif isinstance(obj, list):
        for value in obj:
            states.extend(connection_states(value))
    return states


def check_odl():
    try:
        base = local_base(os.getenv("ODL_BASE_URL", "http://127.0.0.1:8182/restconf"))
        password = os.getenv("ODL_PASSWORD")
        if not password:
            print("ODL: defina ODL_PASSWORD na sessao de shell.")
            return False
        auth = base64.b64encode(f'{os.getenv("ODL_USERNAME", "admin")}:{password}'.encode()).decode()
        req = Request(base + TOPOLOGY + "?content=nonconfig", headers={
            "Authorization": "Basic " + auth, "Accept": "application/yang-data+json"})
        opener = build_opener(ProxyHandler({}), NoRedirect())
        with opener.open(req, timeout=10) as response:
            payload = json.load(response)
            print(f"ODL HTTP {response.status}; estados NETCONF: {connection_states(payload)}")
            return 200 <= response.status < 300
    except HTTPError as exc:
        print(f"ODL: HTTP {exc.code}; consulte feature, endpoint e autenticacao.")
    except (URLError, OSError, ValueError):
        print("ODL: falha de conexao, URL ou resposta JSON; confira ambiente.")
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-services", action="store_true")
    args = parser.parse_args()
    print(f"Python: {sys.version.split()[0]}")
    java = shutil.which("java")
    if java:
        try:
            subprocess.run([java, "-version"], timeout=10, check=True)
        except (OSError, subprocess.SubprocessError):
            print("Java: erro ao executar java -version.")
    else:
        print("Java: nao encontrado.")
    if not args.check_services:
        return 0
    odl_ok = check_odl()
    try:
        port = int(os.getenv("NETCONF_PORT", "17830"))
        with socket.create_connection(("127.0.0.1", port), timeout=3):
            print(f"NETCONF: porta TCP {port} acessivel (nao comprova sessao NETCONF).")
        port_ok = True
    except (OSError, ValueError, OverflowError):
        print("NETCONF: porta local indisponivel.")
        port_ok = False
    return 0 if odl_ok and port_ok else 1


if __name__ == "__main__":
    sys.exit(main())
