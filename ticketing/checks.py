"""System checks for the ticketing plugin."""

from coldfront_utils.attribute.checks import attribute_type_warnings
from coldfront_utils.util.hpc_access import REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME
from django.core import checks

from coldfront.core.resource.models import ResourceAttributeType


@checks.register(checks.Tags.database)
def check_requires_hpc_account_type(app_configs, databases=None, **kwargs):
    """W001: no resource attribute type, or more than one, is named
    coldfront_utils.util.hpc_access.REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME, so no project counts as having
    storage that needs an HPC account, and no added member is told to request one. Migration 0007 makes it.
    A database check, so `migrate` and `check --database` run it."""
    return attribute_type_warnings(
        ResourceAttributeType,
        [REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME],
        databases=databases,
        check_id="ticketing.W001",
        consequence="no added project member is told to request an HPC account",
    )
