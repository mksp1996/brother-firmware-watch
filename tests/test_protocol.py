"""Offline regression tests without installing Home Assistant."""
import importlib
import pathlib
import sys
import types
import unittest
from xml.etree import ElementTree as ET

# Import only the standalone protocol, not the Home Assistant integration.
pkg = types.ModuleType("firmware_watch_test")
pkg.__path__ = [str(pathlib.Path(__file__).resolve().parents[1] /
                    "custom_components" / "brother_firmware_watch")]
sys.modules[pkg.__name__] = pkg
p = importlib.import_module("firmware_watch_test.protocol")


def response(check, latest=None, category="MAIN"):
    root = ET.Element("RESPONSEINFO")
    info = ET.SubElement(root, "FIRMUPDATEINFO")
    ET.SubElement(info, "VERSIONCHECK").text = check
    ET.SubElement(info, "FIRMID").text = category
    if latest:
        ET.SubElement(info, "LATESTVERSION").text = latest
    return ET.tostring(root)


class ProtocolTests(unittest.TestCase):
    def test_request(self):
        root = ET.fromstring(p.build_request("Brother MFC-L2710DW series", "0a03", "U2104191922"))
        self.assertEqual(root.findtext(".//NAME"), "MFC-L2710DW series")
        self.assertEqual(root.findtext(".//SPEC"), "0A03")
        self.assertEqual(root.findtext(".//VERSION"), "U2104191922")
        self.assertIsNone(root.find(".//SELIALNO"))
        self.assertEqual(root.findtext(".//INSPECTMODE"), "0")

    def test_latest_without_installed(self):
        root = ET.fromstring(p.build_request("MFC-L2710DW", "0A03", None))
        self.assertEqual(root.findtext(".//VERSION"), p.PROBE_VERSION)
        result = p.parse_response(response("0", "V2106151824"), None)
        self.assertEqual(result.status, "installed_unknown")
        self.assertIsNone(result.installed)
        self.assertEqual(result.latest, "V2106151824")

    def test_upgrade(self):
        result = p.parse_response(response("0", "V2106151824"), "U2104191922")
        self.assertEqual(result.status, "update_available")
        self.assertEqual(result.latest, "V2106151824")

    def test_up_to_date(self):
        result = p.parse_response(response("1"), "U2104191922")
        self.assertEqual(result.status, "up_to_date")
        self.assertEqual(result.latest, result.installed)

    def test_invalid_responses_are_not_current(self):
        for body in (response("2"), response("0"), response("0", "nonsense"),
                     response("0", "U2104191922"), response("1", "V2106151824"),
                     response("0", "V2106151824", category="SUB5"),
                     b"<RESPONSEINFO/>", b"<html>Forbidden</html>",
                     b"<!DOCTYPE x><RESPONSEINFO/>", b"a" * (p.MAX_RESPONSE + 1)):
            with self.subTest(body=body[:40]), self.assertRaises(p.ProtocolError):
                p.parse_response(body, "U2104191922")

    def test_no_current_claim_for_probe(self):
        with self.assertRaises(p.ProtocolError):
            p.parse_response(response("1"), None)

    def test_input_validation(self):
        self.assertFalse(p.valid_spec("DE"))
        self.assertFalse(p.valid_model("x<script>"))
        self.assertIsNone(p.firmware_version("unknown"))
        self.assertEqual(p.firmware_version(" zj2601011234 "), "ZJ2601011234")
        with self.assertRaises(p.ProtocolError):
            p.build_request("MFC-L2710DW", "0A03", "unknown")


if __name__ == "__main__":
    unittest.main()
