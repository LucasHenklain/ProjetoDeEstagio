from flask import Blueprint, request, jsonify
from models.user import db
from models.inventory import InventoryItem
from models.movement import StockMovement, ConsumptionRequest
from models.purchase import PurchaseRequest
from models.alert import StockAlert
from sqlalchemy import func, desc
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/stats', methods=['GET'])
def get_dashboard_stats():
    """Obter estatísticas gerais do dashboard"""
    try:
        # Estatísticas de inventário
        total_items = InventoryItem.query.filter_by(ativo=True).count()
        
        critical_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= 0
        ).count()
        
        low_stock_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual > 0,
            InventoryItem.est_atual < InventoryItem.est_minimo
        ).count()
        
        # Estatísticas de requisições
        pending_consumption = ConsumptionRequest.query.filter_by(status='pending').count()
        urgent_consumption = ConsumptionRequest.query.filter_by(
            status='pending',
            urgente=True
        ).count()
        
        open_purchase_requests = PurchaseRequest.query.filter_by(status='open').count()
        
        # Movimentações do mês atual
        start_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        monthly_entries = db.session.query(
            func.sum(StockMovement.quantidade)
        ).filter(
            StockMovement.tipo == 'entrada',
            StockMovement.data_movimento >= start_of_month
        ).scalar() or 0
        
        monthly_exits = db.session.query(
            func.sum(StockMovement.quantidade)
        ).filter(
            StockMovement.tipo == 'saida',
            StockMovement.data_movimento >= start_of_month
        ).scalar() or 0
        
        # Valor total do estoque (estimativa baseada na quantidade)
        total_stock_value = db.session.query(
            func.sum(InventoryItem.est_atual)
        ).filter(InventoryItem.ativo == True).scalar() or 0
        
        return jsonify({
            'inventory': {
                'total_items': total_items,
                'critical_items': critical_items,
                'low_stock_items': low_stock_items,
                'total_stock_value': total_stock_value,
                'alert_percentage': round((critical_items + low_stock_items) / total_items * 100, 2) if total_items > 0 else 0
            },
            'requests': {
                'pending_consumption': pending_consumption,
                'urgent_consumption': urgent_consumption,
                'open_purchase_requests': open_purchase_requests
            },
            'movements': {
                'monthly_entries': monthly_entries,
                'monthly_exits': monthly_exits,
                'net_movement': monthly_entries - monthly_exits
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/alerts', methods=['GET'])
def get_dashboard_alerts():
    """Obter alertas ativos do dashboard"""
    try:
        # Itens críticos (estoque zerado)
        critical_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= 0
        ).limit(10).all()
        
        # Itens com estoque baixo
        low_stock_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual > 0,
            InventoryItem.est_atual < InventoryItem.est_minimo
        ).limit(10).all()
        
        # Requisições urgentes pendentes
        urgent_requests = ConsumptionRequest.query.filter_by(
            status='pending',
            urgente=True
        ).limit(5).all()
        
        return jsonify({
            'critical_items': [item.to_dict() for item in critical_items],
            'low_stock_items': [item.to_dict() for item in low_stock_items],
            'urgent_requests': [req.to_dict() for req in urgent_requests],
            'total_alerts': len(critical_items) + len(low_stock_items) + len(urgent_requests)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/recent-movements', methods=['GET'])
def get_recent_movements():
    """Obter movimentações recentes"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        movements = StockMovement.query.order_by(
            StockMovement.data_movimento.desc()
        ).limit(limit).all()
        
        return jsonify({
            'recent_movements': [movement.to_dict() for movement in movements]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/most-used-items', methods=['GET'])
def get_most_used_items():
    """Obter itens mais utilizados"""
    try:
        limit = request.args.get('limit', 10, type=int)
        days = request.args.get('days', 30, type=int)
        
        # Data limite para análise
        date_limit = datetime.now() - timedelta(days=days)
        
        # Calcular itens mais utilizados baseado nas saídas
        most_used = db.session.query(
            InventoryItem,
            func.sum(StockMovement.quantidade).label('total_usado')
        ).join(
            StockMovement, InventoryItem.id == StockMovement.item_id
        ).filter(
            StockMovement.tipo == 'saida',
            StockMovement.data_movimento >= date_limit,
            InventoryItem.ativo == True
        ).group_by(
            InventoryItem.id
        ).order_by(
            desc('total_usado')
        ).limit(limit).all()
        
        result = []
        for item, total_usado in most_used:
            item_dict = item.to_dict()
            item_dict['total_usado'] = total_usado
            item_dict['usage_rate'] = round(total_usado / days, 2)  # Uso médio por dia
            result.append(item_dict)
        
        return jsonify({
            'most_used_items': result,
            'period_days': days
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/movement-trends', methods=['GET'])
def get_movement_trends():
    """Obter tendências de movimentação"""
    try:
        days = request.args.get('days', 30, type=int)
        
        # Data limite
        date_limit = datetime.now() - timedelta(days=days)
        
        # Movimentações por dia
        daily_movements = db.session.query(
            func.date(StockMovement.data_movimento).label('date'),
            StockMovement.tipo,
            func.sum(StockMovement.quantidade).label('total')
        ).filter(
            StockMovement.data_movimento >= date_limit
        ).group_by(
            func.date(StockMovement.data_movimento),
            StockMovement.tipo
        ).order_by('date').all()
        
        # Organizar dados por data
        trends = {}
        for date, tipo, total in daily_movements:
            date_str = date.strftime('%Y-%m-%d') if hasattr(date, 'strftime') else str(date)
            if date_str not in trends:
                trends[date_str] = {'entrada': 0, 'saida': 0}
            trends[date_str][tipo] = total
        
        return jsonify({
            'movement_trends': trends,
            'period_days': days
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/stock-forecast', methods=['GET'])
def get_stock_forecast():
    """Obter previsão de estoque para itens críticos"""
    try:
        # Itens com estoque baixo ou crítico
        critical_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= InventoryItem.est_minimo
        ).all()
        
        forecasts = []
        
        for item in critical_items:
            # Calcular uso médio dos últimos 30 dias
            thirty_days_ago = datetime.now() - timedelta(days=30)
            
            total_usage = db.session.query(
                func.sum(StockMovement.quantidade)
            ).filter(
                StockMovement.item_id == item.id,
                StockMovement.tipo == 'saida',
                StockMovement.data_movimento >= thirty_days_ago
            ).scalar() or 0
            
            daily_usage = total_usage / 30 if total_usage > 0 else 0
            
            # Calcular dias até estoque zero
            days_until_zero = item.est_atual / daily_usage if daily_usage > 0 else float('inf')
            
            # Verificar se há RC aberta
            open_purchase = PurchaseRequest.query.filter_by(
                item_id=item.id,
                status='open'
            ).first()
            
            forecast = {
                'item': item.to_dict(),
                'daily_usage': round(daily_usage, 2),
                'days_until_zero': round(days_until_zero, 1) if days_until_zero != float('inf') else None,
                'has_open_purchase': open_purchase is not None,
                'purchase_request': open_purchase.to_dict() if open_purchase else None
            }
            
            forecasts.append(forecast)
        
        # Ordenar por urgência (menor número de dias)
        forecasts.sort(key=lambda x: x['days_until_zero'] if x['days_until_zero'] is not None else float('inf'))
        
        return jsonify({
            'stock_forecasts': forecasts[:20],  # Limitar a 20 itens mais críticos
            'total_critical_items': len(forecasts)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

