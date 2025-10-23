# Backend - Dashboard de Controle de Estoque

Sistema backend completo para controle de estoque interno, desenvolvido em Python com Flask.

## Características Principais

- **Dashboard em Tempo Real**: Estatísticas e métricas atualizadas
- **Controle de Inventário**: Gestão completa de itens e estoque
- **Sistema de Movimentações**: Registro de entradas e saídas com chamados/OS
- **Requisições de Consumo**: Solicitações com aprovação e controle de urgência
- **Requisições de Compra**: Gestão de RCs com fornecedores e valores
- **Alertas Automáticos**: Notificações para estoque baixo/crítico
- **Relatórios Avançados**: Análises e previsões de estoque
- **Sistema de Notificações**: Comunicação interna entre usuários
- **Autenticação e Autorização**: Controle de acesso por perfis

## Tecnologias Utilizadas

- **Python 3.11**
- **Flask** - Framework web
- **SQLAlchemy** - ORM para banco de dados
- **SQLite** - Banco de dados
- **Flask-CORS** - Suporte a CORS
- **Werkzeug** - Utilitários web
- **Pandas** - Processamento de dados
- **OpenPyXL** - Leitura de planilhas Excel

## Estrutura do Projeto

```
stock_dashboard_backend/
├── src/
│   ├── models/          # Modelos de dados
│   │   ├── user.py      # Usuários e configuração do DB
│   │   ├── inventory.py # Itens de inventário
│   │   ├── movement.py  # Movimentações e requisições
│   │   ├── purchase.py  # Requisições de compra
│   │   └── alert.py     # Alertas e notificações
│   ├── routes/          # Rotas da API
│   │   ├── auth.py      # Autenticação
│   │   ├── inventory.py # Inventário
│   │   ├── movement.py  # Movimentações
│   │   ├── consumption.py # Requisições de consumo
│   │   ├── purchase.py  # Requisições de compra
│   │   ├── dashboard.py # Dashboard
│   │   ├── notification.py # Notificações
│   │   ├── alert.py     # Alertas
│   │   └── report.py    # Relatórios
│   ├── services/        # Serviços de negócio
│   │   ├── alert_service.py # Serviço de alertas
│   │   └── report_service.py # Serviço de relatórios
│   └── main.py          # Aplicação principal
├── database/            # Banco de dados SQLite
├── venv/               # Ambiente virtual Python
├── populate_database.py # Script para popular o DB
├── requirements.txt    # Dependências Python
├── API_DOCUMENTATION.md # Documentação das APIs
└── README.md           # Este arquivo
```

## Instalação e Configuração

### 1. Clonar o Projeto
```bash
git clone <repository-url>
cd stock_dashboard_backend
```

### 2. Criar Ambiente Virtual
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

### 3. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 4. Popular o Banco de Dados
```bash
python populate_database.py
```

### 5. Executar o Servidor
```bash
python src/main.py
```

O servidor estará disponível em: `http://localhost:5001`

## Usuários Padrão

Após executar o script de população, os seguintes usuários estarão disponíveis:

- **Admin**: `admin` / `admin123`
- **Gestor**: `gestor` / `gestor123`
- **Usuário**: `usuario` / `user123`

## APIs Disponíveis

### Principais Endpoints

- **Autenticação**: `/api/auth/*`
- **Inventário**: `/api/inventory/*`
- **Movimentações**: `/api/movements/*`
- **Requisições de Consumo**: `/api/consumption-requests/*`
- **Requisições de Compra**: `/api/purchase-requests/*`
- **Dashboard**: `/api/dashboard/*`
- **Notificações**: `/api/notifications/*`
- **Alertas**: `/api/alerts/*`
- **Relatórios**: `/api/reports/*`

Consulte o arquivo `API_DOCUMENTATION.md` para documentação completa.

## Dados de Exemplo

O sistema é populado com:
- **1.101 itens** de inventário (baseados na planilha EstoqueFacilities.xlsx)
- **Movimentações** de exemplo
- **Requisições** de consumo e compra
- **Alertas** automáticos para itens com estoque baixo
- **Notificações** de sistema

## Funcionalidades Especiais

### Sistema de Alertas Automáticos
- Detecção automática de estoque baixo/crítico
- Criação automática de requisições de compra
- Notificações para gestores
- Manutenção diária de alertas

### Relatórios Avançados
- Relatório de inventário com estatísticas
- Análise de movimentações por período
- Relatório de consumo com métricas
- Previsão de estoque baseada em histórico
- Exportação de dados

### Dashboard em Tempo Real
- Estatísticas gerais do sistema
- Alertas ativos
- Movimentações recentes
- Itens mais utilizados
- Tendências de movimentação
- Previsões de estoque

## Testes

Execute o script de testes para validar todas as APIs:

```bash
python test_backend_apis.py
```

## Configuração de Produção

Para ambiente de produção:

1. Altere a configuração do banco de dados
2. Configure variáveis de ambiente para secrets
3. Use um servidor WSGI (Gunicorn, uWSGI)
4. Configure HTTPS
5. Implemente logs estruturados

## Integração com Frontend

O backend foi desenvolvido para integrar com o frontend React fornecido. Principais pontos de integração:

- **CORS habilitado** para todas as origens
- **APIs REST** seguindo padrões
- **Estrutura de dados** compatível com os tipos TypeScript
- **Paginação** e filtros nas listagens
- **Tratamento de erros** padronizado

## Suporte e Manutenção

### Logs
Os logs da aplicação são exibidos no console durante a execução.

### Backup
O banco de dados SQLite está localizado em `src/database/app.db`.

### Monitoramento
Use as APIs de dashboard e alertas para monitorar o sistema.

## Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## Licença

Este projeto está sob licença MIT. Veja o arquivo LICENSE para detalhes.

