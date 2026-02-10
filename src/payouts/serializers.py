from rest_framework import serializers

from payouts.models import PayoutRequest, PayoutStatus

SUPPORTED_CURRENCIES = {"USD", "EUR", "RUB", "KZT"}


class PayoutRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayoutRequest
        fields = (
            "id",
            "amount",
            "currency",
            "recipient_account",
            "recipient_name",
            "status",
            "description",
            "failure_reason",
            "processed_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "failure_reason", "processed_at", "created_at", "updated_at")

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_currency(self, value: str) -> str:
        normalized = value.upper()
        if normalized not in SUPPORTED_CURRENCIES:
            raise serializers.ValidationError("Unsupported currency.")
        return normalized

    def validate_recipient_account(self, value: str) -> str:
        value = value.strip()
        if len(value) < 8:
            raise serializers.ValidationError("Recipient account is too short.")
        return value

    def validate_recipient_name(self, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("Recipient name is too short.")
        return value


class PayoutRequestStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayoutRequest
        fields = ("status", "description")

    def validate_status(self, value: str) -> str:
        if value not in PayoutStatus.values:
            raise serializers.ValidationError("Invalid payout status.")
        return value

    def validate(self, attrs):
        instance: PayoutRequest = self.instance
        target_status = attrs.get("status")
        if target_status and not instance.can_transition(instance.status, target_status):
            raise serializers.ValidationError(
                {"status": f"Transition from '{instance.status}' to '{target_status}' is forbidden."}
            )
        return attrs

