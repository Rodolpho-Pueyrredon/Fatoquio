# Fatóquio — demonstração de webhook de pagamento

Projeto acadêmico enxuto para demonstrar uma integração de pagamento assíncrona entre duas APIs REST em **FastAPI**.

## Fluxo demonstrado

1. A pessoa acessa a página da loja em `http://127.0.0.1:8000` e clica em **Pagar agora**.
2. A API da loja cria um pedido com estado `PENDING` e envia uma cobrança ao gateway.
3. O gateway responde imediatamente que recebeu a cobrança.
4. Após uma breve simulação de processamento, o gateway envia um `POST` para o webhook da loja.
5. A loja valida o token do webhook, atualiza o pedido para `PAID` e a página mostra a confirmação.

> Os dados ficam em memória: ao reiniciar a API da loja, os pedidos são apagados. Isso é proposital para manter o escopo didático.

## Pré-requisitos

- Python 3.10 ou mais recente

## Como executar

No PowerShell, na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Abra **dois terminais** com o ambiente virtual ativado.

Terminal 1 — gateway de pagamento:

```powershell
uvicorn gateway.main:app --reload --port 8001
```

Terminal 2 — e-commerce:

```powershell
uvicorn ecommerce.main:app --reload --port 8000
```

Depois, abra `http://127.0.0.1:8000`. O pagamento é aprovado automaticamente em cerca de dois segundos apenas para simular o comportamento assíncrono de um provedor real.

## Endpoints principais

| Serviço | Método | Rota | Finalidade |
| --- | --- | --- | --- |
| Loja | `POST` | `/api/checkout` | Cria pedido e envia cobrança ao gateway |
| Loja | `POST` | `/api/webhooks/payment` | Recebe a confirmação do gateway |
| Loja | `GET` | `/api/orders/{order_id}` | Consulta o status para a interface |
| Gateway | `POST` | `/payments` | Recebe uma cobrança |

Os contratos interativos também ficam disponíveis em `/docs` de cada serviço.
