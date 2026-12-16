"""Minimal local Databricks workspace API stub for offline `databricks bundle validate`.

usage: python mock_workspace.py <port> <bundle-init.json> [<bundle-init.json> ...]
Serves only what validate needs: current user, workspace status and the name lookups of the
Platform objects the configs reference (cluster policy bundles-<product>, SQL warehouse,
notification destination, instance pool). Binds to 127.0.0.1 only.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(sys.argv[1])
CONFIGS = [json.load(open(path)) for path in sys.argv[2:]]


def _names(key: str, default: str = "") -> list[str]:
    return sorted({c.get(key, default) for c in CONFIGS} - {""})


POLICIES = [{"policy_id": f"POLICY-{i}", "name": f"bundles-{n}"} for i, n in enumerate(_names("catalog_base"), 1)]
WAREHOUSES = [{"id": f"0000000000{i:06d}", "name": n} for i, n in enumerate(_names("warehouse_name", "wh-shared"), 1)]
DESTINATIONS = [
    {"id": f"00000000-0000-0000-0000-{i:012d}", "display_name": n, "destination_type": "WEBHOOK"}
    for i, n in enumerate(_names("notification_destination", "platform-alerts"), 1)
]
POOLS = [{"instance_pool_id": f"0000-000000-pool{i:04d}", "instance_pool_name": n} for i, n in enumerate(_names("instance_pool"), 1)]
ME = {"id": "7001", "userName": "00000000-0000-0000-0000-00000000c1d0", "active": True, "groups": [], "emails": []}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: dict) -> None:
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _not_mocked(self) -> None:
        if not self.path.startswith(("/.well-known/", "/oidc/.well-known/")):  # SDK host discovery probes
            print(f"mock_workspace: not mocked {self.command} {self.path}", file=sys.stderr)
        self._send(404, {"error_code": "NOT_FOUND", "message": "not mocked"})

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?")[0]
        if path == "/api/2.0/preview/scim/v2/Me":
            return self._send(200, ME)
        if path == "/api/2.0/policies/clusters/list":
            return self._send(200, {"policies": POLICIES, "total_count": len(POLICIES)})
        if path == "/api/2.0/sql/warehouses":
            return self._send(200, {"warehouses": WAREHOUSES})
        if path == "/api/2.0/notification-destinations":
            return self._send(200, {"results": DESTINATIONS})
        if path == "/api/2.0/instance-pools/list":
            return self._send(200, {"instance_pools": POOLS})
        if path.startswith("/api/2.0/permissions/directories/"):
            return self._send(200, {"object_id": "directories/1", "object_type": "directory", "access_control_list": []})
        if path == "/api/2.0/workspace/get-status":
            return self._send(200, {"object_type": "DIRECTORY", "path": "/", "object_id": 1})
        return self._not_mocked()

    def do_POST(self) -> None:  # noqa: N802
        if self.path.startswith("/api/2.0/workspace/mkdirs"):
            return self._send(200, {})
        return self._not_mocked()

    def log_message(self, *args) -> None:
        pass


HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
