"""Read-only Brother main-firmware metadata protocol.

Wire format observed in existing Brother updater clients. No firmware is
downloaded or installed, and no printer IP address or serial is transmitted.
See README for references and the limitations of this undocumented service.
"""

import re
from dataclasses import dataclass
from xml.etree import ElementTree as ET

from .const import PROBE_VERSION

_VERSION = re.compile(r"[A-Z]{1,6}[0-9]{10}", re.IGNORECASE)
_MODEL = re.compile(r"[A-Za-z0-9-]{2,40}")
_SPEC = re.compile(r"[0-9A-Fa-f]{4}")
MAX_RESPONSE = 131072


class ProtocolError(ValueError):
    """The vendor did not return usable firmware metadata."""


@dataclass(frozen=True)
class FirmwareResult:
    installed: str | None
    latest: str
    status: str


def normalize_model(value: str) -> str:
    """Normalize strings such as 'Brother MFC-L2710DW series'."""
    value = value.strip()
    value = re.sub(r"^Brother\s+", "", value, flags=re.IGNORECASE)
    value = re.sub(r"\s+series$", "", value, flags=re.IGNORECASE)
    return value.upper()


def valid_model(value: str) -> bool:
    return bool(_MODEL.fullmatch(normalize_model(value)))


def valid_spec(value: str) -> bool:
    return bool(_SPEC.fullmatch(value.strip()))


def firmware_version(value: str | None) -> str | None:
    if isinstance(value, str) and _VERSION.fullmatch(value.strip()):
        return value.strip().upper()
    return None


def build_request(model: str, spec: str, installed: str | None) -> bytes:
    if not valid_model(model) or not valid_spec(spec):
        raise ProtocolError("Invalid model or region code")
    if installed is not None and not firmware_version(installed):
        raise ProtocolError("Invalid installed firmware version")

    root = ET.Element("REQUESTINFO")
    tool = ET.SubElement(root, "FIRMUPDATETOOLINFO")
    for tag, text in (("FIRMCATEGORY", "MAIN"), ("OS", "WIN_NATIVE"), ("INSPECTMODE", "0")):
        ET.SubElement(tool, tag).text = text
    update = ET.SubElement(root, "FIRMUPDATEINFO")
    info = ET.SubElement(update, "MODELINFO")
    for tag, text in (
        ("NAME", normalize_model(model) + " series"),
        ("SPEC", spec.upper().strip()),
        ("DRIVER", "EWS"),
    ):
        ET.SubElement(info, tag).text = text
    firm = ET.SubElement(ET.SubElement(info, "FIRMINFO"), "FIRM")
    ET.SubElement(firm, "ID").text = "MAIN"
    ET.SubElement(firm, "VERSION").text = installed or PROBE_VERSION
    for tag, text in (("DRIVERCNT", "1"), ("LOGNO", "2"), ("NEEDRESPONSE", "1")):
        ET.SubElement(update, tag).text = text
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def parse_response(payload: bytes, installed: str | None) -> FirmwareResult:
    """Interpret VERSIONCHECK rather than guessing ordering from build strings."""
    if len(payload) > MAX_RESPONSE or b"<!DOCTYPE" in payload.upper() or b"<!ENTITY" in payload.upper():
        raise ProtocolError("Invalid or oversized XML response")
    try:
        # Force UTF-8 so an alternate encoding cannot hide a DTD declaration.
        root = ET.fromstring(payload.decode("utf-8-sig"))
    except (ET.ParseError, UnicodeError) as err:
        raise ProtocolError("Brother returned no valid XML") from err
    if root.tag != "RESPONSEINFO":
        raise ProtocolError("Unexpected response from Brother")
    nodes = root.findall("./FIRMUPDATEINFO")
    if len(nodes) != 1:
        raise ProtocolError("No unambiguous firmware metadata returned")
    node = nodes[0]
    category = (node.findtext("FIRMID") or "MAIN").strip().upper()
    if category != "MAIN":
        raise ProtocolError("Unexpected firmware category")
    raw_check = (node.findtext("VERSIONCHECK") or "").strip()
    latest = firmware_version(node.findtext("LATESTVERSION"))

    if raw_check == "0" and latest:
        if installed and installed == latest:
            raise ProtocolError("Inconsistent firmware result")
        return FirmwareResult(installed, latest, "update_available" if installed else "installed_unknown")
    if raw_check == "1" and installed:
        if latest and latest != installed:
            raise ProtocolError("Inconsistent firmware result")
        return FirmwareResult(installed, installed, "up_to_date")
    if raw_check == "2":
        raise ProtocolError("Brother rejected model, region or device context")
    raise ProtocolError("Brother did not confirm a usable firmware version")
