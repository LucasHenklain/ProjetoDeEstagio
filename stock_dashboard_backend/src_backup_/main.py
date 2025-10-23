import os
import sys

# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from models.user import db
from models.inventory import InventoryItem
from models.movement import StockMovement, ConsumptionRequest
from models.purchase import PurchaseRequest
from models.alert import StockAlert, Notification

# Import blueprints
from routes.user import user_bp
from routes.inventory import inventory_bp
from routes.movement import movement_bp
from routes.consumption import consumption_bp
from routes.purchase import purchase_bp
from routes.dashboard import dashboard_bp
from routes.notification import notification_bp
from routes.auth import auth_bp
from routes.alert import alert_bp
from routes.report import report_bp

# Importar get_database_uri centralizado
from src.config import get_database_uri

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Enable CORS for all routes
CORS(app, origins="*")

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(user_bp, url_prefix='/api/users')
app.register_blueprint(inventory_bp, url_prefix='/api/inventory')
app.register_blueprint(movement_bp, url_prefix='/api/movements')
app.register_blueprint(consumption_bp, url_prefix='/api/consumption-requests')
app.register_blueprint(purchase_bp, url_prefix='/api/purchase-requests')
app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
app.register_blueprint(notification_bp, url_prefix='/api/notifications')
app.register_blueprint(alert_bp, url_prefix='/api/alerts')
app.register_blueprint(report_bp, url_prefix='/api/reports')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = get_database_uri()
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/')
def serve_index():
    """Servir página inicial"""
    static_folder_path = app.static_folder
    if static_folder_path is None:
        return "Static folder not configured", 404

    index_path = os.path.join(static_folder_path, 'index.html')
    if os.path.exists(index_path):
        return send_from_directory(static_folder_path, 'index.html')
    else:
        return "index.html not found", 404


@app.route('/<path:path>')
def serve_static(path):
    """Servir arquivos estáticos (não intercepta /api)"""
    # Não interceptar rotas da API
    if path.startswith('api/'):
        return "API endpoint not found", 404

    static_folder_path = app.static_folder
    if static_folder_path is None:
        return "Static folder not configured", 404

    if os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        # Para SPAs, retornar index.html para rotas não encontradas
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)