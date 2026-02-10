import time

from celery import shared_task

from payouts.services import process_payout


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 3})
def process_payout_task(self, payout_id: int) -> None:
    # Simulate IO-bound side effects such as checks in payment provider.
    time.sleep(2)
    process_payout(payout_id=payout_id)

