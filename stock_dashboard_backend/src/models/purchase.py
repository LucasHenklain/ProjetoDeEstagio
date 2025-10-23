from ..models.user import db
from datetime import datetime

class PurchaseRequest(db.Model):
    __tablename__ = 'purchase_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('inventory_items.id'), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False)
    status = db.Column(db.Enum('open', 'in_progress', 'completed', 'cancelled', name='purchase_status'), nullable=False, default='open')
    data_abertura = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    data_conclusao = db.Column(db.DateTime)
    fornecedor = db.Column(db.String(200))
    valor_estimado = db.Column(db.Numeric(10, 2))
    justificativa = db.Column(db.Text)
    criado_por = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False)

    def __repr__(self):
        return f'<PurchaseRequest {self.id}: {self.quantidade} - Item {self.item_id}>'
    
    def complete(self, quantidade_recebida=None):
        """Marca a RC como concluída e atualiza o estoque"""
        self.status = 'completed'
        self.data_conclusao = datetime.utcnow()
        
        # Se não especificado, usa a quantidade solicitada
        if quantidade_recebida is None:
            quantidade_recebida = self.quantidade
        
        # Criar movimentação de entrada
        from src.models.movement import StockMovement
        movement = StockMovement(
            item_id=self.item_id,
            tipo='entrada',
            quantidade=quantidade_recebida,
            usuario_id=self.criado_por,
            observacao=f'Recebimento da RC {self.id}',
            aprovado=True,
            data_aprovacao=datetime.utcnow()
        )
        
        db.session.add(movement)
        
        # Atualizar estoque
        self.item.update_stock(quantidade_recebida, 'entrada')
        
        db.session.commit()
    
    def cancel(self):
        """Cancela a requisição de compra"""
        self.status = 'cancelled'
        self.data_conclusao = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self):
        return {
            'id': self.id,
            'item_id': self.item_id,
            'item_codigo': self.item.codigo if self.item else None,
            'item_descricao': self.item.descricao if self.item else None,
            'quantidade': self.quantidade,
            'status': self.status,
            'data_abertura': self.data_abertura.isoformat() if self.data_abertura else None,
            'data_conclusao': self.data_conclusao.isoformat() if self.data_conclusao else None,
            'fornecedor': self.fornecedor,
            'valor_estimado': float(self.valor_estimado) if self.valor_estimado else None,
            'justificativa': self.justificativa,
            'criado_por': self.criado_por,
            'criador_nome': self.criador.nome_completo if self.criador else None
        }
