from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class PayoutStatus(models.TextChoices):
    CREATED = "created", "Created"
    PROCESSING = "processing", "Processing"
    SUCCEEDED = "succeeded", "Succeeded"
    FAILED = "failed", "Failed"
    CANCELED = "canceled", "Canceled"


class PayoutRequest(models.Model):
    amount = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    currency = models.CharField(max_length=3)
    recipient_account = models.CharField(max_length=64)
    recipient_name = models.CharField(max_length=255)
    status = models.CharField(
        max_length=16,
        choices=PayoutStatus.choices,
        default=PayoutStatus.CREATED,
    )
    description = models.TextField(blank=True)
    failure_reason = models.TextField(blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(
                check=models.Q(amount__gt=0),
                name="payout_amount_gt_zero",
            )
        ]

    def __str__(self) -> str:
        return f"PayoutRequest(id={self.pk}, amount={self.amount}, currency={self.currency})"

    @staticmethod
    def can_transition(current: str, target: str) -> bool:
        allowed = {
            PayoutStatus.CREATED: {PayoutStatus.PROCESSING, PayoutStatus.CANCELED},
            PayoutStatus.PROCESSING: {
                PayoutStatus.SUCCEEDED,
                PayoutStatus.FAILED,
                PayoutStatus.CANCELED,
            },
            PayoutStatus.SUCCEEDED: set(),
            PayoutStatus.FAILED: set(),
            PayoutStatus.CANCELED: set(),
        }
        return target in allowed.get(current, set())

