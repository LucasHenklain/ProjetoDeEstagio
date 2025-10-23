from urllib import request

from flask import Flask, jsonify, g
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
import logging
from datetime import datetime
# Usar import absoluto no pacote src
from src.models import db

# Importar configuração do banco centralizada
from src.config import get_database_uri

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Inicializar Flask
app = Flask(__name__)

# Configurações
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
# Usar a URI centralizada (possível sobrescrita por variável de ambiente STOCK_DB_PATH)
app.config['SQLALCHEMY_DATABASE_URI'] = get_database_uri()
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configurar CORS para multi-tenant
CORS(app, 
     origins=['http://localhost:3000', 'http://localhost:5173', 'https://*.vercel.app'],
     allow_headers=['Content-Type', 'Authorization', 'X-Organization', 'X-User-Email'],
     expose_headers=['X-Total-Count', 'X-Organization'],
     supports_credentials=True)

# Inicializar banco de dados
db.init_app(app)

# Importar modelos (ordem importante para evitar import circular)
from src.models.organization import Organization
from src.models.user import User
from src.models.inventory import InventoryItem
from src.models.movement import StockMovement, ConsumptionRequest
from src.models.purchase import PurchaseRequest
from src.models.alert import StockAlert, Notification

# Importar middleware
from src.middleware.tenant_middleware import TenantMiddleware

# Middleware global para adicionar headers de organização
@app.before_request
def before_request():
    """Middleware executado antes de cada requisição"""
    # Adicionar timestamp da requisição
    g.request_start_time = datetime.utcnow()

@app.after_request
def after_request(response):
    """Middleware executado após cada requisição"""
    # Adicionar headers de segurança
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Adicionar informações de organização se disponível
    if hasattr(g, 'current_organization'):
        response.headers['X-Organization'] = g.current_organization.name
        response.headers['X-Organization-Display'] = g.current_organization.display_name
    
    # Log de performance
    if hasattr(g, 'request_start_time'):
        duration = (datetime.utcnow() - g.request_start_time).total_seconds()
        if duration > 2:  # Log requisições lentas
            logger.warning(f"Slow request: {request.method} {request.path} took {duration:.2f}s")
    
    return response

# Importar e registrar blueprints
from src.routes.auth import auth_bp
from src.routes.inventory import inventory_bp

# Registrar blueprints com prefixos
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(inventory_bp, url_prefix='/api/inventory')

# Importar outras rotas existentes (adaptadas para multi-tenant)
try:
    from src.routes.dashboard import dashboard_bp
    from src.routes.movement import movement_bp
    from src.routes.consumption import consumption_bp
    from src.routes.purchase import purchase_bp
    from src.routes.notification import notification_bp
    from src.routes.report import report_bp
    from src.routes.alert import alert_bp
    from src.routes.user import user_bp

    # Registrar blueprints existentes
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(movement_bp, url_prefix='/api/movements')
    app.register_blueprint(consumption_bp, url_prefix='/api/consumption')
    app.register_blueprint(purchase_bp, url_prefix='/api/purchase')
    app.register_blueprint(notification_bp, url_prefix='/api/notifications')
    app.register_blueprint(report_bp, url_prefix='/api/reports')
    app.register_blueprint(alert_bp, url_prefix='/api/alerts')
    app.register_blueprint(user_bp, url_prefix='/api/users')
    
except ImportError as e:
    logger.warning(f"Some blueprints not imported: {e}")

# Rotas de sistema
@app.route('/')
def index():
    """Página inicial da API"""
    return jsonify({
        'message': 'Stock Management API - Multi-Tenant',
        'version': '2.0.0',
        'features': [
            'Multi-tenant support',
            'Organization-based data isolation',
            'Role-based access control',
            'MSAL authentication',
            'Real-time inventory tracking'
        ],
        'endpoints': {
            'auth': '/api/auth',
            'inventory': '/api/inventory',
            'dashboard': '/api/dashboard',
            'movements': '/api/movements',
            'consumption': '/api/consumption',
            'purchase': '/api/purchase',
            'notifications': '/api/notifications',
            'reports': '/api/reports',
            'alerts': '/api/alerts',
            'users': '/api/users'
        }
    })

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    try:
        # Verificar conexão com banco
        db.session.execute('SELECT 1')
        
        # Verificar organizações
        org_count = Organization.query.filter_by(active=True).count()
        
        # Verificar usuários
        user_count = User.query.filter_by(ativo=True).count()
        
        # Verificar itens de inventário
        item_count = InventoryItem.query.filter_by(ativo=True).count()
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database': 'connected',
            'statistics': {
                'active_organizations': org_count,
                'active_users': user_count,
                'inventory_items': item_count
            }
        })
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'timestamp': datetime.utcnow().isoformat(),
            'error': str(e)
        }), 500

