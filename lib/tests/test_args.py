import pytest

from dbx_lib.args import parse_job_args


def test_required_and_defaults():
    a = parse_job_args(["catalog"], ["--catalog=dev_sales"], optional={"format": "json"})
    assert a.catalog == "dev_sales" and a.format == "json"


def test_missing_required_fails():
    with pytest.raises(SystemExit):
        parse_job_args(["catalog"], [])


def test_unknown_fails():
    with pytest.raises(SystemExit):
        parse_job_args(["catalog"], ["--catalog=x", "--catlog=y"])
