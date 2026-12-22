import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from .const import DOMAIN, CONF_MODEL, CONF_URL, DEFAULT_MODEL, DEFAULT_URL


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            await self.async_set_unique_id("brother_firmware_watch_" + user_input[CONF_MODEL].lower().replace("-", "_"))
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=f"Brother {user_input[CONF_MODEL]} Firmware", data=user_input)
        schema = vol.Schema({
            vol.Required(CONF_MODEL, default=DEFAULT_MODEL): str,
            vol.Required(CONF_URL, default=DEFAULT_URL): str,
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return OptionsFlow(config_entry)


class OptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        current = {**self.config_entry.data, **self.config_entry.options}
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        schema = vol.Schema({
            vol.Required(CONF_MODEL, default=current.get(CONF_MODEL, DEFAULT_MODEL)): str,
            vol.Required(CONF_URL, default=current.get(CONF_URL, DEFAULT_URL)): str,
        })
        return self.async_show_form(step_id="init", data_schema=schema)
