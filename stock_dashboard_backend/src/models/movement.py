from ..models.user import db
from datetime import datetime

class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('inventory_items.id'), nullable=False)
    tipo = db.Column(db.Enum('entrada', 'saida', name='movement_types'), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False)
    data_movimento = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    chamado = db.Column(db.String(50))
    ordem_servico = db.Column(db.String(50))
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False)
    observacao = db.Column(db.Text)
    aprovado = db.Column(db.Boolean, nullable=False, default=False)
    data_aprovacao = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<StockMovement {self.tipo}: {self.quantidade} - Item {self.item_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'item_id': self.item_id,
            'item_codigo': self.item.codigo if self.item else None,
            'item_descricao': self.item.descricao if self.item else None,
            'tipo': self.tipo,
            'quantidade': self.quantidade,
            'data_movimento': self.data_movimento.isoformat() if self.data_movimento else None,
            'chamado': self.chamado,
            'ordem_servico': self.ordem_servico,
            'usuario_id': self.usuario_id,
            'usuario_nome': self.usuario.nome_completo if self.usuario else None,
            'observacao': self.observacao,
            'aprovado': self.aprovado,
            'data_aprovacao': self.data_aprovacao.isoformat() if self.data_aprovacao else None
        }

class ConsumptionRequest(db.Model):
    __tablename__ = 'consumption_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('inventory_items.id'), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False)
    chamado = db.Column(db.String(50))
    ordem_servico = db.Column(db.String(50))
    solicitante_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False)
    data_requisicao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    status = db.Column(db.Enum('pending', 'approved', 'rejected', name='request_status'), nullable=False, default='pending')
    urgente = db.Column(db.Boolean, nullable=False, default=False)
    observacao = db.Column(db.Text)
    aprovado_por = db.Column(db.Integer, db.ForeignKey('users.id'))
    data_aprovacao = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<ConsumptionRequest {self.id}: {self.quantidade} - Item {self.item_id}>'
    
    def approve(self, aprovador_id):
        """Aprova a requisição de consumo"""
        self.status = 'approved'
        self.aprovado_por = aprovador_id
        self.data_aprovacao = datetime.utcnow()
        
        # Criar movimentação de saída
        movement = StockMovement(
            item_id=self.item_id,
            tipo='saida',
            quantidade=self.quantidade,
            chamado=self.chamado,
            ordem_servico=self.ordem_servico,
            usuario_id=aprovador_id,
            observacao=f'Aprovação da requisição {self.id}',
            aprovado=True,
            data_aprovacao=datetime.utcnow()
        )
        
        db.session.add(movement)
        
        # Atualizar estoque
        self.item.update_stock(self.quantidade, 'saida')
        
        db.session.commit()
    
    def reject(self, aprovador_id):
        """Rejeita a requisição de consumo"""
        self.status = 'rejected'
        self.aprovado_por = aprovador_id
        self.data_aprovacao = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self):
        return {
            'id': self.id,
            'item_id': self.item_id,
            'item_codigo': self.item.codigo if self.item else None,
            'item_descricao': self.item.descricao if self.item else None,
            'quantidade': self.quantidade,
            'chamado': self.chamado,
            'ordem_servico': self.ordem_servico,
            'solicitante_id': self.solicitante_id,
            'solicitante_nome': self.solicitante.nome_completo if self.solicitante else None,
            'data_requisicao': self.data_requisicao.isoformat() if self.data_requisicao else None,
            'status': self.status,
            'urgente': self.urgente,
            'observacao': self.observacao,
            'aprovado_por': self.aprovado_por,
            'aprovador_nome': self.aprovador.nome_completo if self.aprovador else None,
            'data_aprovacao': self.data_aprovacao.isoformat() if self.data_aprovacao else None
        }
