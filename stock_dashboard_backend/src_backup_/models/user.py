from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    nome_completo = db.Column(db.String(200))
    role = db.Column(db.Enum('admin', 'manager', 'user', name='user_roles'), nullable=False, default='user')
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relacionamentos
    stock_movements = db.relationship('StockMovement', foreign_keys='StockMovement.usuario_id', backref='usuario', lazy='dynamic')
    consumption_requests = db.relationship('ConsumptionRequest', foreign_keys='ConsumptionRequest.solicitante_id', backref='solicitante', lazy='dynamic')
    approved_requests = db.relationship('ConsumptionRequest', foreign_keys='ConsumptionRequest.aprovado_por', backref='aprovador', lazy='dynamic')
    purchase_requests = db.relationship('PurchaseRequest', backref='criador', lazy='dynamic')
    notifications = db.relationship('Notification', backref='usuario', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nome_completo': self.nome_completo,
            'role': self.role,
            'ativo': self.ativo,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None
        }
