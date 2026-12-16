#!/usr/bin/env bash
# Render the data-product template for every examples/<cloud>/bundle-init*.json and check the result:
#   1. official bundle JSON schema   2. pytest (with dbx_lib)   3. both wheels build
#   4. `databricks bundle validate` for dev/test/prod against a local mock workspace
# bundle-init.json = defaults, bundle-init.full.json = every option on; tests/fixtures/bundle-init.*.json
# cover the remaining option values (other model providers).
# Needs: databricks CLI, uv. Offline: no workspace, no credentials.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=${WORK:-$(mktemp -d)}
PORT=${PORT:-8765}
PY="uv run -q --no-project --with jsonschema --with pyyaml --with regex python -I"
# bundle init needs some auth config even though it does not call the workspace
export DATABRICKS_HOST=https://dbc-00000000-0000.cloud.databricks.com DATABRICKS_TOKEN=offline-render

databricks bundle schema > "$WORK/schema.json"

configs=("$ROOT"/examples/*/bundle-init*.json "$ROOT"/tests/fixtures/bundle-init.*.json)
python3 -I "$ROOT/tests/mock_workspace.py" "$PORT" "${configs[@]}" & MOCK=$!
trap 'kill $MOCK 2>/dev/null || true' EXIT
sleep 1

for cfg in "${configs[@]}"; do
  variant=$(basename "$cfg" .json); variant=${variant#bundle-init}
  name=$(basename "$(dirname "$cfg")")${variant/./-}
  out="$WORK/$name"
  echo "== $name"
  databricks bundle init "$ROOT/templates/data-product" --config-file "$cfg" --output-dir "$out" >/dev/null
  mkdir -p "$out/.framework" && cp -r "$ROOT/lib" "$out/.framework/lib"
  $PY "$ROOT/tests/validate_bundle.py" "$WORK/schema.json" "$out"
  (cd "$out" && uv run -q pytest -q)
  (cd "$out" && uv build -q --wheel -o dist . && cd .framework/lib && uv build -q --wheel -o dist .)
  ls "$out"/dist/*.whl "$out"/.framework/lib/dist/*.whl >/dev/null
  sed -i -E "s#host: https://[^ ]+#host: http://127.0.0.1:$PORT#" "$out/databricks.yml"
  for t in dev test prod; do
    log="$WORK/$name-validate-$t.log"
    if ! (cd "$out" && DATABRICKS_HOST=http://127.0.0.1:$PORT BUNDLE_VAR_run_as_sp=00000000-0000-0000-0000-00000000c1d0 \
       databricks bundle validate -t "$t" >"$log" 2>&1); then
      cat "$log"; exit 1
    fi
    if grep -qiE '^(warning|recommendation)' "$log"; then cat "$log"; echo "   validate $t: warnings"; exit 1; fi
    echo "   validate $t: ok"
  done
done
echo "all examples OK ($WORK)"
