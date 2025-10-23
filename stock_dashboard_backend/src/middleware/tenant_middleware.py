from functools import wraps
from flask import g, request, jsonify, current_app
import jwt
from datetime import datetime
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TenantMiddleware:
    """Middleware para gerenciar contexto de tenant (organização)"""
    
    @staticmethod
    def decode_token():
        """Decodifica o JWT da requisição e retorna o payload (ou None)."""
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            return payload
        except Exception:
            return None

    @staticmethod
    def get_organization_from_request():
        """Extrai organização da requisição"""
        from ..models.organization import Organization
        
        # 1. Tentar pelo header X-Organization
        org_header = request.headers.get('X-Organization')
        if org_header:
            org = Organization.get_by_name(org_header)
            if org and org.active:
                return org
        
        # 2. Tentar pelo token JWT (se disponível)
        payload = TenantMiddleware.decode_token()
        if payload:
            org_id = payload.get('organization_id')
            if org_id:
                org = Organization.query.get(org_id)
                if org and org.active:
                    return org

        # 3. Tentar pelo email do usuário (MSAL / header)
        user_email = TenantMiddleware.get_current_user_email()
        if user_email:
            org = Organization.get_from_email(user_email)
            if org:
                return org
        
        # 4. Organização padrão (facilities) como fallback
        return Organization.get_by_name('facilities')
    
    @staticmethod
    def get_current_user_email():
        """Extrai email do usuário atual da requisição (prioriza JWT)."""
        # Primeiro, tentar extrair do payload do token
        payload = TenantMiddleware.decode_token()
        if payload:
            email = payload.get('email')
            if email:
                return email.lower()
        # Em seguida, tentar header para compatibilidade (MSAL em alguns flows)
        header_email = request.headers.get('X-User-Email')
        if header_email:
            return header_email.lower()
        return None

    @staticmethod
    def get_current_user():
        """Obtém usuário atual da requisição (prioriza user_id do JWT)."""
        from ..models.user import User
        payload = TenantMiddleware.decode_token()
        if payload and payload.get('user_id'):
            try:
                user = User.query.get(payload.get('user_id'))
                return user
            except Exception:
                pass
        # Fallback por email (compatibilidade)
        user_email = TenantMiddleware.get_current_user_email()
        if user_email:
            return User.get_by_email(user_email)
        return None
    
    @staticmethod
    def user_belongs_to_organization(user_email, organization_id):
        """Verifica se usuário pertence à organização"""
        from ..models.user import User
        
        # Preferir identificar usuário por token
        payload = TenantMiddleware.decode_token()
        if payload and payload.get('user_id'):
            user = User.query.get(payload.get('user_id'))
        else:
            user = User.get_by_email(user_email) if user_email else None

        if not user:
            return False
        
        # Super admin pode acessar qualquer organização
        if user.role == 'super_admin':
            return True
        
        return user.organization_id == organization_id
    
    @staticmethod
    def log_access_attempt(user_email, organization_id, success, endpoint):
        """Registra tentativa de acesso para auditoria"""
        logger.info(f"Access attempt - User: {user_email}, Org: {organization_id}, "
                   f"Success: {success}, Endpoint: {endpoint}, IP: {request.remote_addr}")

