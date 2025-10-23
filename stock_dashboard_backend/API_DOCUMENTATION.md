# Documentação das APIs - Dashboard de Controle de Estoque

## Visão Geral

Este documento descreve todas as APIs REST disponíveis no backend do sistema de controle de estoque.

**Base URL**: `http://localhost:5001/api`

## Autenticação

### POST /auth/register
Registrar novo usuário no sistema.

**Request Body:**
```json
{
  "username": "string",
  "email": "string",
  "password": "string",
  "nome_completo": "string",
  "role": "user|manager|admin"
}
```

### POST /auth/login
Fazer login no sistema.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "message": "Login realizado com sucesso",
  "user": { ... },
  "token": "string"
}
```

### GET /auth/me
Obter dados do usuário atual.

## Inventário

### GET /inventory
Listar itens do inventário com paginação e filtros.

**Query Parameters:**
- `page`: Número da página (padrão: 1)
- `per_page`: Itens por página (padrão: 50)
- `search`: Termo de busca
- `alert_level`: Filtrar por nível de alerta (zerado, baixo, critico)

### GET /inventory/{id}
Obter item específico do inventário.

### POST /inventory
Criar novo item no inventário.

**Request Body:**
```json
{
  "codigo": "string",
  "descricao": "string",
  "unidade": "string",
  "est_inicial": "number",
  "est_minimo": "number",
  "est_atual": "number",
  "localizacao": "string",
  "fornecedor": "string"
}
```

### PUT /inventory/{id}
Atualizar item do inventário.

### DELETE /inventory/{id}
Remover item do inventário (soft delete).

### GET /inventory/alerts
Obter itens com estoque baixo ou crítico.

### GET /inventory/most-used
Obter itens mais utilizados.

### GET /inventory/stats
Obter estatísticas do inventário.

## Movimentações

### GET /movements
Listar movimentações de estoque.

**Query Parameters:**
- `page`: Número da página
- `per_page`: Itens por página
- `item_id`: Filtrar por item
- `tipo`: Filtrar por tipo (entrada, saida)
- `chamado`: Filtrar por chamado
- `ordem_servico`: Filtrar por ordem de serviço

### GET /movements/{id}
Obter movimentação específica.

### POST /movements
Registrar nova movimentação.

**Request Body:**
```json
{
  "item_id": "number",
  "tipo": "entrada|saida",
  "quantidade": "number",
  "chamado": "string",
  "ordem_servico": "string",
  "usuario_id": "number",
  "observacao": "string"
}
```

### GET /movements/recent
Obter movimentações recentes.

### GET /movements/by-chamado/{chamado}
Obter movimentações por número de chamado.

### GET /movements/by-ordem-servico/{ordem_servico}
Obter movimentações por ordem de serviço.

## Requisições de Consumo

### GET /consumption-requests
Listar requisições de consumo.

### GET /consumption-requests/{id}
Obter requisição específica.

### POST /consumption-requests
Criar nova requisição de consumo.

**Request Body:**
```json
{
  "item_id": "number",
  "quantidade": "number",
  "chamado": "string",
  "ordem_servico": "string",
  "solicitante_id": "number",
  "urgente": "boolean",
  "observacao": "string"
}
```

### PUT /consumption-requests/{id}/approve
Aprovar requisição de consumo.

### PUT /consumption-requests/{id}/reject
Rejeitar requisição de consumo.

### GET /consumption-requests/pending
Obter requisições pendentes.

### GET /consumption-requests/urgent
Obter requisições urgentes.

## Requisições de Compra

### GET /purchase-requests
Listar requisições de compra.

### GET /purchase-requests/{id}
Obter requisição específica.

### POST /purchase-requests
Criar nova requisição de compra.

**Request Body:**
```json
{
  "item_id": "number",
  "quantidade": "number",
  "fornecedor": "string",
  "valor_estimado": "number",
  "justificativa": "string",
  "criado_por": "number"
}
```

### PUT /purchase-requests/{id}
Atualizar requisição de compra.

### PUT /purchase-requests/{id}/complete
Marcar requisição como concluída.

### PUT /purchase-requests/{id}/cancel
Cancelar requisição de compra.

### GET /purchase-requests/open
Obter requisições em aberto.

### POST /purchase-requests/auto-generate
Gerar automaticamente RCs para itens com estoque baixo.

### GET /purchase-requests/stats
Obter estatísticas das requisições de compra.

## Dashboard

### GET /dashboard/stats
Obter estatísticas gerais do dashboard.

**Response:**
```json
{
  "inventory": {
    "total_items": "number",
    "critical_items": "number",
    "low_stock_items": "number",
    "total_stock_value": "number"
  },
  "requests": {
    "pending_consumption": "number",
    "urgent_consumption": "number",
    "open_purchase_requests": "number"
  },
  "movements": {
    "monthly_entries": "number",
    "monthly_exits": "number",
    "net_movement": "number"
  }
}
```

### GET /dashboard/alerts
Obter alertas ativos do dashboard.

### GET /dashboard/recent-movements
Obter movimentações recentes.

### GET /dashboard/most-used-items
Obter itens mais utilizados.

**Query Parameters:**
- `limit`: Número de itens (padrão: 10)
- `days`: Período em dias (padrão: 30)

### GET /dashboard/movement-trends
Obter tendências de movimentação.

### GET /dashboard/stock-forecast
Obter previsão de estoque para itens críticos.

## Notificações

### GET /notifications
Obter notificações do usuário.

**Query Parameters:**
- `user_id`: ID do usuário (obrigatório)
- `page`: Número da página
- `per_page`: Itens por página
- `lida`: Filtrar por status de leitura

### GET /notifications/{id}
Obter notificação específica.

### POST /notifications
Criar nova notificação.

### PUT /notifications/{id}/read
Marcar notificação como lida.

### PUT /notifications/mark-all-read
Marcar todas as notificações como lidas.

### GET /notifications/unread-count
Obter contagem de notificações não lidas.

### POST /notifications/send-bulk
Enviar notificação para múltiplos usuários.

### POST /notifications/send-to-managers
Enviar notificação para todos os gestores.

## Alertas

### GET /alerts/summary
Obter resumo dos alertas ativos.

### POST /alerts/check
Verificar e criar alertas necessários.

### POST /alerts/auto-purchase
Criar automaticamente RCs para itens críticos.

### PUT /alerts/deactivate-resolved
Desativar alertas que foram resolvidos.

### POST /alerts/daily-maintenance
Executar manutenção diária dos alertas.

## Relatórios

### GET /reports/inventory
Obter relatório completo do inventário.

### GET /reports/movements
Obter relatório de movimentações.

**Query Parameters:**
- `days`: Período em dias (padrão: 30)

### GET /reports/consumption
Obter relatório de requisições de consumo.

### GET /reports/purchase
Obter relatório de requisições de compra.

### GET /reports/forecast
Obter relatório de previsão de estoque.

### GET /reports/complete
Obter relatório completo do sistema.

### POST /reports/export
Exportar relatório em formato específico.

**Request Body:**
```json
{
  "report_type": "inventory|movements|consumption|purchase|forecast|complete",
  "format": "json|csv|excel",
  "days": "number"
}
```

## Códigos de Status HTTP

- `200 OK`: Requisição bem-sucedida
- `201 Created`: Recurso criado com sucesso
- `400 Bad Request`: Dados inválidos na requisição
- `401 Unauthorized`: Não autorizado
- `404 Not Found`: Recurso não encontrado
- `500 Internal Server Error`: Erro interno do servidor

## Estrutura de Resposta de Erro

```json
{
  "error": "Descrição do erro"
}
```

## Exemplos de Uso

### Obter estatísticas do dashboard
```bash
curl -X GET http://localhost:5001/api/dashboard/stats
```

### Criar nova requisição de consumo
```bash
curl -X POST http://localhost:5001/api/consumption-requests \
  -H "Content-Type: application/json" \
  -d '{
    "item_id": 1,
    "quantidade": 5,
    "chamado": "CHM-2024-001",
    "solicitante_id": 1,
    "urgente": true
  }'
```

### Obter itens com estoque crítico
```bash
curl -X GET "http://localhost:5001/api/inventory?alert_level=zerado"
```

