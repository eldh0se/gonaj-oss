"""Additive inbound-license acceptance fields (legal-licensing-attribution).

New reports store the accepted notice version plus a server timestamp.
Rows predating the notice are backfilled to ``pre-notice`` with no
timestamp so reuse-grant compliance counts stay post-release only.
"""

from django.db import migrations, models


def _backfill_pre_notice(apps, schema_editor):
    report = apps.get_model("feedback", "FeedbackReport")
    report.objects.all().update(
        license_version="pre-notice", license_accepted_at=None
    )


class Migration(migrations.Migration):
    dependencies = [
        ("feedback", "0003_alter_feedbackreport_status"),
    ]

    operations = [
        migrations.AddField(
            model_name="feedbackreport",
            name="license_version",
            field=models.CharField(
                default="gonaj-inbound-1.0", max_length=32
            ),
        ),
        migrations.AddField(
            model_name="feedbackreport",
            name="license_accepted_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(
            _backfill_pre_notice, reverse_code=migrations.RunPython.noop
        ),
    ]
