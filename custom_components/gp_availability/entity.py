"""Base entity: one device per watched doctor, under a practice device."""
from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ANY_DOCTOR, DOMAIN
from .coordinator import GpAvailabilityCoordinator


def practice_device_fields(coordinator: GpAvailabilityCoordinator) -> dict[str, Any]:
    """The practice device's fields as a plain dict.

    A plain dict because `device_registry.async_get_or_create` takes them as
    keyword arguments, and unpacking a DeviceInfo with `**` is deprecated since
    Home Assistant 2026.12 (DeviceInfo became a dataclass) and stops working in
    2027.12. A dict unpacks on every version this integration supports.
    """
    entry = coordinator.config_entry
    return {
        "identifiers": {(DOMAIN, entry.entry_id)},
        "name": coordinator.practice_name or entry.title,
        "manufacturer": coordinator.provider.name,
        "model": entry.title,
        "entry_type": DeviceEntryType.SERVICE,
        "configuration_url": coordinator.booking_url,
    }


def practice_device(coordinator: GpAvailabilityCoordinator) -> DeviceInfo:
    return DeviceInfo(**practice_device_fields(coordinator))


class GpAvailabilityWatchEntity(CoordinatorEntity[GpAvailabilityCoordinator]):
    """An entity belonging to one watch (a doctor, or any doctor)."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: GpAvailabilityCoordinator, watch_id: str, key: str) -> None:
        super().__init__(coordinator)
        self.watch_id = watch_id
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{watch_id}_{key}"
        self._attr_translation_key = key
        name = coordinator.watches[watch_id]
        if watch_id == ANY_DOCTOR:
            name = f"Any doctor at {coordinator.practice_name}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry_id}_{watch_id}")},
            name=name,
            manufacturer=coordinator.provider.name,
            model=coordinator.practice_name,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=coordinator.booking_url,
            via_device_id=coordinator.practice_device_id,
        )

    @property
    def watch(self) -> dict | None:
        return (self.coordinator.data or {}).get("watches", {}).get(self.watch_id)
