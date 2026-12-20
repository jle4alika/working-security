from __future__ import annotations

from application.sout.fgis_export import build_fgis_xml


def test_build_fgis_xml_contains_workplace_number() -> None:
    xml = build_fgis_xml(
        [{"workplace_number": "RM-1", "title": "Цех", "factor_group": 2}],
        organization_name="Org",
    )
    assert b"RM-1" in xml
    assert b"SoutExport" in xml
    assert b"FactorGroup" in xml
    assert b"<Name>Org</Name>" in xml


def test_build_fgis_xml_omits_optional_nodes() -> None:
    xml = build_fgis_xml(
        [{"workplace_number": "X", "title": "Без класса"}],
        organization_name="",
    )
    assert b"AssessmentClass" not in xml
    assert b"EmployeeId" not in xml
