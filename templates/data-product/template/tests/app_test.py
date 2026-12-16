import importlib.util
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location("app", Path(__file__).parents[1] / "src" / "app" / "app.py")
app = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(app)


def test_count_query():
    assert app.count_query("dev_x.bronze.t_raw") == "SELECT count(*) AS row_count FROM dev_x.bronze.t_raw"


def test_count_query_rejects_injection():
    with pytest.raises(ValueError):
        app.count_query("dev_x.bronze.t; DROP TABLE y")
