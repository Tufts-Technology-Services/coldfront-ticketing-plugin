import importlib

from django.apps import AppConfig

from coldfront.core.utils.common import import_from_settings

TICKETING_ENABLE_SIGNALS = import_from_settings("TICKETING_ENABLE_SIGNALS", False)


class TicketingConfig(AppConfig):
    name = "ticketing"

    def ready(self):
        from . import checks  # noqa: F401 -- registers them

        if TICKETING_ENABLE_SIGNALS:
            importlib.import_module("ticketing.signals")
