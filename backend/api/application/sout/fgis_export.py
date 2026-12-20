from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any


def build_fgis_xml(workplaces: list[dict[str, Any]], *, organization_name: str) -> bytes:
    root = ET.Element("SoutExport", attrib={"xmlns": "urn:fgis:sout:export:v1"})
    org_el = ET.SubElement(root, "Organization")
    ET.SubElement(org_el, "Name").text = organization_name or ""
    wp_parent = ET.SubElement(root, "Workplaces")
    for wp in workplaces:
        node = ET.SubElement(wp_parent, "Workplace")
        ET.SubElement(node, "Number").text = str(wp.get("workplace_number", ""))
        ET.SubElement(node, "Title").text = str(wp.get("title", ""))
        fg = wp.get("factor_group")
        if fg is not None:
            ET.SubElement(node, "FactorGroup").text = str(fg)
        ac = wp.get("assessment_class")
        if ac is not None:
            ET.SubElement(node, "AssessmentClass").text = str(ac)
        emp = wp.get("employee_id")
        if emp:
            ET.SubElement(node, "EmployeeId").text = str(emp)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)
