from django.db import models

from common.models import TimeStampedModel


class Mission(TimeStampedModel):
    cat = models.ForeignKey(
        "cats.Cat",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="missions",
    )
    is_complete = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f"Mission#{self.pk}"


class Target(TimeStampedModel):
    mission = models.ForeignKey(Mission, on_delete=models.CASCADE, related_name="targets")
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=128)
    notes = models.TextField(blank=True)
    is_complete = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["mission", "name"], name="unique_target_name_per_mission"),
        ]

    def __str__(self) -> str:
        return f"Target#{self.pk} {self.name}"

