"""Provides mix-ins for common entity logic."""

import dataclasses
from typing import TYPE_CHECKING

import homeassistant.helpers.typing as hass_typing
from homeassistant.helpers.entity import Entity

if TYPE_CHECKING:
    import pyairtouch
    from homeassistant.helpers.device_registry import ChildDeviceInfo, DeviceInfo

    from . import devices


def _get_device_name(
    device_info: DeviceInfo | ChildDeviceInfo | None, default_name: str = "<Unknown>"
) -> str:
    if device_info is None:
        return default_name

    # Backwards Compatibility: <2026.11
    if not dataclasses.is_dataclass(device_info):
        return device_info.get("name", default_name)

    # Backwards Compatibility: <2026.12
    # To be replaced with "from homeassistant.helpers.typing import Undefined" once
    # backwards compatibility is no longer required.
    if not hasattr(hass_typing, "Undefined"):
        Undefined = hass_typing.UNDEFINED  # noqa: N806
    else:
        Undefined = hass_typing.Undefined  # noqa: N806

    if device_info.name is not None and device_info.name is not Undefined:
        return device_info.name
    return default_name


class AirTouchConsoleEntity(Entity):
    """A mix-in class for common AirTouch console entity logic.

    Handles common logic including setting up subsriptions to AirTouch console changes.
    """

    # All entities have to provide a name
    _attr_has_entity_name = True

    # A subscription based entity
    _attr_should_poll = False

    def __init__(
        self,
        airtouch_device: devices.AirTouchDevice,
        airtouch: pyairtouch.AirTouch,
        id_suffix: str = "",
    ) -> None:
        self._airtouch = airtouch

        self._attr_unique_id = airtouch_device.unique_id + id_suffix
        self._attr_device_info = airtouch_device.device_info

    @property
    def available(self) -> bool:  # pyright: ignore[reportIncompatibleVariableOverride]
        return self._airtouch.connected

    async def async_added_to_hass(self) -> None:
        self._airtouch.subscribe(self._async_on_airtouch_update)

    async def async_will_remove_from_hass(self) -> None:
        self._airtouch.unsubscribe(self._async_on_airtouch_update)

    async def _async_on_airtouch_update(self, _: str) -> None:
        self.schedule_update_ha_state()

    def __repr__(self) -> str:
        """Return a basic string representation of the entity."""
        device_name = _get_device_name(self._attr_device_info)
        return f"<{self.__class__.__name__}: {device_name} ({self._attr_unique_id})>"


class AirTouchAcEntity(Entity):
    """A mix-in class for common AC entity logic.

    Handles common logic including setting up subsriptions to AC state changes.
    """

    # All entities have to provide a name
    _attr_has_entity_name = True

    # A subscription based entity
    _attr_should_poll = False

    def __init__(
        self,
        ac_device: devices.AcDevice,
        airtouch: pyairtouch.AirTouch,
        airtouch_ac: pyairtouch.AirConditioner,
        *,
        id_suffix: str = "",
        include_zone_subscription: bool = False,
    ) -> None:
        self._airtouch = airtouch
        self._airtouch_ac = airtouch_ac
        self._include_zone_subscription = include_zone_subscription

        self._attr_unique_id = ac_device.unique_id + id_suffix
        self._attr_device_info = ac_device.device_info

    @property
    def available(self) -> bool:  # pyright: ignore[reportIncompatibleVariableOverride]
        return self._airtouch.connected

    async def async_added_to_hass(self) -> None:
        # Subscribe to AirTouch for changes in connection state
        self._airtouch.subscribe(self._async_on_airtouch_update)

        if self._include_zone_subscription:
            self._airtouch_ac.subscribe(self._async_on_ac_update)
        else:
            self._airtouch_ac.subscribe_ac_state(self._async_on_ac_update)

    async def async_will_remove_from_hass(self) -> None:
        if self._include_zone_subscription:
            self._airtouch_ac.unsubscribe(self._async_on_ac_update)
        else:
            self._airtouch_ac.unsubscribe_ac_state(self._async_on_ac_update)

        self._airtouch.unsubscribe(self._async_on_airtouch_update)

    async def _async_on_airtouch_update(self, _: str) -> None:
        self.schedule_update_ha_state()

    async def _async_on_ac_update(self, _: int) -> None:
        self.schedule_update_ha_state()

    def __repr__(self) -> str:
        """Return a basic string representation of the entity."""
        device_name = _get_device_name(self._attr_device_info)
        return f"<{self.__class__.__name__}: {device_name} ({self._attr_unique_id})>"


class AirTouchZoneEntity(Entity):
    """A mix-in class for common zone entity logic.

    Handles common logic including setting up subsriptions to zone state changes.
    """

    # All entities have to provide a name
    _attr_has_entity_name = True

    # A subscription based entity
    _attr_should_poll = False

    def __init__(
        self,
        zone_device: devices.ZoneDevice,
        airtouch: pyairtouch.AirTouch,
        airtouch_zone: pyairtouch.Zone,
        id_suffix: str = "",
    ) -> None:
        self._airtouch = airtouch
        self._airtouch_zone = airtouch_zone

        self._attr_unique_id = zone_device.unique_id + id_suffix
        self._attr_device_info = zone_device.device_info

    @property
    def available(self) -> bool:  # pyright: ignore[reportIncompatibleVariableOverride]
        return self._airtouch.connected

    async def async_added_to_hass(self) -> None:
        # Subscribe to AirTouch for changes in connection state
        self._airtouch.subscribe(self._async_on_airtouch_update)

        self._airtouch_zone.subscribe(self._async_on_zone_update)

    async def async_will_remove_from_hass(self) -> None:
        self._airtouch_zone.unsubscribe(self._async_on_zone_update)

        self._airtouch.unsubscribe(self._async_on_airtouch_update)

    async def _async_on_airtouch_update(self, _: str) -> None:
        self.schedule_update_ha_state()

    async def _async_on_zone_update(self, _: int) -> None:
        self.schedule_update_ha_state()

    def __repr__(self) -> str:
        """Return a basic string representation of the entity."""
        device_name = _get_device_name(self._attr_device_info)
        return f"<{self.__class__.__name__}: {device_name} ({self._attr_unique_id})>"
