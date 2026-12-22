from homeassistant.components.update import UpdateEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, CONF_MODEL, CONF_URL


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback):
    async_add_entities([BrotherFirmwareUpdateEntity(hass.data[DOMAIN][entry.entry_id], entry)])


class BrotherFirmwareUpdateEntity(CoordinatorEntity, UpdateEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_name = "Firmware-Download"
    _attr_title = "Brother Firmware Update"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_firmware_update"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "manufacturer": "Brother",
            "model": entry.options.get(CONF_MODEL, entry.data[CONF_MODEL]),
            "name": f"Brother {entry.options.get(CONF_MODEL, entry.data[CONF_MODEL])}",
            "configuration_url": entry.options.get(CONF_URL, entry.data[CONF_URL]),
        }
        self._previous_stamp = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        old = await self.async_get_last_state()
        if old and old.attributes.get("latest_version"):
            self._previous_stamp = old.attributes["latest_version"]
        elif self.latest_version:
            # First run establishes a baseline; it does not claim an update is available.
            self._previous_stamp = self.latest_version

    @property
    def installed_version(self):
        return self._previous_stamp or "Noch nicht erfasst"

    @property
    def latest_version(self):
        return self.coordinator.data.get("download_stamp")

    @property
    def release_url(self):
        return self.coordinator.data.get("url")

    @property
    def update_available(self):
        latest = self.latest_version
        return bool(latest and self._previous_stamp and latest != self._previous_stamp)

    @property
    def extra_state_attributes(self):
        return {
            "latest_version": self.latest_version,
            "Firmware-Kennung": self.coordinator.data.get("marker"),
            "Veröffentlichungsdatum": self.coordinator.data.get("release_date"),
            "Zuletzt geprüft": self.coordinator.data.get("checked_at"),
            "Hinweis": "Erkennt Änderungen am Brother-Firmware-Download. Kein verlässlicher Vergleich mit der installierten Drucker-Buildnummer.",
        }
