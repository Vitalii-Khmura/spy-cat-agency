from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from common.models import TimeStampedModel


class Cat(TimeStampedModel):
    name = models.CharField(max_length=255)
    years_of_experience = models.PositiveIntegerField(validators=[MinValueValidator(0)])
    breed = models.CharField(max_length=255)
    salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(years_of_experience__gte=0),
                name="cat_years_non_negative",
            ),
            models.CheckConstraint(
                check=models.Q(salary__gt=0),
                name="cat_salary_gt_zero",
            ),
        ]

    def __str__(self) -> str:
        return f"Cat#{self.pk} {self.name}"

