import pytest

from dbx_lib.naming import table_name, validate_identifier, volume_path


def test_table_name():
    assert table_name("dev_sales", "bronze", "t") == "dev_sales.bronze.t"


@pytest.mark.parametrize("bad", ["Dev-Sales", "1abc", "", "a.b", None])
def test_rejects_invalid(bad):
    with pytest.raises(ValueError):
        validate_identifier(bad)


def test_volume_path():
    assert volume_path("dev_sales", "landing", "files") == "/Volumes/dev_sales/landing/files/"
    assert volume_path("dev_sales", "bronze", "checkpoints", "/ingest/", "schema") == "/Volumes/dev_sales/bronze/checkpoints/ingest/schema"
