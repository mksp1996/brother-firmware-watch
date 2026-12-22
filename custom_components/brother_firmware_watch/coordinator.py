"""Get firmware metadata without scraping the Brother support website."""

from datetime import timedelta
import asyncio
import logging

import aiohttp
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import (
    CONF_INSTALLED_VERSION, CONF_MODEL, CONF_SPEC, DEFAULT_MODEL,
    DEFAULT_SPEC, UPDATE_API,
)
from .protocol import (
    MAX_RESPONSE, ProtocolError, build_request, firmware_version,
    normalize_model, parse_response,
)

_LOGGER = logging.getLogger(__name__)


class BrotherFirmwareCoordinator(DataUpdateCoordinator):
    """Keep availability and actual firmware versions separate."""

    def __init__(self, hass, entry):
        self.entry = entry
        settings = {**entry.data, **entry.options}
        self.model = normalize_model(settings.get(CONF_MODEL, DEFAULT_MODEL))
        self.spec = settings.get(CONF_SPEC, DEFAULT_SPEC).strip().upper()
        self.manual_version = firmware_version(settings.get(CONF_INSTALLED_VERSION))
        super().__init__(
            hass, _LOGGER, name=f"Brother {self.model} firmware",
            update_interval=timedelta(hours=24),
        )

    def _installed_version(self):
        if self.manual_version:
            return self.manual_version, "manual"
        # Only trust the existing native Brother integration. Its device registry
        # entry includes sw_version, model_id/name and Brother identifiers.
        candidates = []
        for device in dr.async_get(self.hass).devices:
            if not any(identifier and identifier[0] == "brother" for identifier in device.identifiers):
                continue
            names = (device.model, getattr(device, "model_id", None), device.name)
            if not any(normalize_model(name) == self.model for name in names if name):
                continue
            candidates.append(device)
        if len(candidates) == 1:
            version = firmware_version(candidates[0].sw_version)
            if version:
                return version, "brother_device_registry"
        return None, "unknown"

    async def _async_update_data(self):
        installed, source = self._installed_version()
        data = {
            "installed_version": installed,
            "latest_version": None,
            "installed_source": source,
            "status": "error",
            "checked_at": dt_util.utcnow().isoformat(),
            "error": None,
        }
        try:
            request = build_request(self.model, self.spec, installed)
            session = async_get_clientsession(self.hass)
            async with session.post(
                UPDATE_API, data=request,
                headers={"Content-Type": "text/xml; charset=utf-8", "Accept": "text/xml",
                         "User-Agent": "BrotherFirmwareWatch/0.3.0"},
                timeout=aiohttp.ClientTimeout(total=25),
                allow_redirects=False,
            ) as response:
                if response.status != 200:
                    raise ProtocolError(f"HTTP {response.status} vom Brother-Firmware-Dienst")
                body = bytearray()
                async for chunk in response.content.iter_chunked(8192):
                    body.extend(chunk)
                    if len(body) > MAX_RESPONSE:
                        raise ProtocolError("Brother returned an oversized response")
            result = parse_response(bytes(body), installed)
        except (aiohttp.ClientError, asyncio.TimeoutError, ProtocolError) as err:
            # Intentional: don't raise ConfigEntryNotReady forever if Brother
            # is unavailable. The diagnostic remains readable and the update
            # entity cannot give a false 'up to date' report.
            data["error"] = str(err) or type(err).__name__
            _LOGGER.debug("Firmware check failed: %s", data["error"])
            return data
        data.update(
            latest_version=result.latest,
            status=result.status,
        )
        return data
