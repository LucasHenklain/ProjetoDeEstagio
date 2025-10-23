# 🚀 GUIA DE IMPLEMENTAÇÃO - SISTEMA MULTI-TENANT

## 📋 VISÃO GERAL

Este guia detalha como aplicar as mudanças do sistema multi-tenant ao projeto existente, garantindo que não haja perda de dados e que a separação por organização funcione corretamente.

## ⚠️ IMPORTANTE - BACKUP

**ANTES DE QUALQUER ALTERAÇÃO, FAÇA BACKUP COMPLETO:**
```bash
# Backup do banco de dados
cp app.db app.db.backup_$(date +%Y%m%d_%H%M%S)

# Backup do código
cp -r src src_backup_$(date +%Y%m%d_%H%M%S)
```

## 🗄️ BANCO DE DADOS - STATUS ATUAL

✅ **Migrações já executadas:**
- Migração 001: Estrutura multi-tenant criada
- Migração 002: Dados Tambore adicionados (1.484 itens)

✅ **Dados preservados:**
- Facilities Team: 1.105 itens originais
- Workplace Tambore: 1.484 novos itens
- Usuários existentes mantidos

## 📁 ARQUIVOS PARA SUBSTITUIR/ADICIONAR

### 1. NOVOS MODELOS (Substituir)

**`src/models/organization.py`**
- Copiar de: `multi_tenant_system/models/organization.py`
- Ação: Criar novo arquivo

**`src/models/user.py`** 
- Copiar de: `multi_tenant_system/models/user_updated.py`
- Ação: Substituir arquivo existente
- ⚠️ Manter imports existentes

**`src/models/inventory.py`**
- Copiar de: `multi_tenant_system/models/inventory_updated.py`
- Ação: Substituir arquivo existente
- ⚠️ Verificar relacionamentos com outras tabelas

### 2. MIDDLEWARE E SERVIÇOS (Adicionar)

**`src/middleware/tenant_middleware.py`**
- Copiar de: `multi_tenant_system/middleware/tenant_middleware.py`
- Ação: Criar novo diretório e arquivo

**`src/services/tenant_service.py`**
- Copiar de: `multi_tenant_system/services/tenant_service.py`
- Ação: Criar novo diretório e arquivo

### 3. ROTAS ATUALIZADAS (Substituir)

**`src/routes/auth.py`**
- Copiar de: `multi_tenant_system/routes/auth_updated.py`
- Ação: Substituir arquivo existente
- ⚠️ Manter configurações MSAL específicas

**`src/routes/inventory.py`**
- Copiar de: `multi_tenant_system/routes/inventory_updated.py`
- Ação: Substituir arquivo existente

### 4. ARQUIVO PRINCIPAL (Substituir)

**`src/main.py`**
- Copiar de: `multi_tenant_system/main_updated.py`
- Ação: Substituir arquivo existente
- ⚠️ Verificar configurações específicas do ambiente

## 🔧 OUTRAS ROTAS A ATUALIZAR

As seguintes rotas precisam ser atualizadas para usar o middleware multi-tenant:

### Dashboard (`src/routes/dashboard.py`)
```python
# Adicionar no topo
from middleware.tenant_middleware import require_organization
from services.tenant_service import TenantService

# Atualizar todas as rotas
@dashboard_bp.route('/stats')
@require_organization
def get_stats():
    stats = TenantService.get_dashboard_stats()
    return jsonify(stats)
```

### Movimentações (`src/routes/movement.py`)
```python
# Adicionar filtros por organização
@movement_bp.route('')
@require_organization
def get_movements():
    movements = TenantService.get_stock_movements(filters, page, per_page)
    return jsonify(movements)
```

### Consumo (`src/routes/consumption.py`)
```python
# Adicionar filtros por organização
@consumption_bp.route('')
@require_organization
def get_consumption_requests():
    requests = TenantService.get_consumption_requests(filters, page, per_page)
    return jsonify(requests)
```

## 🚀 PASSO A PASSO DA IMPLEMENTAÇÃO

### FASE 1: Preparação (5 min)
1. **Parar servidor atual**
   ```bash
   # Matar processos Flask
   pkill -f "python.*main.py"
   ```

2. **Fazer backup completo**
   ```bash
   cp app.db app.db.backup_$(date +%Y%m%d_%H%M%S)
   cp -r src src_backup_$(date +%Y%m%d_%H%M%S)
   ```

### FASE 2: Atualizar Modelos (10 min)
1. **Criar diretório middleware**
   ```bash
   mkdir -p src/middleware
   mkdir -p src/services
   ```

2. **Copiar novos modelos**
   ```bash
   cp multi_tenant_system/models/organization.py src/models/
   cp multi_tenant_system/models/user_updated.py src/models/user.py
   cp multi_tenant_system/models/inventory_updated.py src/models/inventory.py
   ```

3. **Copiar middleware e serviços**
   ```bash
   cp multi_tenant_system/middleware/tenant_middleware.py src/middleware/
   cp multi_tenant_system/services/tenant_service.py src/services/
   ```

### FASE 3: Atualizar Rotas (15 min)
1. **Copiar rotas atualizadas**
   ```bash
   cp multi_tenant_system/routes/auth_updated.py src/routes/auth.py
   cp multi_tenant_system/routes/inventory_updated.py src/routes/inventory.py
   ```

