from flask import Blueprint, request, jsonify
from ..services.report_service import ReportService

report_bp = Blueprint('report', __name__)

@report_bp.route('/inventory', methods=['GET'])
def get_inventory_report():
    """Obter relatório completo do inventário"""
    try:
        report = ReportService.generate_inventory_report()
        
        return jsonify({
            'report_type': 'inventory',
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/movements', methods=['GET'])
def get_movement_report():
    """Obter relatório de movimentações"""
    try:
        days = request.args.get('days', 30, type=int)
        report = ReportService.generate_movement_report(days)
        
        return jsonify({
            'report_type': 'movements',
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/consumption', methods=['GET'])
def get_consumption_report():
    """Obter relatório de requisições de consumo"""
    try:
        days = request.args.get('days', 30, type=int)
        report = ReportService.generate_consumption_report(days)
        
        return jsonify({
            'report_type': 'consumption',
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/purchase', methods=['GET'])
def get_purchase_report():
    """Obter relatório de requisições de compra"""
    try:
        report = ReportService.generate_purchase_report()
        
        return jsonify({
            'report_type': 'purchase',
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/forecast', methods=['GET'])
def get_forecast_report():
    """Obter relatório de previsão de estoque"""
    try:
        report = ReportService.generate_forecast_report()
        
        return jsonify({
            'report_type': 'forecast',
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/complete', methods=['GET'])
def get_complete_report():
    """Obter relatório completo do sistema"""
    try:
        report = ReportService.generate_complete_report()
        
        return jsonify({
            'report_type': 'complete',
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/export', methods=['POST'])
def export_report():
    """Exportar relatório em formato específico"""
    try:
        data = request.get_json()
        report_type = data.get('report_type', 'complete')
        format_type = data.get('format', 'json')  # json, csv, excel
        
        # Gerar relatório baseado no tipo
        if report_type == 'inventory':
            report_data = ReportService.generate_inventory_report()
        elif report_type == 'movements':
            days = data.get('days', 30)
            report_data = ReportService.generate_movement_report(days)
        elif report_type == 'consumption':
            days = data.get('days', 30)
            report_data = ReportService.generate_consumption_report(days)
        elif report_type == 'purchase':
            report_data = ReportService.generate_purchase_report()
        elif report_type == 'forecast':
            report_data = ReportService.generate_forecast_report()
        else:
            report_data = ReportService.generate_complete_report()
        
        # Por enquanto, retornar apenas JSON
        # Em uma implementação completa, seria necessário implementar
        # conversores para CSV e Excel
        
        return jsonify({
            'report_type': report_type,
            'format': format_type,
            'data': report_data,
            'export_url': f'/api/reports/download/{report_type}.json'  # Mock URL
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