@app.route('/api/organizations')
def list_organizations():
    """Listar organizações ativas (endpoint público para seleção)"""
    try:
        organizations = Organization.query.filter_by(active=True).all()
        
        return jsonify({
            'organizations': [
                {
                    'id': org.id,
                    'name': org.name,
                    'display_name': org.display_name,
                    'description': org.description
                }
                for org in organizations
            ]
        })
        
    except Exception as e:
        logger.error(f"Error listing organizations: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/stats')
def system_stats():
    """Estatísticas gerais do sistema (apenas para super admin)"""
    try:
        # Verificar se é super admin (simplificado para este endpoint)
        auth_header = request.headers.get('Authorization')
        if auth_header:
            try:
                import jwt
                token = auth_header.split(' ')[1]
                payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
                
                user = User.query.get(payload['user_id'])
                if not user or user.role != 'super_admin':
                    return jsonify({'error': 'Acesso negado'}), 403
                    
            except:
                return jsonify({'error': 'Token inválido'}), 401
        else:
            return jsonify({'error': 'Autenticação necessária'}), 401
        
        # Estatísticas por organização
        org_stats = []
        organizations = Organization.query.filter_by(active=True).all()
        
        for org in organizations:
            stats = {
                'organization': {
                    'id': org.id,
                    'name': org.name,
                    'display_name': org.display_name
                },
                'users': User.query.filter_by(organization_id=org.id, ativo=True).count(),
                'inventory_items': InventoryItem.query.filter_by(organization_id=org.id, ativo=True).count(),
                'movements_today': StockMovement.query.filter(
                    StockMovement.organization_id == org.id,
                    StockMovement.data_movimento >= datetime.utcnow().date()
                ).count(),
                'active_alerts': StockAlert.query.filter_by(organization_id=org.id, ativo=True).count()
            }
            org_stats.append(stats)
        
        return jsonify({
            'system_stats': {
                'total_organizations': len(organizations),
                'total_users': User.query.filter_by(ativo=True).count(),
                'total_inventory_items': InventoryItem.query.filter_by(ativo=True).count(),
                'total_movements_today': StockMovement.query.filter(
                    StockMovement.data_movimento >= datetime.utcnow().date()
                ).count()
            },
            'organization_stats': org_stats
        })
        
    except Exception as e:
        logger.error(f"Error getting system stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Tratamento de erros
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint não encontrado'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Erro interno do servidor'}), 500

@app.errorhandler(403)
def forbidden(error):
    return jsonify({'error': 'Acesso negado'}), 403

@app.errorhandler(401)
def unauthorized(error):
    return jsonify({'error': 'Não autorizado'}), 401

# Inicialização do banco de dados
def init_db():
    """Inicializar banco de dados"""
    try:
        with app.app_context():
            # Criar todas as tabelas
            db.create_all()
            
            # Verificar se organizações existem
            if Organization.query.count() == 0:
                logger.info("Creating default organizations...")
                
                # Criar organizações padrão
                facilities = Organization(
                    name='facilities',
                    display_name='Facilities Team',
                    description='Equipe de Facilities - Dados originais do sistema',
                    domain='facilities.com'
                )
                
                tambore = Organization(
                    name='workplace_tambore',
                    display_name='Workplace Tambore',
                    description='Equipe Workplace Tambore',
                    domain='tambore.com'
                )
                
                db.session.add(facilities)
                db.session.add(tambore)
                db.session.commit()
                
                logger.info("Default organizations created")
            
            logger.info("Database initialized successfully")
            
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        raise

if __name__ == '__main__':
    # Inicializar banco de dados
    init_db()
    
    # Configurações de desenvolvimento
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.environ.get('PORT', 5001))
    host = os.environ.get('HOST', '0.0.0.0')
    
    logger.info(f"Starting Stock Management API - Multi-Tenant")
    logger.info(f"Debug mode: {debug_mode}")
    logger.info(f"Host: {host}:{port}")
    
    # Iniciar servidor
    app.run(
        host=host,
        port=port,
        debug=debug_mode,
        threaded=True
    )
