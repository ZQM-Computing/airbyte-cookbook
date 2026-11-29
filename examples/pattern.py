#!/usr/bin/env python3
"""Validate and normalize an Airbyte source definition offline.

Offline pattern from the ZQM Computing cookbook series. Uses bundled sample
data only: no credentials, network calls, or upstream tool binaries.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any

SAMPLE: Any = {"source":"postgres","host":"db.example.test","port":5432,"database":"app"}


def pattern(data: Any) -> dict:
    """Return a flat, JSON-serializable record from the sample input."""
    required = ("source", "host", "port", "database")
    missing = [key for key in required if not data.get(key)]
    if missing:
        return {"valid": False, "missing": missing}
    return {"valid": True, "source": data["source"], "endpoint": f'{data["host"]}:{data["port"]}', "database": data["database"]}


if __name__ == "__main__":
    print(json.dumps(pattern(SAMPLE), indent=2, sort_keys=True))
