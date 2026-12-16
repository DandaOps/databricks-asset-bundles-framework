# databricks-asset-bundles-framework

> **[DandaOps](https://github.com/DandaOps)** · step 3 of 3: Data products — framework (code). The overview, the flow and the order of all repositories are on the [organization page](https://github.com/DandaOps).

Reusable code for data product repositories built with Databricks Declarative Automation Bundles:

```
templates/data-product/     custom bundle template (databricks_template_schema.json · library/ · template/)
lib/                        dbx_lib — shared Python helpers, shipped to clusters as its own wheel
examples/{azure,aws}/       example bundle-init.json for each cloud
tests/                      offline checks used by CI (render, schema, pytest, wheels, validate)
```

Product repositories are created from
[`databricks-asset-bundles-deployments-template`](https://github.com/DandaOps/databricks-asset-bundles-deployments-template)
and pin this repository by tag in their `cicd.yaml`.

## Use the template

```bash
databricks bundle init https://github.com/DandaOps/databricks-asset-bundles-framework \
  --template-dir templates/data-product --tag v0.1.0 \
  --config-file bundle-init.json --output-dir .
```

| parameter | meaning |
|---|---|
| `project_name` | bundle + Python package name, `<customer>_<product>` (e.g. `pure_sales`) |
| `catalog_base` | product name used by the Platform: catalog `<env>_<product>`, policy `bundles-<product>` |
| `cloud` | `azure` \| `aws` — default node type |
| `include_pipeline` | `yes` adds a Lakeflow declarative pipeline (bronze → curated) |
| `dev_host`, `test_host`, `prod_host` | workspace URLs (`https://…`) |
| `engineers_group` | account group with `CAN_VIEW` on test/prod (default `data-engineers`) |
| `compute` | `classic` (job clusters under `bundles-<product>`) \| `serverless` (job environments; the Platform usage policy applies automatically) |
| `instance_pool` | Platform instance pool for classic job clusters (`lookup.instance_pool`; empty = node type from the bundle) |
| `notification_destination` | Platform destination for failures and duration warnings (default `platform-alerts`; empty = none) |
| `notification_email` | optional address notified on job failure |
| `include_sql` | AI/BI dashboard, SQL alert and SQL task on `warehouse_name` |
| `warehouse_name` | Platform SQL warehouse (default `wh-shared`, `lookup.warehouse`) |
| `include_quality` | data quality monitor on the bronze table |
| `include_ml` / `include_serving` | MLflow experiment, Unity Catalog model, training job / model serving endpoint |
| `include_app` | minimal Databricks App reading the bronze table through the warehouse |
| `include_lakebase` | Lakebase Postgres project (Beta): production branch, primary endpoint, owner and engineers roles, application database, daily snapshot schedule |
| `lakebase_sync` | synced table bronze → Lakebase database (snapshot mode; with `include_lakebase`) |
| `include_vector_search` | Vector Search endpoint + Delta Sync index on a documents table |
| `include_genie` | Genie space on the bronze table (shared SQL warehouse; Platform `security.yaml bundles_sql_access` gives the bundles principal the Databricks SQL entitlement) |
| `include_features` | Feature View (Unity Catalog feature) on the bronze table |
| `include_ai_gateway` | Unity AI Gateway model service (schema `genai`) on a Databricks foundation model, with rate limit and inference table |
| `model_provider` | `none` \| `amazon_bedrock` \| `azure_openai` \| `openai`: external model provider service as fallback of the model service; set the bundle variables `external_model` and `external_model_api_type` to the provider's model |
| `model_provider_credential` | Platform service credential `<name>` (`unity-catalog.yaml service_credentials`) for `amazon_bedrock` / `azure_openai` (Azure: Platform `databricks.yaml azure_openai_accounts`) |
| `model_provider_base_url` | Azure OpenAI endpoint `https://<resource>.openai.azure.com` (empty = set the bundle variable later) |
| `model_provider_secret` | Unity Catalog secret `<schema>.<secret>` with the API key for `openai` (created outside the repository) |
| `mcp_connection` | Platform HTTP connection `<schema>.<connection>` in the product catalog (`unity-catalog.yaml connections` with `product`) for an MCP service |

Every `include_*` defaults to `no`. `examples/<cloud>/bundle-init.json` holds the defaults;
`examples/<cloud>/bundle-init.full.json` switches everything on (Azure serverless, AWS classic with a pool).
The template needs Databricks CLI v0.287.0 or later. Newer resource types raise that minimum, and the rendered
`databricks.yml` then sets `bundle.databricks_cli_version`: Genie 1.3.0, Lakebase 1.16.0, AI Gateway 1.17.0,
features 1.22.0.

Some resources need data that only exists after the first run, so enable them in a second pull
request: the quality monitor (bronze table), the serving endpoint (model version 1), the vector index
(documents table), and the Lakebase sync, Genie space and Feature View (bronze table).

The rendered bundle uses the official layout at the repository root:
`databricks.yml` · `resources/*.yml` · `src/` · `tests/` · `fixtures/` · `pyproject.toml`.

### What the bundle relies on (created by the DandaOps Platform)

- catalog `<env>_<product>` with grants for `bundles-<product>-<env>` (schemas and volumes are created by the bundle)
- landing volume `/Volumes/<env>_<product>/landing/files/` (file-arrival trigger)
- cluster policy `bundles-<product>` (looked up by name; `apply_policy_default_values: true`)
- SQL warehouse `wh-shared` with `CAN_USE` (`include_sql`, `include_quality`, `include_app`)
- notification destination `platform-alerts`
- serverless usage policy `bundles-<product>-<env>` (only policy of the principal, applied automatically)
- optional instance pool with `CAN_ATTACH_TO`; `CREATE_MODEL` on the catalog for `include_ml`
  (`unity-catalog.yaml bundles_privileges`)
- AI options: service credential `svc-<customer>-<env>-<name>` with `ACCESS`, HTTP connection with
  `USE CONNECTION` (MCP), Databricks SQL entitlement (Genie); `CREATE_FUNCTION`/`CREATE_TABLE` on the catalog

### Conventions

- Targets: `dev` (development mode, paused triggers, prefixed names), `test` and `prod` (production mode,
  `run_as` = `${var.run_as_sp}`, root path in the service principal's home, not `/Workspace/Shared`).
- Paths inside `resources/*.yml` are relative to that file: `../dist/*.whl`.
- `dbx_lib` is not a pip dependency. CI checks out this repository into `.framework/` and the bundle
  uploads two wheels: the product (`dist/`) and `dbx_lib` (`.framework/lib/dist/`).
- Checkpoints live in the `checkpoints` volume of the bronze schema, never under `landing/files/`.

## dbx_lib

See [lib/README.md](lib/README.md). `naming` (validated UC names), `args` (`--key=value` job parameters),
`logging` (JSON lines).

## Using the framework directly

The supported path is a data product repository created from the deployments template. There the bundle
is rendered once (first pull request), and CI builds, validates and deploys it. Both parts of this
repository can also be used on their own, pinned by tag.

### Render the bundle template

`databricks bundle init` (see [Use the template](#use-the-template)) accepts the repository URL and a tag.
An example `bundle-init.json` for each cloud is in `examples/`:

```json
{
  "project_name": "pure_sales",
  "catalog_base": "sales",
  "cloud": "azure",
  "include_pipeline": "yes",
  "dev_host": "https://adb-1111111111111111.11.azuredatabricks.net",
  "test_host": "https://adb-2222222222222222.12.azuredatabricks.net",
  "prod_host": "https://adb-3333333333333333.13.azuredatabricks.net",
  "engineers_group": "data-engineers"
}
```

### dbx_lib in your own code

For local development and tests, install it from the tag:

```bash
uv add "dbx-lib @ git+https://github.com/DandaOps/databricks-asset-bundles-framework@v0.1.0#subdirectory=lib"
```

```python
from dbx_lib.args import parse_job_args
from dbx_lib.logging import get_logger
from dbx_lib.naming import table_name, volume_path

log = get_logger("pure_sales")
args = parse_job_args(["catalog", "schema"], optional={"format": "json"})
target = table_name(args.catalog, args.schema, "orders_raw")                  # dev_sales.bronze.orders_raw
source = volume_path(args.catalog, "landing", "files", "orders")              # /Volumes/dev_sales/landing/files/orders
log.info("ingest", extra={"source": source, "target": target})
```

On a cluster, ship it as its own wheel next to the product wheel. Check out this repository at the same
tag into `.framework/`, then declare both artifacts in `databricks.yml`:

```yaml
artifacts:
  product:
    type: whl
    build: uv build --wheel
    path: .
  dbx_lib:
    type: whl
    build: uv build --wheel
    path: ./.framework/lib
```

```yaml
# resources/<job>.yml — paths are relative to this file
libraries:
  - whl: ../dist/*.whl
  - whl: ../.framework/lib/dist/*.whl
```

## Development

```bash
(cd lib && uv run pytest)          # unit tests of dbx_lib
tests/render_and_validate.sh       # render examples → schema → pytest → wheels → bundle validate (offline)
```

Releases are git tags (`v0.1.0`, …). Product repositories upgrade by changing `framework.ref`.

### Versions and upgrading

| What | Pinned where | Tested |
|---|---|---|
| Databricks CLI in CI | `databricks/setup-cli` commit SHA in the deployments template workflow (installs exactly its own version) | 1.31.0 |
| Minimum CLI of a bundle | `bundle.databricks_cli_version` in the rendered `databricks.yml` (set only when a selected resource needs it) | see Use the template |
| Databricks Runtime (classic) | bundle variables `spark_version`, `ml_spark_version` | 15.4 LTS |
| Serverless environment | bundle variable `serverless_environment_version` | 4 |
| Actions | commit SHAs, Dependabot proposes updates | — |

Upgrading the CLI:

1. Read the [CLI release notes](https://github.com/databricks/cli/releases) since the tested version.
2. Compare the bundle resource types: `databricks bundle schema` of the new CLI against the old one. A new
   type becomes a template option or is noted as not used.
3. Run `tests/render_and_validate.sh` with the new CLI on the `PATH`.
4. Update the `setup-cli` SHA (and version comment) in the deployments template `_deploy.yml`, the
   tested version above, and tag `vX.Y.Z`.

Runtime versions move with their support: before an LTS runtime reaches end of support, change the
defaults in `templates/data-product/template/databricks.yml.tmpl`, render, validate, and release. Existing
products change the variable in their own `databricks.yml`.

## License

Proprietary — all rights reserved. See [LICENSE](LICENSE). Commercial licensing on request: https://github.com/DandaOps
