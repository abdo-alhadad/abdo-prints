"""One row per order-lookup attempt, so the page can be throttled."""

from django.db import models


class LookupAttempt(models.Model):
    """A single try at the order lookup, counted against a browser, an IP or an order.

    The count lives in the database rather than in memory so the limit holds
    across the site's web workers and survives a reload.
    """

    class Kind(models.TextChoices):
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    key = models.CharField(max_length=200, db_index=True)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["key", "created_at"], name="lookup_key_time")]

    def __str__(self):
        return f"{self.key} — {self.kind}"
