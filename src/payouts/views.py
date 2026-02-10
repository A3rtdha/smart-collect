from rest_framework import status, viewsets
from rest_framework.response import Response

from payouts.models import PayoutRequest
from payouts.serializers import PayoutRequestSerializer, PayoutRequestStatusUpdateSerializer
from payouts.services import create_payout


class PayoutRequestViewSet(viewsets.ModelViewSet):
    queryset = PayoutRequest.objects.all()
    serializer_class = PayoutRequestSerializer

    def get_serializer_class(self):
        if self.action in {"partial_update", "update"}:
            return PayoutRequestStatusUpdateSerializer
        return PayoutRequestSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payout = create_payout(data=serializer.validated_data)
        output = PayoutRequestSerializer(payout, context=self.get_serializer_context())
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)

