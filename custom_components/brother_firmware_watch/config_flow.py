"""Configure firmware metadata queries."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

from .const import (
    DOMAIN, CONF_MODEL, CONF_SPEC, CONF_INSTALLED_VERSION, DEFAULT_MODEL,
    DEFAULT_SPEC,
)
from .protocol import firmware_version, normalize_model, valid_model, valid_spec


def _schema(current):
    return vol.Schema({
        vol.Required(CONF_MODEL, default=current.get(CONF_MODEL, DEFAULT_MODEL)): str,
        vol.Required(CONF_SPEC, default=current.get(CONF_SPEC, DEFAULT_SPEC)): str,
        vol.Optional(CONF_INSTALLED_VERSION, default=current.get(CONF_INSTALLED_VERSION, "")): str,
    })


def _validate(user_input):
    errors = {}
    if not valid_model(user_input[CONF_MODEL]):
        errors[CONF_MODEL] = "invalid_model"
    if not valid_spec(user_input[CONF_SPEC]):
        errors[CONF_SPEC] = "invalid_spec"
    version = user_input.get(CONF_INSTALLED_VERSION, "").strip()
    if version and not firmware_version(version):
        errors[CONF_INSTALLED_VERSION] = "invalid_version"
    data = {
        CONF_MODEL: normalize_model(user_input[CONF_MODEL]),
        CONF_SPEC: user_input[CONF_SPEC].strip().upper(),
        CONF_INSTALLED_VERSION: version.upper(),
    }
    return errors, data


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            errors, data = _validate(user_input)
            if not errors:
                await self.async_set_unique_id(
                    f"{DOMAIN}_{data[CONF_MODEL].lower().replace('-', '_')}"
                )
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Brother {data[CONF_MODEL]} Firmware", data=data)
        return self.async_show_form(
            step_id="user", data_schema=_schema(user_input or {}), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return OptionsFlow()


class OptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        current = {**self.config_entry.data, **self.config_entry.options}
        errors = {}
        if user_input is not None:
            errors, data = _validate(user_input)
            # Keep the model identity stable for an existing entry.
            if data[CONF_MODEL] != normalize_model(current.get(CONF_MODEL, DEFAULT_MODEL)):
                errors[CONF_MODEL] = "model_change"
            if not errors:
                return self.async_create_entry(title="", data=data)
        return self.async_show_form(
            step_id="init", data_schema=_schema(user_input or current), errors=errors)
