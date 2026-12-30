import os
from pathlib import Path

import pytest
from pact import Verifier

from tests.contract.provider.provider_states import PROVIDER_STATES


PACT_FILE = (
    Path(__file__).resolve().parents[4]
    / "order-service"
    / "tests"
    / "contract"
    / "pacts"
    / "order-service-product-service.json"
)


@pytest.mark.test_case(
    id="PVT01",
    title="Verify Order Service product contracts",
    requirement="REQ02",
)
def test_product_provider_contract():
    assert os.getenv("APP_ENV") == "test", (
        "Provider verification requires APP_ENV=test"
    )

    verification_mode = os.getenv(
        "PACT_VERIFICATION_MODE", "local"
    ).lower()

    verifier = Verifier(
        "product-service",
        host="127.0.0.1",
    )

    verifier.add_transport(
        url="http://127.0.0.1:8003"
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