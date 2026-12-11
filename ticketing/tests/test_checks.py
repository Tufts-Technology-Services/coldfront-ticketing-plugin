import importlib

import pytest
from coldfront_utils.util.hpc_access import REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME
from django.apps import apps as global_apps

from coldfront.core.resource.models import AttributeType, ResourceAttributeType

from ticketing import checks as ticketing_checks

migration = importlib.import_module("ticketing.migrations.0007_create_requires_hpc_account_type")

pytestmark = pytest.mark.django_db


def test_the_type_exists_after_migrating():
    """The test database is built from the migrations, as a deployment's is; the migration's name is the
    one coldfront-utils reads."""
    assert ResourceAttributeType.objects.get(name=REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME).attribute_type.name == "Yes/No"


def test_a_missing_type_is_created():
    ResourceAttributeType.objects.filter(name=REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME).delete()

    migration.create_requires_hpc_account_type(global_apps, None)

    assert ResourceAttributeType.objects.get(name=REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME).attribute_type.name == "Yes/No"


def test_an_existing_type_is_left_as_it_is():
    """A deployment may have made it by hand first."""
    ResourceAttributeType.objects.filter(name=REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME).delete()
    existing = ResourceAttributeType.objects.create(
        name=REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME, attribute_type=AttributeType.objects.get_or_create(name="Text")[0]
    )

    migration.create_requires_hpc_account_type(global_apps, None)

    existing.refresh_from_db()
    assert existing.attribute_type.name == "Text"
    assert ResourceAttributeType.objects.filter(name=REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME).count() == 1


def test_no_warning_while_the_type_exists():
    assert ticketing_checks.check_requires_hpc_account_type(None, databases=["default"]) == []


@pytest.mark.parametrize("copies", [0, 2])
def test_no_type_or_two_is_a_warning(copies):
    existing = ResourceAttributeType.objects.get(name=REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME)
    if copies == 0:
        existing.delete()
    else:
        ResourceAttributeType.objects.create(
            name=REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME, attribute_type=existing.attribute_type
        )

    [warning] = ticketing_checks.check_requires_hpc_account_type(None, databases=["default"])

    assert warning.id == "ticketing.W001" and REQUIRES_HPC_ACCOUNT_ATTRIBUTE_NAME in warning.msg
