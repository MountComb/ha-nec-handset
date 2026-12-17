"""Expose a single event entity for all handset keys."""

from homeassistant.components.event import EventDeviceClass, EventEntity
from homeassistant.components.infrared import (
    InfraredReceivedSignal,
    InfraredReceiverConsumerEntity,
)
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo

from . import DOMAIN
from .decoder import KEYS, decode
from .keypad import Keypad


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Handset(entry)])


class Handset(InfraredReceiverConsumerEntity, EventEntity):
    """Listen via the native HA infrared receiver subscription."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_device_class = EventDeviceClass.BUTTON
    _attr_event_types = [key for key in KEYS.values() if not key.isdigit()] + ["number"]

    def __init__(self, entry):
        self._infrared_receiver_entity_id = entry.data["receiver"]
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            model="NEC 21-key",
        )

    @callback
    def _handle_signal(self, signal: InfraredReceivedSignal) -> bool:
        key = decode(signal.timings)
        if key is None:
            return False
        self._keypad.press(key)
        return True

    async def async_added_to_hass(self):
        self._keypad = Keypad(self.hass.loop.call_later, self._publish)
        self.async_on_remove(self._keypad.clear)
        await super().async_added_to_hass()

    @callback
    def _async_infrared_availability_changed(self, available: bool) -> None:
        if not available:
            self._keypad.clear()
        super()._async_infrared_availability_changed(available)

    @callback
    def _publish(self, event_type, attributes):
        self._trigger_event(event_type, attributes)
        self.async_write_ha_state()
