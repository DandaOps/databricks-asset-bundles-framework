import json

from dbx_lib.logging import get_logger


def test_json_line(capsys):
    log = get_logger("t")
    get_logger("t")  # idempotent: still one handler
    log.info("hello", extra={"rows": 3})
    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == 1
    rec = json.loads(lines[0])
    assert rec["msg"] == "hello" and rec["rows"] == 3 and rec["level"] == "INFO"
