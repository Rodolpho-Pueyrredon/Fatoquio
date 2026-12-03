# Diagrama de sequência — Fluxo de pagamento

```mermaid
sequenceDiagram
    autonumber
    actor Cliente
    participant Loja as Loja
    participant Gateway as Gateway de pagamento

    Cliente->>Loja: Solicita pagamento
    activate Loja
    Loja->>Loja: Cria pedido — PENDENTE
    Loja->>Gateway: Envia cobrança
    activate Gateway
    Gateway-->>Loja: Cobrança recebida — PROCESSANDO
    Loja-->>Cliente: Pagamento em processamento
    deactivate Loja

    Note over Loja,Gateway: O gateway processa a cobrança em segundo plano

    Gateway->>Loja: Notifica resultado via webhook
    activate Loja
    Loja->>Loja: Valida notificação<br/>e atualiza pedido — PAGO
    Loja-->>Gateway: Confirma recebimento
    deactivate Loja
    deactivate Gateway

    Cliente->>Loja: Consulta status do pedido
    Loja-->>Cliente: Pagamento confirmado
```

## Gerar o PNG no draw.io

1. Abra [app.diagrams.net](https://app.diagrams.net/).
2. Na barra de ferramentas, selecione **(+) > Mermaid, PlantUML ou SQL**.
3. Cole o código Mermaid acima (sem ` ```mermaid ` e ` ``` `) e clique em **Inserir**.
4. É possível editar o diagrama antes de salvar.
5. Selecione **Partilhar > Exportar... > Exportar PNG**.
