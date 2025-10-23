from models.user import db
from datetime import datetime

class InventoryItem(db.Model):
    __tablename__ = 'inventory_items'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(10), unique=True, nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    unidade = db.Column(db.String(10), nullable=False)
    est_inicial = db.Column(db.Integer, default=0)
    est_minimo = db.Column(db.Integer, nullable=False, default=0)
    est_atual = db.Column(db.Integer, nullable=False, default=0)
    localizacao = db.Column(db.String(100))
    fornecedor = db.Column(db.String(200))
    data_cadastro = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    
    # Relacionamentos
    stock_movements = db.relationship('StockMovement', backref='item', lazy='dynamic')
    consumption_requests = db.relationship('ConsumptionRequest', backref='item', lazy='dynamic')
    purchase_requests = db.relationship('PurchaseRequest', backref='item', lazy='dynamic')
    stock_alerts = db.relationship('StockAlert', backref='item', lazy='dynamic')
    
    def __repr__(self):
        return f'<InventoryItem {self.codigo}: {self.descricao[:50]}>'
    
    @property
    def is_critical(self):
        """Verifica se o item está com estoque crítico (zerado)"""
        return self.est_atual <= 0
    
    @property
    def is_low_stock(self):
        """Verifica se o item está com estoque baixo"""
        return 0 < self.est_atual < self.est_minimo
    
    @property
    def alert_level(self):
        """Retorna o nível de alerta do item"""
        if self.est_atual <= 0:
            return 'zerado'
        elif self.est_atual < self.est_minimo:
            return 'baixo'
        else:
            return 'normal'
    
    def update_stock(self, quantidade, tipo='saida'):
        """Atualiza o estoque do item"""
        if tipo == 'entrada':
            self.est_atual += quantidade
        elif tipo == 'saida':
            self.est_atual = max(0, self.est_atual - quantidade)
        
        db.session.commit()
    
    def to_dict(self):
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
            'is_critical': self.is_critical,
            'is_low_stock': self.is_low_stock,
            'alert_level': self.alert_level
        }

