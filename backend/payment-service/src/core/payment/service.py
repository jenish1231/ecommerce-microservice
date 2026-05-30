from uuid import uuid4

from ecommerce.payment.v1 import (
    PaymentServiceServicer,
    ProcessPaymentRequest,
    ProcessPaymentResponse,
)
from grpc.aio import ServicerContext


class PaymentService(PaymentServiceServicer):
    async def ProcessPayment(
        self, request: ProcessPaymentRequest, context: ServicerContext
    ) -> ProcessPaymentResponse:
        # Mock implementation — always succeeds
        transaction_id = str(uuid4())
        print(
            f"[payment-service] Processing payment for order={request.order_id} "
            f"user={request.user_id} amount={request.amount} {request.currency} "
            f"→ transaction_id={transaction_id}"
        )
        return ProcessPaymentResponse(
            success=True,
            transaction_id=transaction_id,
            message="Payment processed successfully",
        )
