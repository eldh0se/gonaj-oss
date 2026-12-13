"""Prune telemetry rows older than the retention window (default 180 days)."""
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.core.models import MetricDay


class Command(BaseCommand):
    help = "Delete MetricDay rows older than N days (minimum 180)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=180,
            help="Retention window in days (minimum 180).",
        )

    def handle(self, *args, **options):
        days = options["days"]
        if days < 180:
            raise CommandError("Retention minimum is 180 days.")
        cutoff = timezone.localdate() - timedelta(days=days)
        deleted, _ = MetricDay.objects.filter(date__lt=cutoff).delete()
        self.stdout.write(f"pruned {deleted} row(s) older than {cutoff}")
