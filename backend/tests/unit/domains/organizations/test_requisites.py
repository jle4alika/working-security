from __future__ import annotations

import pytest

from application.organizations.requisites import merge_organization_details


def test_merge_details_validates_inn() -> None:
    merged = merge_organization_details({"inn": "7700000000"}, {"kpp": "770701001"})
    assert merged["inn"] == "7700000000"
    assert merged["kpp"] == "770701001"
    assert merged["schema_version"] == "2025.1"


def test_merge_details_rejects_bad_inn() -> None:
    with pytest.raises(ValueError, match="ИНН"):
        merge_organization_details({}, {"inn": "123"})
