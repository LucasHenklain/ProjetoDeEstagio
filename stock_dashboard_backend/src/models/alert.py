from ..models.user import db
from datetime import datetime

class StockAlert(db.Model):
    __tablename__ = 'stock_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('inventory_items.id'), nullable=False)
    tipo = db.Column(db.Enum('baixo', 'critico', 'zerado', name='alert_types'), nullable=False)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    notificado = db.Column(db.Boolean, nullable=False, default=False)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False)

    def __repr__(self):
        return f'<StockAlert {self.tipo}: Item {self.item_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'item_id': self.item_id,
            'item_codigo': self.item.codigo if self.item else None,
            'item_descricao': self.item.descricao if self.item else None,
            'item_localizacao': self.item.localizacao if self.item else None,
            'est_atual': self.item.est_atual if self.item else None,
            'est_minimo': self.item.est_minimo if self.item else None,
            'tipo': self.tipo,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'ativo': self.ativo,
            'notificado': self.notificado
        }

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    tipo = db.Column(db.Enum('info', 'warning', 'error', 'success', name='notification_types'), nullable=False, default='info')
    lida = db.Column(db.Boolean, nullable=False, default=False)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False)

    def __repr__(self):
        return f'<Notification {self.titulo}: User {self.usuario_id}>'
    
    def mark_as_read(self):
        """Marca a notificação como lida"""
        self.lida = True
        db.session.commit()
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario_id': self.usuario_id,
            'titulo': self.titulo,
            'mensagem': self.mensagem,
            'tipo': self.tipo,
            'lida': self.lida,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }
    
    @staticmethod
    def create_stock_alert_notification(usuario_id, item, alert_type):
        """Cria uma notificação para alerta de estoque"""
        titles = {
            'zerado': f'Estoque Zerado - {item.codigo}',
            'critico': f'Estoque Crítico - {item.codigo}',
            'baixo': f'Estoque Baixo - {item.codigo}'
        }
        
        messages = {
            'zerado': f'O item {item.codigo} - {item.descricao} está com estoque zerado. Localização: {item.localizacao}',
            'critico': f'O item {item.codigo} - {item.descricao} está com estoque crítico ({item.est_atual} unidades). Localização: {item.localizacao}',
            'baixo': f'O item {item.codigo} - {item.descricao} está com estoque baixo ({item.est_atual}/{item.est_minimo} unidades). Localização: {item.localizacao}'
        }
        
        notification = Notification(
            usuario_id=usuario_id,
            titulo=titles.get(alert_type, 'Alerta de Estoque'),
            mensagem=messages.get(alert_type, f'Alerta para o item {item.codigo}'),
            tipo='warning' if alert_type == 'baixo' else 'error'
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return notification
    
    @staticmethod
    def create_consumption_notification(usuario_id, request, action):
        """Cria uma notificação para requisição de consumo"""
        titles = {
            'created': 'Nova Requisição de Consumo',
            'approved': 'Requisição Aprovada',
            'rejected': 'Requisição Rejeitada'
        }
        
        messages = {
            'created': f'Nova requisição de consumo criada para {request.item.codigo} - {request.quantidade} unidades',
            'approved': f'Sua requisição de consumo para {request.item.codigo} foi aprovada',
            'rejected': f'Sua requisição de consumo para {request.item.codigo} foi rejeitada'
        }
        
        notification = Notification(
            usuario_id=usuario_id,
            titulo=titles.get(action, 'Notificação de Consumo'),
            mensagem=messages.get(action, f'Atualização na requisição {request.id}'),
            tipo='success' if action == 'approved' else 'info' if action == 'created' else 'warning'
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return notification
