"""Create the Yes/No resource attribute type that says a resource's users need an HPC account.

The added-user notice tells someone without an HPC account how to request one only when the project has
storage that needs one (coldfront_utils.util.hpc_access.project_requires_hpc_account), which is said by
this type set to Yes on those resources. A type that already exists under the name is left as it is.

The name is written out rather than imported, so a later rename in coldfront-utils doesn't change what
this migration did; check ticketing.W001 warns if the two part ways.
"""

from django.db import migrations

REQUIRES_HPC_ACCOUNT = "requires_hpc_account"


def create_requires_hpc_account_type(apps, schema_editor):
    ResourceAttributeType = apps.get_model("resource", "ResourceAttributeType")
    ResourceValueType = apps.get_model("resource", "AttributeType")

    # filter rather than get: a hand-made duplicate must not stop the migration
    if ResourceAttributeType.objects.filter(name=REQUIRES_HPC_ACCOUNT).exists():
        return
    ResourceAttributeType.objects.create(
        name=REQUIRES_HPC_ACCOUNT,
        attribute_type=ResourceValueType.objects.get_or_create(name="Yes/No")[0],
    )
    print(f"  created resource attribute type {REQUIRES_HPC_ACCOUNT}")


class Migration(migrations.Migration):
    dependencies = [
        ("ticketing", "0006_filedticket_project_user_added_kind"),
        ("resource", "0003_alter_historicalresource_options_and_more"),
    ]

    operations = [
        # not reversed: resources may be set by then, and deleting the type deletes their values
        migrations.RunPython(create_requires_hpc_account_type, migrations.RunPython.noop),
    ]
