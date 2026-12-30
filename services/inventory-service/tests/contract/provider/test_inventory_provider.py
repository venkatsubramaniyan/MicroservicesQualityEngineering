import os
from pathlib import Path

import pytest
from pact import Verifier

from tests.contract.provider.provider_states import PROVIDER_STATES


REPO_ROOT = Path(__file__).resolve().parents[5]

PACT_FILE = (
    REPO_ROOT
    / "services"
    / "order-service"
    / "tests"
    / "contract"
    / "pacts"
    / "order-service-inventory-service.json"
)

SERVICE_TOKEN_PATH = (
    REPO_ROOT / "secrets" / "order_service_token.txt"
)


@pytest.mark.test_case(
    id="PVT02",
    title="Verify Order Service inventory contracts",
    requirement="REQ02",
)
def test_inventory_provider_contract():

    assert os.getenv("APP_ENV") == "test", (
        "Provider verification requires APP_ENV=test"
    )

    verification_mode = os.getenv(
        "PACT_VERIFICATION_MODE",
        "local",
    ).lower()

    service_token = SERVICE_TOKEN_PATH.read_text(
        encoding="utf-8"
    ).strip()

    verifier = Verifier(
        "inventory-service",
        host="127.0.0.1",
    )

    verifier.add_transport(
        url="http://127.0.0.1:8005"
    )

    verifier.add_custom_header(
        "Authorization",
        f"Bearer {service_token}",
    )

    if verification_mode == "local":

        assert PACT_FILE.is_file(), (
            f"Pact file not found: {PACT_FILE}"
        )

        verifier.add_source(PACT_FILE)

    elif verification_mode == "broker":

        broker_url = os.environ["PACT_BROKER_BASE_URL"]
        provider_version = os.environ["PACT_PROVIDER_VERSION"]
        provider_branch = os.environ["PACT_PROVIDER_BRANCH"]

        verifier.broker_source(broker_url)

        verifier.set_publish_options(
            version=provider_version,
            branch=provider_branch,
        )

    else:
        raise ValueError(
            f"Unsupported verification mode: {verification_mode}"
        )

    verifier.state_handler(PROVIDER_STATES)

    verifier.verify()