def require_organization(f):
    """Decorador para exigir contexto de organização"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Obter organização da requisição
            organization = TenantMiddleware.get_organization_from_request()
            
            if not organization:
                logger.warning(f"Organization not found for request to {request.endpoint}")
                return jsonify({
                    'error': 'Organization not found',
                    'message': 'Unable to determine organization context'
                }), 403
            
            # Obter usuário atual (pode vir do token ou do header)
            payload = TenantMiddleware.decode_token()
            current_user = TenantMiddleware.get_current_user()
            user_email = None
            if payload:
                user_email = payload.get('email')
            if not user_email and current_user:
                user_email = current_user.email
            if not user_email:
                # Se não houver contexto de usuário, exigir autenticação
                logger.warning(f"User email not found for request to {request.endpoint}")
                return jsonify({
                    'error': 'Authentication required',
                    'message': 'User not authenticated'
                }), 401
            
            # Verificar se usuário pertence à organização
            if not TenantMiddleware.user_belongs_to_organization(user_email, organization.id):
                TenantMiddleware.log_access_attempt(
                    user_email, organization.id, False, request.endpoint
                )
                return jsonify({
                    'error': 'Access denied',
                    'message': f'User does not belong to organization {organization.display_name}'
                }), 403
            
            # Verificar se usuário está ativo
            if current_user and current_user.is_blocked():
                return jsonify({
                    'error': 'Account blocked',
                    'message': 'User account is blocked or inactive'
                }), 403
            
            # Definir contexto global
            g.current_organization_id = organization.id
            g.current_organization = organization
            g.current_user_email = user_email
            g.current_user = current_user
            
            # Log de acesso bem-sucedido
            TenantMiddleware.log_access_attempt(
                user_email, organization.id, True, request.endpoint
            )
            
            return f(*args, **kwargs)
            
        except Exception as e:
            logger.error(f"Error in tenant middleware: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': 'Error processing organization context'
            }), 500
    
    return decorated_function

def require_permission(permission):
    """Decorador para exigir permissão específica"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Verificar se contexto de organização foi definido
            if not hasattr(g, 'current_user') or not g.current_user:
                return jsonify({
                    'error': 'Authentication required',
                    'message': 'User context not found'
                }), 401
            
            # Verificar permissão
            if not g.current_user.has_permission(permission):
                logger.warning(f"Permission denied - User: {g.current_user.email}, "
                             f"Permission: {permission}, Endpoint: {request.endpoint}")
                return jsonify({
                    'error': 'Permission denied',
                    'message': f'User does not have permission: {permission}'
                }), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def require_role(required_roles):
    """Decorador para exigir role específico"""
    if isinstance(required_roles, str):
        required_roles = [required_roles]
    
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Verificar se contexto de usuário foi definido
            if not hasattr(g, 'current_user') or not g.current_user:
                return jsonify({
                    'error': 'Authentication required',
                    'message': 'User context not found'
                }), 401
            
            # Verificar role
            if g.current_user.role not in required_roles:
                logger.warning(f"Role denied - User: {g.current_user.email}, "
                             f"Role: {g.current_user.role}, Required: {required_roles}, "
                             f"Endpoint: {request.endpoint}")
                return jsonify({
                    'error': 'Access denied',
                    'message': f'User role {g.current_user.role} not authorized'
                }), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def optional_organization(f):
    """Decorador para contexto opcional de organização (para endpoints públicos)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Tentar obter organização, mas não falhar se não encontrar
            organization = TenantMiddleware.get_organization_from_request()
            payload = TenantMiddleware.decode_token()
            user_email = TenantMiddleware.get_current_user_email()
            current_user = TenantMiddleware.get_current_user()
            
            # Definir contexto se disponível
            if organization:
                g.current_organization_id = organization.id
                g.current_organization = organization
            
            if user_email:
                g.current_user_email = user_email
            
            if current_user:
                g.current_user = current_user
            
            return f(*args, **kwargs)
            
        except Exception as e:
            logger.error(f"Error in optional organization middleware: {str(e)}")
            # Continuar mesmo com erro
            return f(*args, **kwargs)
    
    return decorated_function

class TenantContext:
    """Classe para gerenciar contexto de tenant em operações"""
    
    @staticmethod
    def get_current_organization_id():
        """Obtém ID da organização atual"""
        return getattr(g, 'current_organization_id', None)
    
    @staticmethod
    def get_current_organization():
        """Obtém organização atual"""
        return getattr(g, 'current_organization', None)
    
    @staticmethod
    def get_current_user():
        """Obtém usuário atual"""
        return getattr(g, 'current_user', None)
    
    @staticmethod
    def is_super_admin():
        """Verifica se usuário atual é super admin"""
        user = TenantContext.get_current_user()
        return user and user.role == 'super_admin'
    
    @staticmethod
    def can_access_organization(organization_id):
        """Verifica se usuário pode acessar organização específica"""
        if TenantContext.is_super_admin():
            return True
        
        current_org_id = TenantContext.get_current_organization_id()
        return current_org_id == organization_id
