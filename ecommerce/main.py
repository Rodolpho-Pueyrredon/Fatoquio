import os
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="E-commerce", version="1.0.0")
GATEWAY_URL = os.getenv("GATEWAY_URL", "http://127.0.0.1:8001")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "segredo-da-demonstracao")
PRODUCT = {"name": "Fone Bluetooth", "price": 129.90}
orders: dict[str, dict] = {}


class CheckoutResponse(BaseModel):
    order_id: str
    status: Literal["PENDING"]


class PaymentWebhook(BaseModel):
    order_id: str = Field(examples=["uuid-do-pedido"])
    status: Literal["PAID", "FAILED"]
    transaction_id: str


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def storefront() -> str:
    return """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Loja Fictícia</title><style>body{font-family:system-ui,sans-serif;background:#f4f7fb;margin:0;color:#172033}.card{max-width:520px;margin:10vh auto;padding:32px;background:#fff;border-radius:16px;box-shadow:0 10px 30px #17203318}h1{margin-top:0}.price{font-size:2rem;font-weight:700;color:#0d7a52}button{background:#2563eb;color:#fff;border:0;border-radius:8px;padding:13px 18px;font-size:1rem;cursor:pointer}button:disabled{background:#94a3b8}.status{margin-top:22px;padding:14px;border-radius:8px;background:#eef2ff;display:none}.status.ok{background:#dcfce7;color:#166534}.status.error{background:#fee2e2;color:#991b1b}</style></head><body><main class="card"><p>Loja Fictícia</p><h1>Fone Bluetooth</h1><p>Produto demonstrativo para o fluxo de pagamento.</p><p class="price">R$ 129,90</p><button id="pay">Pagar agora</button><div id="status" class="status" role="status"></div></main><script>const button=document.querySelector('#pay'),status=document.querySelector('#status');const show=(text,type='')=>{status.textContent=text;status.className='status '+type;status.style.display='block'};button.onclick=async()=>{button.disabled=true;show('Enviando pagamento ao gateway...');try{const response=await fetch('/api/checkout',{method:'POST'});if(!response.ok)throw new Error();const order=await response.json();show('Pagamento em processamento. Aguardando webhook...');const timer=setInterval(async()=>{const r=await fetch('/api/orders/'+order.order_id);const current=await r.json();if(current.status==='PAID'){clearInterval(timer);show('Pagamento aprovado! Pedido '+current.id.slice(0,8)+' confirmado.','ok')}if(current.status==='FAILED'){clearInterval(timer);show('Pagamento recusado.','error');button.disabled=false}},700)}catch{show('Não foi possível iniciar o pagamento. Verifique se o gateway está em execução.','error');button.disabled=false}};</script></body></html>"""


@app.post("/api/checkout", response_model=CheckoutResponse, status_code=201)
async def checkout() -> CheckoutResponse:
    order_id = str(uuid4())
    orders[order_id] = {"id": order_id, "status": "PENDING", "created_at": datetime.now(timezone.utc).isoformat()}
    payload = {"order_id": order_id, "amount": PRODUCT["price"], "webhook_url": "http://127.0.0.1:8000/api/webhooks/payment"}
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.post(f"{GATEWAY_URL}/payments", json=payload)
            response.raise_for_status()
    except httpx.HTTPError as error:
        orders[order_id]["status"] = "FAILED"
        raise HTTPException(status_code=502, detail="Gateway de pagamento indisponível") from error
    return CheckoutResponse(order_id=order_id, status="PENDING")


@app.get("/api/orders/{order_id}")
async def get_order(order_id: str) -> dict:
    order = orders.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    return order


@app.post("/api/webhooks/payment", status_code=204)
async def payment_webhook(payload: PaymentWebhook, x_webhook_secret: str | None = Header(default=None)) -> None:
    if x_webhook_secret != WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Token de webhook inválido")
    order = orders.get(payload.order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    order.update({"status": payload.status, "transaction_id": payload.transaction_id, "paid_at": datetime.now(timezone.utc).isoformat()})
