"""Constants for Brother Firmware Watch."""

DOMAIN = "brother_firmware_watch"
CONF_MODEL = "model"
CONF_SPEC = "spec"
CONF_INSTALLED_VERSION = "installed_version"
DEFAULT_MODEL = "MFC-L2710DW"
DEFAULT_SPEC = "0A03"  # Germany; verify other regions before using them.
UPDATE_API = "https://firmverup.brother.co.jp/kne_bh7_update_nt_ssl/ifax2.asmx/fileUpdate"
SUPPORT_URL = "https://support.brother.com/g/b/downloadlist.aspx?c=de&lang=de&os=10018&prod=mfcl2710dw_us_eu_as"
# A version used by existing clients for a metadata-only latest-version lookup.
PROBE_VERSION = "B0000000000"