2. **Atualizar arquivo principal**
   ```bash
   cp multi_tenant_system/main_updated.py src/main.py
   ```

### FASE 4: Atualizar Outras Rotas (20 min)
Para cada arquivo em `src/routes/`, adicionar:

```python
# No topo do arquivo
from middleware.tenant_middleware import require_organization, require_permission
from services.tenant_service import TenantService

# Em cada rota que acessa dados
@route_bp.route('/endpoint')
@require_organization  # Adicionar este decorador
def endpoint_function():
    # Usar TenantService para filtrar dados
    data = TenantService.get_filtered_data(...)
    return jsonify(data)
```

### FASE 5: Testar Sistema (10 min)
1. **Iniciar servidor**
   ```bash
   cd src
   python main.py
   ```

2. **Testar endpoints básicos**
   ```bash
   # Verificar saúde do sistema
   curl http://localhost:5001/api/health
   
   # Listar organizações
   curl http://localhost:5001/api/organizations
   
   # Testar login (substitua pelo email real)
   curl -X POST http://localhost:5001/api/auth/msal-login \
     -H "Content-Type: application/json" \
     -d '{"email": "admin@facilities.com", "displayName": "Admin"}'
   ```

## 🔐 USUÁRIOS CRIADOS

### Facilities Team (dados originais preservados)
- Usuários existentes mantidos

### Workplace Tambore (novos usuários)
- **Email:** `admin@tambore.com` | **Senha:** `tambore123` | **Role:** `org_admin`
- **Email:** `gestor@tambore.com` | **Senha:** `tambore123` | **Role:** `manager`
- **Email:** `usuario@tambore.com` | **Senha:** `tambore123` | **Role:** `user`

## 🧪 TESTES DE VALIDAÇÃO

### 1. Teste de Isolamento de Dados
```bash
# Login como usuário Facilities
TOKEN_FACILITIES=$(curl -s -X POST http://localhost:5001/api/auth/msal-login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@facilities.com"}' | jq -r '.token')

# Buscar inventário Facilities
curl -H "Authorization: Bearer $TOKEN_FACILITIES" \
  http://localhost:5001/api/inventory

# Login como usuário Tambore
TOKEN_TAMBORE=$(curl -s -X POST http://localhost:5001/api/auth/msal-login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@tambore.com"}' | jq -r '.token')

# Buscar inventário Tambore
curl -H "Authorization: Bearer $TOKEN_TAMBORE" \
  http://localhost:5001/api/inventory
```

### 2. Teste de Permissões
```bash
# Testar acesso negado entre organizações
curl -H "Authorization: Bearer $TOKEN_FACILITIES" \
  -H "X-Organization: workplace_tambore" \
  http://localhost:5001/api/inventory
```

### 3. Teste de Estatísticas
```bash
# Estatísticas por organização
curl -H "Authorization: Bearer $TOKEN_FACILITIES" \
  http://localhost:5001/api/dashboard/stats

curl -H "Authorization: Bearer $TOKEN_TAMBORE" \
  http://localhost:5001/api/dashboard/stats
```

## 🚨 TROUBLESHOOTING

### Erro: "organization_id não encontrado"
**Solução:** Verificar se as migrações foram executadas
```bash
sqlite3 app.db "PRAGMA table_info(inventory_items);"
# Deve mostrar coluna organization_id
```

### Erro: "Token inválido"
**Solução:** Verificar SECRET_KEY e formato do token
```bash
# Verificar configuração
grep SECRET_KEY src/main.py
```

### Erro: "Usuário não encontrado"
**Solução:** Criar usuário via MSAL login
```bash
curl -X POST http://localhost:5001/api/auth/msal-login \
  -H "Content-Type: application/json" \
  -d '{"email": "seu-email@dominio.com", "displayName": "Seu Nome"}'
```

### Erro: Import não encontrado
**Solução:** Verificar estrutura de diretórios
```bash
# Estrutura esperada
src/
├── models/
│   ├── organization.py
│   ├── user.py
│   └── inventory.py
├── middleware/
│   └── tenant_middleware.py
├── services/
│   └── tenant_service.py
└── routes/
    ├── auth.py
    └── inventory.py
```

## ✅ CHECKLIST DE VALIDAÇÃO

- [ ] Backup do banco criado
- [ ] Backup do código criado
- [ ] Modelos atualizados
- [ ] Middleware implementado
- [ ] Rotas atualizadas
- [ ] Servidor iniciado sem erros
- [ ] Health check funcionando
- [ ] Login MSAL funcionando
- [ ] Dados isolados por organização
- [ ] Permissões funcionando
- [ ] Estatísticas por organização

## 📞 SUPORTE

Em caso de problemas:
1. Verificar logs do servidor
2. Restaurar backup se necessário
3. Verificar estrutura de arquivos
4. Testar endpoints básicos

## 🎯 RESULTADO ESPERADO

Após a implementação:
- ✅ Sistema multi-tenant funcionando
- ✅ Dados isolados por organização
- ✅ Usuários com permissões corretas
- ✅ Zero perda de dados existentes
- ✅ Facilities e Tambore operando independentemente

