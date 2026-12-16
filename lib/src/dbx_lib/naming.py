"""Unity Catalog naming helpers."""
import re

_IDENT = re.compile(r"^[a-z][a-z0-9_]*$")


def validate_identifier(name: str) -> str:
    """Return ``name`` if it is a lowercase UC identifier, else raise ValueError."""
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid Unity Catalog identifier: {name!r}")
    return name


def table_name(catalog: str, schema: str, table: str) -> str:
    """Three-level table name ``catalog.schema.table``."""
    return ".".join(validate_identifier(p) for p in (catalog, schema, table))


def volume_path(catalog: str, schema: str, volume: str, *parts: str) -> str:
    """Path inside a UC volume: ``/Volumes/catalog/schema/volume/part...``."""
    base = "/".join(validate_identifier(p) for p in (catalog, schema, volume))
    tail = "/".join(p.strip("/") for p in parts if p.strip("/"))
    return f"/Volumes/{base}/{tail}" if tail else f"/Volumes/{base}/"
