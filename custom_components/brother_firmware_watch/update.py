"""Read-only Home Assistant update entity."""

from homeassistant.components.update import UpdateDeviceClass, UpdateEntity

from .const import DOMAIN, SUPPORT_URL
from .entity import BrotherFirmwareEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([BrotherFirmwareUpdateEntity(hass.data[DOMAIN][entry.entry_id], entry)])


class BrotherFirmwareUpdateEntity(BrotherFirmwareEntity, UpdateEntity):
    _attr_name = "Firmware"
    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_title = "Brother Firmware"
    _attr_release_url = SUPPORT_URL

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "firmware_update")

    @property
    def installed_version(self):
        return self.coordinator.data.get("installed_version")

    @property
    def latest_version(self):
        return self.coordinator.data.get("latest_version")

    @property
    def available(self):
        return super().available and self.coordinator.data.get("status") != "error"

    @property
    def has_update(self):
        return self.coordinator.data.get("status") == "update_available"

    def version_is_newer(self, latest_version, installed_version):
        return self.has_update
