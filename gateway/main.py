import asyncio
import os
from uuid import uuid4

import httpx
from fastapi import BackgroundTasks, FastAPI
from pydantic import AnyHttpUrl, BaseModel, Field

app = FastAPI(title="Gateway de Pagamento", version="1.0.0")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "segredo-da-demonstracao")


class PaymentRequest(BaseModel):
    order_id: str
    amount: float = Field(gt=0)
    webhook_url: AnyHttpUrl


class PaymentAccepted(BaseModel):
    transaction_id: str
    status: str


async def notify_store(payment: PaymentRequest, transaction_id: str) -> None:
    """Imita o processamento externo e a chamada assíncrona do provedor."""
    await asyncio.sleep(2)
    async with httpx.AsyncClient(timeout=5) as client:
        await client.post(str(payment.webhook_url), json={"order_id": payment.order_id, "status": "PAID", "transaction_id": transaction_id}, headers={"X-Webhook-Secret": WEBHOOK_SECRET})


@app.post("/payments", response_model=PaymentAccepted, status_code=202)
async def create_payment(payment: PaymentRequest, background_tasks: BackgroundTasks) -> PaymentAccepted:
    transaction_id = f"txn_{uuid4().hex[:12]}"
    background_tasks.add_task(notify_store, payment, transaction_id)
    return PaymentAccepted(transaction_id=transaction_id, status="PROCESSING")
