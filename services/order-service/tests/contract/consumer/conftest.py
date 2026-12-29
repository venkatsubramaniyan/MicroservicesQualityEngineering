from pathlib import Path

import pytest


PACT_DIR = Path(__file__).resolve().parents[1] / "pacts"


@pytest.fixture(scope="session", autouse=True)
def clean_pact_contracts():
    PACT_DIR.mkdir(parents=True, exist_ok=True)

    for pact_file in PACT_DIR.glob("*.json"):
        pact_file.unlink()