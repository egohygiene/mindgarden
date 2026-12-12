#!/usr/bin/env python3
"""Reproduce selected-source capture, JSON/SQLite resync and clean recovery offline."""

from argparse import ArgumentParser
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
try:
    import mindgarden
except ModuleNotFoundError:
    sys.path.insert(0, str(ROOT / "src"))
    import mindgarden

from mindgarden.domain.contracts import canonical_json

sys.path.insert(0, str(ROOT))
from tests.store_resync_fixture import run_demo


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--require-source", action="store_true")
    arguments = parser.parse_args()
    if arguments.require_source and not Path(mindgarden.__file__).resolve().is_relative_to(ROOT / "src"):
        parser.error("Exact source engine required")
    result = canonical_json(run_demo(arguments.workspace))
    if arguments.report:
        with arguments.report.open("xb") as output:
            output.write(result)
    print(result.decode(), end="")


if __name__ == "__main__":
    main()
