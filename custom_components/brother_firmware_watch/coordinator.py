from __future__ import annotations

from datetime import date, datetime
import logging
import re

from bs4 import BeautifulSoup
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util
from datetime import timedelta

_LOGGER = logging.getLogger(__name__)


class BrotherFirmwareCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, url, model):
        self.url = url
        self.model = model
        super().__init__(
            hass,
            _LOGGER,
            name=f"Brother {model} firmware",
            update_interval=timedelta(hours=24),
        )

    async def _async_update_data(self):
        session = async_get_clientsession(self.hass)
        try:
            async with session.get(
                self.url,
                timeout=25,
                headers={"User-Agent": "HomeAssistant-BrotherFirmwareWatch/0.2"}
            ) as response:
                response.raise_for_status()
                html = await response.text()
        except Exception as err:
            raise UpdateFailed(f"Brother-Supportseite nicht erreichbar: {err}") from err

        soup = BeautifulSoup(html, "html.parser")
        rows = soup.find_all("tr")
        firmware_rows = []
        for row in rows:
            text = " ".join(row.stripped_strings)
            if re.search(r"firmware", text, re.I) and re.search(r"update", text, re.I):
                firmware_rows.append(text)

        # Brother's download table usually lists a Firmware Update Tool and a release date.
        # Extract the first date in the row and any parenthesized firmware family/version marker.
        candidates = []
        date_patterns = [
            r"\b(\d{1,2}/\d{1,2}/\d{4})\b",
            r"\b(\d{1,2}\.\d{1,2}\.\d{4})\b",
            r"\b(\d{4}-\d{2}-\d{2})\b",
        ]
        for row_text in firmware_rows:
            parsed_date = None
            for pattern in date_patterns:
                match = re.search(pattern, row_text)
                if match:
                    raw = match.group(1)
                    try:
                        if "-" in raw:
                            parsed_date = datetime.strptime(raw, "%Y-%m-%d").date()
                        elif "." in raw:
                            parsed_date = datetime.strptime(raw, "%d.%m.%Y").date()
                        else:
                            # US Brother pages use MM/DD/YYYY
                            parsed_date = datetime.strptime(raw, "%m/%d/%Y").date()
                    except ValueError:
                        parsed_date = None
                    if parsed_date:
                        break
            marker_match = re.search(r"\(([A-Za-z0-9._-]+)\)", row_text)
            marker = marker_match.group(1) if marker_match else None
            candidates.append((parsed_date, marker, row_text))

        if not candidates:
            raise UpdateFailed("Kein Firmware-Eintrag auf der Brother-Seite gefunden. Die Seitenstruktur könnte sich geändert haben.")

        # Prefer the entry with the newest parsed release date.
        candidates.sort(key=lambda item: item[0] or date.min, reverse=True)
        release_date, marker, row_text = candidates[0]
        if not release_date and not marker:
            raise UpdateFailed("Firmware-Eintrag gefunden, aber Datum/Versionskennung konnte nicht gelesen werden.")

        release_iso = release_date.isoformat() if release_date else "unbekannt"
        stamp = f"{release_iso} · {marker or 'Version nicht angegeben'}"
        return {
            "download_stamp": stamp,
            "release_date": release_iso,
            "marker": marker or "unbekannt",
            "row": row_text,
            "checked_at": dt_util.now().isoformat(),
            "url": self.url,
        }
