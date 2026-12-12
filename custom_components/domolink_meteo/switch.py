"""Switch platform for DomoLink Météo & Pollens."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import async_register_frontend_and_panel
from .const import (
    CONF_SHOW_SIDEBAR_PANEL,
    DEFAULT_SHOW_SIDEBAR_PANEL,
    DOMAIN,
    MANUFACTURER,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up DomoLink Météo switch entities."""
    async_add_entities([DomoLinkMeteoSidebarPanelSwitch(entry)])


class DomoLinkMeteoSidebarPanelSwitch(SwitchEntity):
    """Switch to toggle the DomoLink Météo sidebar panel."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:dock-left"
    _attr_name = "Panneau Barre Latérale"

    def __init__(self, entry: ConfigEntry) -> None:
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_show_sidebar_panel"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer=MANUFACTURER,
            model="Météo & Qualité de l'Air",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def is_on(self) -> bool:
        """Return True if the sidebar panel is enabled."""
        return bool(
            self._entry.options.get(
                CONF_SHOW_SIDEBAR_PANEL,
                self._entry.data.get(CONF_SHOW_SIDEBAR_PANEL, DEFAULT_SHOW_SIDEBAR_PANEL),
            )
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Enable the sidebar panel."""
        await self._async_set_enabled(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Disable the sidebar panel."""
        await self._async_set_enabled(False)

    async def _async_set_enabled(self, enabled: bool) -> None:
        new_options = {**self._entry.options, CONF_SHOW_SIDEBAR_PANEL: enabled}
        self.hass.config_entries.async_update_entry(self._entry, options=new_options)
        await async_register_frontend_and_panel(self.hass, self._entry)
        self.async_write_ha_state()
