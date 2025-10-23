from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from ..models import db

class User(db.Model):
    """Modelo de usuário atualizado para multi-tenant"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255))
    nome_completo = db.Column(db.String(200))
    role = db.Column(db.String(20), nullable=False, default='user')
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Nova coluna para multi-tenant
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False)
    
    # Campos adicionais para controle
    ultimo_login = db.Column(db.DateTime)
    tentativas_login = db.Column(db.Integer, default=0)
    bloqueado_ate = db.Column(db.DateTime)
    
    def __init__(self, username, email, organization_id, nome_completo=None, role='user', password=None):
        self.username = username
        self.email = email.lower()
        self.organization_id = organization_id
        self.nome_completo = nome_completo or username
        self.role = role
        self.ativo = True
        self.data_criacao = datetime.utcnow()
        self.tentativas_login = 0
        
        if password:
            self.set_password(password)
    
    def set_password(self, password):
        """Define senha criptografada"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica senha"""
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Converte o objeto para dicionário"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nome_completo': self.nome_completo,
            'role': self.role,
            'ativo': self.ativo,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'organization_id': self.organization_id,
            'organization_name': self.organization.name if self.organization else None,
            'organization_display_name': self.organization.display_name if self.organization else None,
            'ultimo_login': self.ultimo_login.isoformat() if self.ultimo_login else None,
            'permissions': self.get_permissions()
        }
    
    def get_permissions(self):
        """Retorna permissões baseadas no role"""
        permissions = {
            'super_admin': {
                'manage_organizations': True,
                'manage_all_users': True,
                'approve_requests': True,
                'create_edit_items': True,
                'view_reports': True,
                'move_stock': True,
                'configure_alerts': True,
                'system_admin': True
            },
            'org_admin': {
                'manage_organizations': False,
                'manage_org_users': True,
                'approve_requests': True,
                'create_edit_items': True,
                'view_reports': True,
                'move_stock': True,
                'configure_alerts': True,
                'system_admin': False
            },
            'manager': {
                'manage_organizations': False,
                'manage_org_users': False,
                'approve_requests': True,
                'create_edit_items': True,
                'view_reports': True,
                'move_stock': True,
                'configure_alerts': True,
                'system_admin': False
            },
            'user': {
                'manage_organizations': False,
                'manage_org_users': False,
                'approve_requests': False,
                'create_edit_items': True,
                'view_reports': False,
                'move_stock': True,
                'configure_alerts': False,
                'system_admin': False
            },
            'viewer': {
                'manage_organizations': False,
                'manage_org_users': False,
                'approve_requests': False,
                'create_edit_items': False,
                'view_reports': False,
                'move_stock': False,
                'configure_alerts': False,
                'system_admin': False
            }
        }
        
        return permissions.get(self.role, permissions['viewer'])
    
    def has_permission(self, permission):
        """Verifica se usuário tem uma permissão específica"""
        permissions = self.get_permissions()
        return permissions.get(permission, False)
    
    def can_access_organization(self, organization_id):
        """Verifica se usuário pode acessar uma organização"""
        if self.role == 'super_admin':
            return True
        return self.organization_id == organization_id
    
    def is_blocked(self):
        """Verifica se usuário está bloqueado"""
        if not self.ativo:
            return True
        
        if self.bloqueado_ate and self.bloqueado_ate > datetime.utcnow():
            return True
        
        return False
    
    def register_login_attempt(self, success=True):
        """Registra tentativa de login"""
        if success:
            self.ultimo_login = datetime.utcnow()
            self.tentativas_login = 0
            self.bloqueado_ate = None
        else:
            self.tentativas_login += 1
            if self.tentativas_login >= 5:
                # Bloquear por 30 minutos após 5 tentativas
                from datetime import timedelta
                self.bloqueado_ate = datetime.utcnow() + timedelta(minutes=30)
        
        db.session.commit()
    
    @staticmethod
    def get_by_email(email):
        """Busca usuário por email"""
        return User.query.filter_by(email=email.lower(), ativo=True).first()
    
    @staticmethod
    def get_by_organization(organization_id):
        """Busca usuários de uma organização"""
        return User.query.filter_by(organization_id=organization_id, ativo=True).all()
    
    @staticmethod
    def create_default_users():
        """Cria usuários padrão para as organizações"""
        # Import absoluto para evitar erros quando o pacote 'src' for importado como módulo
        from src.models.organization import Organization

        # Buscar organizações
        facilities_org = Organization.get_by_name('facilities')
        tambore_org = Organization.get_by_name('workplace_tambore')
        
        if not facilities_org or not tambore_org:
            raise Exception("Organizações não encontradas. Execute a migração primeiro.")
        
        default_users = [
            # Facilities
            {
                'username': 'admin_facilities',
                'email': 'admin@facilities.com',
                'nome_completo': 'Administrador Facilities',
                'role': 'org_admin',
                'organization_id': facilities_org.id,
                'password': 'facilities123'
            },
            {
                'username': 'gestor_facilities',
                'email': 'gestor@facilities.com',
                'nome_completo': 'Gestor Facilities',
                'role': 'manager',
                'organization_id': facilities_org.id,
                'password': 'facilities123'
            },
            {
                'username': 'usuario_facilities',
                'email': 'usuario@facilities.com',
                'nome_completo': 'Usuário Facilities',
                'role': 'user',
                'organization_id': facilities_org.id,
                'password': 'facilities123'
            },
            
            # Tambore
            {
                'username': 'admin_tambore',
                'email': 'admin@tambore.com',
                'nome_completo': 'Administrador Tambore',
                'role': 'org_admin',
                'organization_id': tambore_org.id,
                'password': 'tambore123'
            },
            {
                'username': 'gestor_tambore',
                'email': 'gestor@tambore.com',
                'nome_completo': 'Gestor Tambore',
                'role': 'manager',
                'organization_id': tambore_org.id,
                'password': 'tambore123'
            },
            {
                'username': 'usuario_tambore',
                'email': 'usuario@tambore.com',
                'nome_completo': 'Usuário Tambore',
                'role': 'user',
                'organization_id': tambore_org.id,
                'password': 'tambore123'
            },
            
            # Super Admin
            {
                'username': 'superadmin',
                'email': 'superadmin@sistema.com',
                'nome_completo': 'Super Administrador',
                'role': 'super_admin',
                'organization_id': facilities_org.id,  # Organização padrão
                'password': 'superadmin123'
            }
        ]
        
        created_users = []
        for user_data in default_users:
            # Verificar se usuário já existe
            existing_user = User.get_by_email(user_data['email'])
            if not existing_user:
                user = User(
                    username=user_data['username'],
                    email=user_data['email'],
                    nome_completo=user_data['nome_completo'],
                    role=user_data['role'],
                    organization_id=user_data['organization_id'],
                    password=user_data['password']
                )
                db.session.add(user)
                created_users.append(user)
        
        db.session.commit()
        return created_users
    
    def __repr__(self):
        return f'<User {self.username} ({self.email}) - {self.organization.name if self.organization else "No Org"}>'
