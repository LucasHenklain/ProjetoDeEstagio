from flask import Blueprint, jsonify, request, g
from ..models.user import User
from ..models.organization import Organization
from ..middleware.tenant_middleware import require_organization, optional_organization
import jwt
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
@optional_organization
def login():
    """Login de usuário com suporte multi-tenant"""
    try:
        data = request.json
        
        if not data or 'email' not in data:
            return jsonify({'error': 'Email é obrigatório'}), 400
        
        email = data['email'].lower()
        password = data.get('password')
        
        # Buscar usuário
        user = User.get_by_email(email)
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 401
        
        # Verificar se usuário está bloqueado
        if user.is_blocked():
            return jsonify({'error': 'Usuário bloqueado. Tente novamente mais tarde.'}), 401
        
        # Verificar senha (se fornecida)
        if password and not user.check_password(password):
            user.register_login_attempt(success=False)
            return jsonify({'error': 'Senha incorreta'}), 401
        
        # Verificar organização
        organization = user.organization
        if not organization or not organization.active:
            return jsonify({'error': 'Organização inativa'}), 401
        
        # Registrar login bem-sucedido
        user.register_login_attempt(success=True)
        
        # Gerar token JWT
        token_payload = {
            'user_id': user.id,
            'email': user.email,
            'organization_id': organization.id,
            'organization_name': organization.name,
            'role': user.role,
            'exp': datetime.utcnow() + timedelta(hours=8)  # Token válido por 8 horas
        }
        
        from flask import current_app
        token = jwt.encode(token_payload, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        logger.info(f"User logged in: {user.email} (Org: {organization.name})")
        
        return jsonify({
            'token': token,
            'user': user.to_dict(),
            'organization': organization.to_dict(),
            'permissions': user.get_permissions(),
            'expires_at': (datetime.utcnow() + timedelta(hours=8)).isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error during login: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/msal-login', methods=['POST'])
@optional_organization
def msal_login():
    """Login via MSAL (Microsoft Authentication Library)"""
    try:
        data = request.json
        
        if not data or 'email' not in data:
            return jsonify({'error': 'Email é obrigatório'}), 400
        print(data)
        email = data['email'].lower()
        display_name = data.get('displayName', '')
        
        # Determinar organização baseada no email
        organization = Organization.get_from_email(email)
        if not organization:
            return jsonify({'error': 'Organização não encontrada para este email'}), 401
        
        # Buscar ou criar usuário
        user = User.get_by_email(email)
        
        if not user:
            # Criar usuário automaticamente para MSAL
            username = email.split('@')[0]
            user = User(
                username=username,
                email=email,
                organization_id=organization.id,
                nome_completo=display_name or username,
                role='user'  # Role padrão
            )
            
            from ..models.user import db
            db.session.add(user)
            db.session.commit()
            
            logger.info(f"New user created via MSAL: {email} (Org: {organization.name})")
        
        # Verificar se usuário está ativo
        if user.is_blocked():
            return jsonify({'error': 'Usuário bloqueado'}), 401
        
        # Verificar se organização está ativa
        if not organization.active:
            return jsonify({'error': 'Organização inativa'}), 401
        
        # Atualizar informações do usuário se necessário
        if display_name and user.nome_completo != display_name:
            user.nome_completo = display_name
            from ..models.user import db
            db.session.commit()
        
        # Registrar login
        user.register_login_attempt(success=True)
        
        # Gerar token JWT
        token_payload = {
            'user_id': user.id,
            'email': user.email,
            'organization_id': organization.id,
            'organization_name': organization.name,
            'role': user.role,
            'msal_login': True,
            'exp': datetime.utcnow() + timedelta(hours=8)
        }
        
        from flask import current_app
        token = jwt.encode(token_payload, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        logger.info(f"User logged in via MSAL: {user.email} (Org: {organization.name})")
        
        return jsonify({
            'token': token,
            'user': user.to_dict(),
            'organization': organization.to_dict(),
            'permissions': user.get_permissions(),
            'expires_at': (datetime.utcnow() + timedelta(hours=8)).isoformat(),
            'is_new_user': user.data_criacao > datetime.utcnow() - timedelta(minutes=5)
        })
        
    except Exception as e:
        logger.error(f"Error during MSAL login: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/verify-token', methods=['POST'])
@optional_organization
def verify_token():
    """Verificar validade do token JWT"""
    try:
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Token não fornecido'}), 401
        
        token = auth_header.split(' ')[1]
        
        from flask import current_app
        try:
            payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expirado'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Token inválido'}), 401
        
        # Verificar se usuário ainda existe e está ativo
        user = User.query.get(payload['user_id'])
        if not user or user.is_blocked():
            return jsonify({'error': 'Usuário inválido ou bloqueado'}), 401
        
        # Verificar se organização ainda está ativa
        organization = Organization.query.get(payload['organization_id'])
        if not organization or not organization.active:
            return jsonify({'error': 'Organização inativa'}), 401
        
        return jsonify({
            'valid': True,
            'user': user.to_dict(),
            'organization': organization.to_dict(),
            'permissions': user.get_permissions(),
            'expires_at': datetime.fromtimestamp(payload['exp']).isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error verifying token: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/refresh-token', methods=['POST'])
@require_organization
def refresh_token():
    """Renovar token JWT"""
    try:
        # Gerar novo token
        token_payload = {
            'user_id': g.current_user.id,
            'email': g.current_user.email,
            'organization_id': g.current_organization.id,
            'organization_name': g.current_organization.name,
            'role': g.current_user.role,
            'exp': datetime.utcnow() + timedelta(hours=8)
        }
        
        from flask import current_app
        token = jwt.encode(token_payload, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'token': token,
            'expires_at': (datetime.utcnow() + timedelta(hours=8)).isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error refreshing token: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/logout', methods=['POST'])
@require_organization
def logout():
    """Logout do usuário"""
    try:
        logger.info(f"User logged out: {g.current_user.email} (Org: {g.current_organization.name})")
        
        return jsonify({'message': 'Logout realizado com sucesso'})
        
    except Exception as e:
        logger.error(f"Error during logout: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/change-password', methods=['POST'])
@require_organization
def change_password():
    """Alterar senha do usuário"""
    try:
        data = request.json
        
        if not data or 'current_password' not in data or 'new_password' not in data:
            return jsonify({'error': 'Senha atual e nova senha são obrigatórias'}), 400
        
        current_password = data['current_password']
        new_password = data['new_password']
        
        # Verificar senha atual
        if not g.current_user.check_password(current_password):
            return jsonify({'error': 'Senha atual incorreta'}), 400
        
        # Validar nova senha
        if len(new_password) < 6:
            return jsonify({'error': 'Nova senha deve ter pelo menos 6 caracteres'}), 400
        
        # Atualizar senha
        g.current_user.set_password(new_password)
        
        from ..models.user import db
        db.session.commit()
        
        logger.info(f"Password changed for user: {g.current_user.email}")
        
        return jsonify({'message': 'Senha alterada com sucesso'})
        
    except Exception as e:
        from ..models.user import db
        db.session.rollback()
        logger.error(f"Error changing password: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/profile', methods=['GET'])
@require_organization
def get_profile():
    """Obter perfil do usuário atual"""
    try:
        return jsonify({
            'user': g.current_user.to_dict(),
            'organization': g.current_organization.to_dict(),
            'permissions': g.current_user.get_permissions()
        })
        
    except Exception as e:
        logger.error(f"Error getting profile: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/profile', methods=['PUT'])
@require_organization
def update_profile():
    """Atualizar perfil do usuário atual"""
    try:
        data = request.json
        
        # Campos que o usuário pode atualizar
        updatable_fields = ['nome_completo']
        
        for field in updatable_fields:
            if field in data:
                setattr(g.current_user, field, data[field])
        
        from ..models.user import db
        db.session.commit()
        
        logger.info(f"Profile updated for user: {g.current_user.email}")
        
        return jsonify({
            'message': 'Perfil atualizado com sucesso',
            'user': g.current_user.to_dict()
        })
        
    except Exception as e:
        from ..models.user import db
        db.session.rollback()
        logger.error(f"Error updating profile: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/organizations', methods=['GET'])
@require_organization
def get_available_organizations():
    """Obter organizações disponíveis (apenas para super admin)"""
    try:
        if g.current_user.role != 'super_admin':
            return jsonify({'error': 'Acesso negado'}), 403
        
        organizations = Organization.query.filter_by(active=True).all()
        
        return jsonify({
            'organizations': [org.to_dict() for org in organizations]
        })
        
    except Exception as e:
        logger.error(f"Error getting organizations: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

@auth_bp.route('/switch-organization', methods=['POST'])
@require_organization
def switch_organization():
    """Trocar de organização (apenas para super admin)"""
    try:
        if g.current_user.role != 'super_admin':
            return jsonify({'error': 'Acesso negado'}), 403
        
        data = request.json
        if not data or 'organization_id' not in data:
            return jsonify({'error': 'ID da organização é obrigatório'}), 400
        
        organization_id = data['organization_id']
        organization = Organization.query.get(organization_id)
        
        if not organization or not organization.active:
            return jsonify({'error': 'Organização não encontrada ou inativa'}), 404
        
        # Gerar novo token com a nova organização
        token_payload = {
            'user_id': g.current_user.id,
            'email': g.current_user.email,
            'organization_id': organization.id,
            'organization_name': organization.name,
            'role': g.current_user.role,
            'switched_org': True,
            'exp': datetime.utcnow() + timedelta(hours=8)
        }
        
        from flask import current_app
        token = jwt.encode(token_payload, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        logger.info(f"Super admin {g.current_user.email} switched to organization: {organization.name}")
        
        return jsonify({
            'token': token,
            'organization': organization.to_dict(),
            'message': f'Organização alterada para {organization.display_name}',
            'expires_at': (datetime.utcnow() + timedelta(hours=8)).isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error switching organization: {str(e)}")
        return jsonify({'error': 'Erro interno do servidor'}), 500

