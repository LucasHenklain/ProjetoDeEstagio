from flask import Blueprint, request, jsonify
from ..services.alert_service import AlertService
from ..models.alert import StockAlert

alert_bp = Blueprint('alert', __name__)

@alert_bp.route('/check', methods=['POST'])
def check_alerts():
    """Verificar e criar alertas necessários"""
    try:
        alerts_created = AlertService.check_and_create_alerts()
        
        return jsonify({
            'message': f'{alerts_created} alertas criados',
            'alerts_created': alerts_created
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alert_bp.route('/auto-purchase', methods=['POST'])
def auto_create_purchase_requests():
    """Criar automaticamente RCs para itens críticos"""
    try:
        created_requests = AlertService.auto_create_purchase_requests()
        
        return jsonify({
            'message': f'{len(created_requests)} requisições criadas automaticamente',
            'requests': [req.to_dict() for req in created_requests]
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alert_bp.route('/deactivate-resolved', methods=['PUT'])
def deactivate_resolved_alerts():
    """Desativar alertas que foram resolvidos"""
    try:
        deactivated = AlertService.deactivate_resolved_alerts()
        
        return jsonify({
            'message': f'{deactivated} alertas desativados',
            'deactivated_count': deactivated
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alert_bp.route('/summary', methods=['GET'])
def get_alert_summary():
    """Obter resumo dos alertas ativos"""
    try:
        summary = AlertService.get_alert_summary()
        
        return jsonify(summary), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alert_bp.route('/daily-maintenance', methods=['POST'])
def run_daily_maintenance():
    """Executar manutenção diária dos alertas"""
    try:
        result = AlertService.run_daily_maintenance()
        
        return jsonify({
            'message': 'Manutenção diária executada com sucesso',
            'result': result
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alert_bp.route('', methods=['GET'])
def get_active_alerts():
    """Obter todos os alertas de estoque ativos"""
    try:
        alerts = StockAlert.query.filter_by(ativo=True).all()
        return jsonify({'alerts': [a.to_dict() for a in alerts]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

