"""Read-only extraction helpers for IATA AIDX XML flight snapshots."""

from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd


def _local_name(element):
    return element.tag.rsplit("}", 1)[-1] if element is not None else ""


def _first_element(parent, name):
    if parent is None:
        return None
    return next((element for element in parent.iter() if _local_name(element) == name), None)


def _text(parent, name):
    element = _first_element(parent, name)
    if element is None:
        return None
    return (element.text or "").strip() or None


def _leg_rows(root, source_file):
    rows = []
    snapshot_timestamp = root.attrib.get("TimeStamp")
    for leg in (element for element in root.iter() if _local_name(element) == "FlightLeg"):
        identifier = next((element for element in leg if _local_name(element) == "LegIdentifier"), None)
        leg_data = next((element for element in leg if _local_name(element) == "LegData"), None)
        airline = _first_element(identifier, "Airline")
        public_status = _first_element(leg_data, "PublicStatus")
        terminal = _first_element(leg_data, "AircraftTerminal")

        row = {
            "source_file": source_file,
            "snapshot_timestamp": snapshot_timestamp,
            "airline": (airline.text or "").strip() if airline is not None else None,
            "flightnumber": _text(identifier, "FlightNumber"),
            "departureairport": _text(identifier, "DepartureAirport"),
            "arrivalairport": _text(identifier, "ArrivalAirport"),
            "origindate": _text(identifier, "OriginDate"),
            "public_status": (public_status.text or "").strip() if public_status is not None else None,
            "terminal": (terminal.text or "").strip() if terminal is not None else None,
        }

        qualifier_counts = Counter()
        if leg_data is not None:
            for operation in (element for element in leg_data.iter() if _local_name(element) == "OperationTime"):
                qualifier = operation.attrib.get("OperationQualifier") or "UNQUALIFIED"
                qualifier_counts[qualifier] += 1
                suffix = qualifier if qualifier_counts[qualifier] == 1 else "{}_{}".format(
                    qualifier, qualifier_counts[qualifier]
                )
                row["operation_time_{}".format(suffix)] = (operation.text or "").strip() or None
                row["operation_qualifier_{}".format(suffix)] = operation.attrib.get("OperationQualifier")
                row["operation_type_{}".format(suffix)] = operation.attrib.get("TimeType") or None
        rows.append(row)
    return rows


def extract_xml_messages(xml_dir):
    """Return one row per FlightLeg message and count-only collection metadata."""
    messages = []
    files = sorted(Path(xml_dir).glob("*.xml"))
    root_tags = Counter()
    namespaces = Counter()
    versions = Counter()
    parse_errors = 0
    files_without_legs = 0
    for path in files:
        try:
            root = ET.parse(path).getroot()
        except (ET.ParseError, OSError):
            parse_errors += 1
            continue
        root_tags[root.tag] += 1
        if "}" in root.tag:
            namespaces[root.tag.split("}", 1)[0].strip("{")] += 1
        versions[str(root.attrib.get("Version", "<missing>"))] += 1
        rows = _leg_rows(root, path.name)
        if not rows:
            files_without_legs += 1
        messages.extend(rows)

    summary = {
        "files": len(files),
        "root_tags": dict(root_tags),
        "namespaces": dict(namespaces),
        "versions": dict(versions),
        "parse_errors": parse_errors,
        "files_without_legs": files_without_legs,
        "flight_leg_messages": len(messages),
    }
    return pd.DataFrame(messages), summary
