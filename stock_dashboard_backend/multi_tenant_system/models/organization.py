from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Organization(db.Model):
    """Modelo para organizações no sistema multi-tenant"""
    __tablename__ = 'organizations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    settings = db.Column(db.JSON)
    domain = db.Column(db.String(100), index=True)
    
    # Relacionamentos
    users = db.relationship('User', backref='organization', lazy=True)
    inventory_items = db.relationship('InventoryItem', backref='organization', lazy=True)
    stock_movements = db.relationship('StockMovement', backref='organization', lazy=True)
    consumption_requests = db.relationship('ConsumptionRequest', backref='organization', lazy=True)
    purchase_requests = db.relationship('PurchaseRequest', backref='organization', lazy=True)
    stock_alerts = db.relationship('StockAlert', backref='organization', lazy=True)
    notifications = db.relationship('Notification', backref='organization', lazy=True)
    
    def __init__(self, name, display_name, description=None, domain=None, settings=None):
        self.name = name
        self.display_name = display_name
        self.description = description
        self.domain = domain
        self.settings = settings or {}
        self.active = True
        self.created_at = datetime.utcnow()
    
    def to_dict(self):
        """Converte o objeto para dicionário"""
        return {
            'id': self.id,
            'name': self.name,
            'display_name': self.display_name,
            'description': self.description,
            'active': self.active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'domain': self.domain,
            'settings': self.settings,
            'users_count': len(self.users) if self.users else 0,
            'inventory_count': len(self.inventory_items) if self.inventory_items else 0
        }
    
    def get_setting(self, key, default=None):
        """Obtém uma configuração específica da organização"""
        if not self.settings:
            return default
        return self.settings.get(key, default)
    
    def set_setting(self, key, value):
        """Define uma configuração específica da organização"""
        if not self.settings:
            self.settings = {}
        self.settings[key] = value
        db.session.commit()
    
    def is_user_member(self, user_email):
        """Verifica se um usuário pertence a esta organização"""
        if self.domain:
            return user_email.endswith(f'@{self.domain}')
        
        # Verificar se usuário está explicitamente associado
        from models.user import User
        user = User.query.filter_by(email=user_email, organization_id=self.id).first()
        return user is not None
    
    @staticmethod
    def get_by_name(name):
        """Busca organização por nome"""
        return Organization.query.filter_by(name=name, active=True).first()
    
    @staticmethod
    def get_by_domain(domain):
        """Busca organização por domínio"""
        return Organization.query.filter_by(domain=domain, active=True).first()
    
    @staticmethod
    def get_from_email(email):
        """Determina organização baseada no email do usuário"""
        if not email or '@' not in email:
            return None
        
        domain = email.split('@')[1].lower()
        
        # Mapeamento de domínios conhecidos
        domain_mapping = {
            'facilities.com': 'facilities',
            'tambore.com': 'workplace_tambore',
            'workplace.com': 'workplace_tambore'
        }
        
        # Primeiro tenta pelo mapeamento
        org_name = domain_mapping.get(domain)
        if org_name:
            return Organization.get_by_name(org_name)
        
        # Depois tenta buscar diretamente pelo domínio
        org = Organization.get_by_domain(domain)
        if org:
            return org
        
        # Se não encontrar, retorna organização padrão (facilities)
        return Organization.get_by_name('facilities')
    
    def __repr__(self):
        return f'<Organization {self.name}: {self.display_name}>'

