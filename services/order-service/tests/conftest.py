import pytest


def pytest_collection_modifyitems(items):
    seen_ids = {}
    errors = []

    for item in items:
        markers = list(item.iter_markers("test_case"))

        if len(markers) != 1:
            errors.append(
                f"{item.nodeid}: Exactly one test_case marker required"
            )
            continue

        metadata = markers[0].kwargs

        required_fields = ("id", "title", "requirement")

        missing_fields = [
            field for field in required_fields
            if not isinstance(metadata.get(field), str)
            or not metadata[field].strip()
        ]

        if missing_fields:
            errors.append(
                f"{item.nodeid}: Invalid or missing metadata: "
                f"{', '.join(missing_fields)}"
            )
            continue

        test_id = metadata["id"]

        if test_id in seen_ids:
            errors.append(
                f"Duplicate test ID {test_id}: "
                f"{seen_ids[test_id]} and {item.nodeid}"
            )
        else:
            seen_ids[test_id] = item.nodeid

    if errors:
        raise pytest.UsageError(
            "Test metadata validation failed:\n"
            + "\n".join(errors)
        )