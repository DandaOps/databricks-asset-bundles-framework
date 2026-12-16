"""Minimal Databricks App: shows the row count of the bronze table (standard library + databricks-sdk)."""
import html
import os
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

_TABLE = re.compile(r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$")


def count_query(table: str) -> str:
    """SQL text for the row count; rejects anything that is not catalog.schema.table."""
    if not _TABLE.match(table):
        raise ValueError(f"invalid table name: {table!r}")
    return f"SELECT count(*) AS row_count FROM {table}"


def row_count(table: str, warehouse_id: str) -> str:
    from databricks.sdk import WorkspaceClient  # preinstalled in the Apps runtime

    result = WorkspaceClient().statement_execution.execute_statement(
        statement=count_query(table), warehouse_id=warehouse_id, wait_timeout="30s"
    )
    if result.result and result.result.data_array:
        return str(result.result.data_array[0][0])
    return f"no result ({result.status.state if result.status else 'unknown'})"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        table = os.environ.get("SOURCE_TABLE", "")
        try:
            value = row_count(table, os.environ["WAREHOUSE_ID"])
        except Exception as exc:  # show the reason (e.g. missing SELECT grant) instead of a 500
            value = f"unavailable: {exc}"
        body = f"<h1>{html.escape(table)}</h1><p>rows: {html.escape(value)}</p>".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("DATABRICKS_APP_PORT", "8000"))), Handler).serve_forever()
