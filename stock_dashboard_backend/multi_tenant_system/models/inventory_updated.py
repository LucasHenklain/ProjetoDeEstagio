from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class InventoryItem(db.Model):
    """Modelo de item de inventário atualizado para multi-tenant"""
    __tablename__ = 'inventory_items'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(10), nullable=False, index=True)
    descricao = db.Column(db.Text, nullable=False)
    unidade = db.Column(db.String(10), nullable=False)
    est_inicial = db.Column(db.Integer)
    est_minimo = db.Column(db.Integer, nullable=False)
    est_atual = db.Column(db.Integer, nullable=False)
    localizacao = db.Column(db.String(100))
    fornecedor = db.Column(db.String(200))
    data_cadastro = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    
    # Campo para multi-tenant
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False)
    
    # Campos adicionais
    valor_unitario = db.Column(db.Numeric(10, 2), default=0.0)
    categoria = db.Column(db.String(50))
    observacoes = db.Column(db.Text)
    
    # Relacionamentos
    movements = db.relationship('StockMovement', backref='item', lazy=True)
    consumption_requests = db.relationship('ConsumptionRequest', backref='item', lazy=True)
    purchase_requests = db.relationship('PurchaseRequest', backref='item', lazy=True)
    alerts = db.relationship('StockAlert', backref='item', lazy=True)
    
    # Índice único por organização
    __table_args__ = (
        db.UniqueConstraint('codigo', 'organization_id', name='uq_codigo_organization'),
        db.Index('idx_inventory_org_codigo', 'organization_id', 'codigo'),
        db.Index('idx_inventory_org_ativo', 'organization_id', 'ativo'),
    )
    
    def __init__(self, codigo, descricao, unidade, organization_id, est_minimo=1, 
                 est_atual=0, est_inicial=None, localizacao=None, fornecedor=None,
                 valor_unitario=0.0, categoria=None, observacoes=None):
        self.codigo = codigo
        self.descricao = descricao
        self.unidade = unidade
        self.organization_id = organization_id
        self.est_minimo = est_minimo
        self.est_atual = est_atual
        self.est_inicial = est_inicial or est_atual
        self.localizacao = localizacao
        self.fornecedor = fornecedor
        self.valor_unitario = valor_unitario
        self.categoria = categoria
        self.observacoes = observacoes
        self.ativo = True
        self.data_cadastro = datetime.utcnow()
    
    def to_dict(self):
        """Converte o objeto para dicionário"""
        return {
            'id': self.id,
            'codigo': self.codigo,
            'descricao': self.descricao,
            'unidade': self.unidade,
            'est_inicial': self.est_inicial,
            'est_minimo': self.est_minimo,
            'est_atual': self.est_atual,
            'localizacao': self.localizacao,
            'fornecedor': self.fornecedor,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None,
            'ativo': self.ativo,
            'organization_id': self.organization_id,
            'organization_name': self.organization.name if self.organization else None,
            'valor_unitario': float(self.valor_unitario) if self.valor_unitario else 0.0,
            'categoria': self.categoria,
            'observacoes': self.observacoes,
            'status_estoque': self.get_stock_status(),
            'valor_total': self.get_total_value(),
            'movimentacoes_recentes': len([m for m in self.movements if m.data_movimento >= datetime.utcnow().replace(day=1)]),
            'tem_alertas': len([a for a in self.alerts if a.ativo]) > 0
        }
    
    def get_stock_status(self):
        """Retorna status do estoque"""
        if self.est_atual <= 0:
            return 'zerado'
        elif self.est_atual <= self.est_minimo:
            return 'critico'
        elif self.est_atual < (self.est_minimo * 1.5):
            return 'baixo'
        else:
            return 'normal'
    
    def get_total_value(self):
        """Retorna valor total do estoque"""
        if self.valor_unitario and self.est_atual:
            return float(self.valor_unitario * self.est_atual)
        return 0.0
    
    def can_consume(self, quantidade):
        """Verifica se é possível consumir a quantidade solicitada"""
        return self.est_atual >= quantidade
    
    def update_stock(self, quantidade, tipo='saida'):
        """Atualiza estoque"""
        if tipo == 'entrada':
            self.est_atual += quantidade
        elif tipo == 'saida':
            if self.est_atual >= quantidade:
                self.est_atual -= quantidade
            else:
                raise ValueError(f"Estoque insuficiente. Disponível: {self.est_atual}, Solicitado: {quantidade}")
        
        db.session.commit()
    
    def needs_restock(self):
        """Verifica se item precisa de reabastecimento"""
        return self.est_atual <= self.est_minimo
    
    def get_consumption_trend(self, days=30):
        """Calcula tendência de consumo dos últimos N dias"""
        from datetime import timedelta
        from sqlalchemy import func
        
        date_limit = datetime.utcnow() - timedelta(days=days)
        
        total_consumed = db.session.query(
            func.sum(StockMovement.quantidade)
        ).filter(
            StockMovement.item_id == self.id,
            StockMovement.tipo == 'saida',
            StockMovement.data_movimento >= date_limit
        ).scalar() or 0
        
        return total_consumed / days if days > 0 else 0
    
    def estimate_days_until_empty(self):
        """Estima quantos dias até o estoque zerar"""
        daily_consumption = self.get_consumption_trend()
        if daily_consumption > 0:
            return int(self.est_atual / daily_consumption)
        return None
    
    @staticmethod
    def get_by_codigo(codigo, organization_id):
        """Busca item por código dentro da organização"""
        return InventoryItem.query.filter_by(
            codigo=codigo, 
            organization_id=organization_id,
            ativo=True
        ).first()
    
    @staticmethod
    def get_low_stock_items(organization_id):
        """Retorna itens com estoque baixo da organização"""
        return InventoryItem.query.filter(
            InventoryItem.organization_id == organization_id,
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= InventoryItem.est_minimo
        ).all()
    
    @staticmethod
    def get_zero_stock_items(organization_id):
        """Retorna itens com estoque zerado da organização"""
        return InventoryItem.query.filter(
            InventoryItem.organization_id == organization_id,
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= 0
        ).all()
    
    @staticmethod
    def search_items(organization_id, search_term, filters=None):
        """Busca itens por termo e filtros"""
        query = InventoryItem.query.filter(
            InventoryItem.organization_id == organization_id,
            InventoryItem.ativo == True
        )
        
        if search_term:
            search_pattern = f"%{search_term}%"
            query = query.filter(
                (InventoryItem.codigo.like(search_pattern)) |
                (InventoryItem.descricao.like(search_pattern)) |
                (InventoryItem.fornecedor.like(search_pattern))
            )
        
        if filters:
            if filters.get('localizacao'):
                query = query.filter(InventoryItem.localizacao.like(f"%{filters['localizacao']}%"))
            
            if filters.get('categoria'):
                query = query.filter(InventoryItem.categoria == filters['categoria'])
            
            if filters.get('fornecedor'):
                query = query.filter(InventoryItem.fornecedor.like(f"%{filters['fornecedor']}%"))
            
            if filters.get('status_estoque'):
                status = filters['status_estoque']
                if status == 'zerado':
                    query = query.filter(InventoryItem.est_atual <= 0)
                elif status == 'critico':
                    query = query.filter(InventoryItem.est_atual <= InventoryItem.est_minimo)
                elif status == 'baixo':
                    query = query.filter(
                        (InventoryItem.est_atual > 0) &
                        (InventoryItem.est_atual < InventoryItem.est_minimo * 1.5)
                    )
        
        return query
    
    @staticmethod
    def get_categories(organization_id):
        """Retorna categorias únicas da organização"""
        categories = db.session.query(InventoryItem.categoria).filter(
            InventoryItem.organization_id == organization_id,
            InventoryItem.ativo == True,
            InventoryItem.categoria.isnot(None)
        ).distinct().all()
        
        return [cat[0] for cat in categories if cat[0]]
    
    @staticmethod
    def get_locations(organization_id):
        """Retorna localizações únicas da organização"""
        locations = db.session.query(InventoryItem.localizacao).filter(
            InventoryItem.organization_id == organization_id,
            InventoryItem.ativo == True,
            InventoryItem.localizacao.isnot(None)
        ).distinct().all()
        
        return [loc[0] for loc in locations if loc[0]]
    
    @staticmethod
    def get_suppliers(organization_id):
        """Retorna fornecedores únicos da organização"""
        suppliers = db.session.query(InventoryItem.fornecedor).filter(
            InventoryItem.organization_id == organization_id,
            InventoryItem.ativo == True,
            InventoryItem.fornecedor.isnot(None)
        ).distinct().all()
        
        return [sup[0] for sup in suppliers if sup[0]]
    
    def __repr__(self):
        return f'<InventoryItem {self.codigo}: {self.descricao[:50]}... (Org: {self.organization_id})>'


# Importar StockMovement aqui para evitar import circular
from models.movement import StockMovement

