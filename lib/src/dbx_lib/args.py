"""Argument parsing for python_wheel_task entry points."""
import argparse
from collections.abc import Iterable, Mapping, Sequence


def parse_job_args(
    required: Iterable[str],
    argv: Sequence[str] | None = None,
    optional: Mapping[str, str] | None = None,
) -> argparse.Namespace:
    """Parse ``--key=value`` job parameters.

    ``required`` keys must be present; ``optional`` maps key -> default.
    Unknown parameters raise an error, so typos in job YAML fail fast.
    """
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in required:
        parser.add_argument(f"--{key}", required=True)
    for key, default in (optional or {}).items():
        parser.add_argument(f"--{key}", default=default)
    return parser.parse_args(argv)
