from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from payouts.models import PayoutRequest, PayoutStatus


class PayoutApiTests(APITestCase):
    def test_create_payout_success(self):
        payload = {
            "amount": "1250.50",
            "currency": "usd",
            "recipient_account": "40817810099910004312",
            "recipient_name": "Ivan Petrov",
            "description": "Salary payout",
        }

        response = self.client.post(reverse("payout-list"), payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PayoutRequest.objects.count(), 1)
        payout = PayoutRequest.objects.get()
        self.assertEqual(payout.status, PayoutStatus.CREATED)
        self.assertEqual(payout.currency, "USD")

    @patch("payouts.tasks.process_payout_task.delay")
    def test_create_payout_triggers_celery_task(self, mocked_delay):
        payload = {
            "amount": "500.00",
            "currency": "EUR",
            "recipient_account": "DE89370400440532013000",
            "recipient_name": "Jane Doe",
            "description": "Vendor payment",
        }

        response = self.client.post(reverse("payout-list"), payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        payout_id = response.data["id"]
        mocked_delay.assert_called_once_with(payout_id)

    def test_create_payout_invalid_amount(self):
        payload = {
            "amount": "-1",
            "currency": "USD",
            "recipient_account": "40817810099910004312",
            "recipient_name": "Ivan Petrov",
        }

        response = self.client.post(reverse("payout-list"), payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("amount", response.data)

