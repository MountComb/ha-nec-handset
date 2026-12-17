"""Select a receiver without requiring an emitter."""

import probatio

from homeassistant.components.infrared import async_get_receivers
from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from . import DOMAIN


class HandsetFlow(ConfigFlow, domain=DOMAIN):
    """Configure one handset mapping per receiver."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        receivers = async_get_receivers(self.hass)
        if not receivers:
            return self.async_abort(reason="no_receiver")
        if user_input is not None and user_input["receiver"] in receivers:
            receiver = user_input["receiver"]
            await self.async_set_unique_id(receiver)
            self._abort_if_unique_id_configured()
            title = "NEC " + receiver.split(".", 1)[1].replace("_", " ")
            return self.async_create_entry(title=title, data=user_input)
        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema({
                probatio.Required("receiver"): EntitySelector(
                    EntitySelectorConfig(domain="infrared", include_entities=receivers)
                )
            }),
        )
