# dbx_lib

Small, dependency-free helpers shared by all DandaOps data product bundles.

| module | purpose |
|---|---|
| `dbx_lib.naming` | validated Unity Catalog names: `table_name()`, `volume_path()` |
| `dbx_lib.args` | `parse_job_args()` for `python_wheel_task` parameters (`--key=value`) |
| `dbx_lib.logging` | `get_logger()` — one JSON line per record (readable in job run logs) |

It is shipped to clusters as its own wheel (bundle artifact `dbx_lib`), not via PyPI.

```bash
uv run pytest      # tests
uv build --wheel   # dist/dbx_lib-*.whl
```
