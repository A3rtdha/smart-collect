from dataclasses import dataclass
from datetime import datetime, timezone

from django.db import transaction

from payouts.models import PayoutRequest, PayoutStatus


@dataclass(frozen=True)
class ProcessDecision:
    success: bool
    reason: str = ""


def create_payout(*, data: dict) -> PayoutRequest:
    from payouts.tasks import process_payout_task

    with transaction.atomic():
        payout = PayoutRequest.objects.create(**data)
        transaction.on_commit(lambda: process_payout_task.delay(payout.id))
    return payout


def decide_processing_result(payout: PayoutRequest) -> ProcessDecision:
    if payout.amount > 100000:
        return ProcessDecision(success=False, reason="Amount exceeds risk threshold.")
    return ProcessDecision(success=True)


def process_payout(*, payout_id: int) -> None:
    with transaction.atomic():
        payout = PayoutRequest.objects.select_for_update().get(id=payout_id)
        if payout.status in {PayoutStatus.SUCCEEDED, PayoutStatus.FAILED, PayoutStatus.CANCELED}:
            return

        if payout.status == PayoutStatus.CREATED:
            payout.status = PayoutStatus.PROCESSING
            payout.save(update_fields=["status", "updated_at"])

        decision = decide_processing_result(payout)
        payout.processed_at = datetime.now(tz=timezone.utc)
        if decision.success:
            payout.status = PayoutStatus.SUCCEEDED
            payout.failure_reason = ""
        else:
            payout.status = PayoutStatus.FAILED
            payout.failure_reason = decision.reason
        payout.save(update_fields=["status", "failure_reason", "processed_at", "updated_at"])

