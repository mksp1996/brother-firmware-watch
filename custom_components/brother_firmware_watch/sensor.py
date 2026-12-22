"""Expose the latest actual firmware and query status."""

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory

from .const import DOMAIN, UPDATE_API
from .entity import BrotherFirmwareEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        LatestFirmwareSensor(coordinator, entry),
        FirmwareStatusSensor(coordinator, entry),
    ])


class LatestFirmwareSensor(BrotherFirmwareEntity, SensorEntity):
    _attr_name = "Neueste Firmware"
    _attr_icon = "mdi:printer"

    def __init__(self, coordinator, entry):
        # Preserve the ID from v0.2.0 for the latest-version sensor.
        super().__init__(coordinator, entry, "download_stamp")

    @property
    def native_value(self):
        return self.coordinator.data.get("latest_version")


class FirmwareStatusSensor(BrotherFirmwareEntity, SensorEntity):
    _attr_name = "Firmware-Prüfstatus"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_icon = "mdi:information-outline"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "status")

    @property
    def native_value(self):
        labels = {
            "update_available": "Update verfügbar",
            "up_to_date": "Aktuell",
            "installed_unknown": "Installierte Version unbekannt",
            "error": "Abfrage fehlgeschlagen",
        }
        return labels.get(self.coordinator.data.get("status"), "Unbekannt")

    @property
    def extra_state_attributes(self):
        return {
            **self.coordinator.data,
            "region_code": self.coordinator.spec,
            "source": UPDATE_API,
        }
