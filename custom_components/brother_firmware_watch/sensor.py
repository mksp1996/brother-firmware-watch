from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, CONF_MODEL, CONF_URL


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        BrotherFirmwareDownloadSensor(coordinator, entry, "download_stamp", "Firmware-Download"),
        BrotherFirmwareDownloadSensor(coordinator, entry, "release_date", "Firmware-Veröffentlichungsdatum"),
    ])


class BrotherFirmwareDownloadSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, key, name):
        super().__init__(coordinator)
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "manufacturer": "Brother",
            "model": entry.options.get(CONF_MODEL, entry.data[CONF_MODEL]),
            "name": f"Brother {entry.options.get(CONF_MODEL, entry.data[CONF_MODEL])}",
            "configuration_url": entry.options.get(CONF_URL, entry.data[CONF_URL]),
        }

    @property
    def native_value(self):
        return self.coordinator.data.get(self.key)

    @property
    def extra_state_attributes(self):
        return {
            "Versionskennung": self.coordinator.data.get("marker"),
            "Originaleintrag": self.coordinator.data.get("row"),
            "Zuletzt geprüft": self.coordinator.data.get("checked_at"),
            "Quelle": self.coordinator.data.get("url"),
            "Hinweis": "Dies ist der Veröffentlichungsstand des Firmware-Update-Downloads, nicht zwingend die Buildnummer der Drucker-Firmware.",
        }
