from ..models.user import db
from ..models.inventory import InventoryItem
from ..models.movement import StockMovement, ConsumptionRequest
from ..models.purchase import PurchaseRequest
from sqlalchemy import func, desc, and_
from datetime import datetime, timedelta
import json

class ReportService:
    """Serviço para geração de relatórios avançados"""
    
    @staticmethod
    def generate_inventory_report():
        """Gerar relatório completo do inventário"""
        total_items = InventoryItem.query.filter_by(ativo=True).count()
        
        # Estatísticas por categoria de alerta
        critical_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= 0
        ).count()
        
        low_stock_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual > 0,
            InventoryItem.est_atual < InventoryItem.est_minimo
        ).count()
        
        normal_items = total_items - critical_items - low_stock_items
        
        # Valor total do estoque
        total_stock_value = db.session.query(
            func.sum(InventoryItem.est_atual)
        ).filter(InventoryItem.ativo == True).scalar() or 0
        
        # Itens por localização
        items_by_location = db.session.query(
            InventoryItem.localizacao,
            func.count(InventoryItem.id).label('count'),
            func.sum(InventoryItem.est_atual).label('total_stock')
        ).filter(
            InventoryItem.ativo == True
        ).group_by(
            InventoryItem.localizacao
        ).order_by(desc('count')).all()
        
        return {
            'summary': {
                'total_items': total_items,
                'critical_items': critical_items,
                'low_stock_items': low_stock_items,
                'normal_items': normal_items,
                'total_stock_value': total_stock_value
            },
            'by_location': [
                {
                    'location': loc,
                    'item_count': count,
                    'total_stock': total_stock
                }
                for loc, count, total_stock in items_by_location
            ]
        }
    
    @staticmethod
    def generate_movement_report(days=30):
        """Gerar relatório de movimentações"""
        date_limit = datetime.now() - timedelta(days=days)
        
        # Movimentações por tipo
        movements_by_type = db.session.query(
            StockMovement.tipo,
            func.count(StockMovement.id).label('count'),
            func.sum(StockMovement.quantidade).label('total_quantity')
        ).filter(
            StockMovement.data_movimento >= date_limit
        ).group_by(StockMovement.tipo).all()
        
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
        
        # Itens mais movimentados
        most_moved_items = db.session.query(
            InventoryItem.codigo,
            InventoryItem.descricao,
            func.sum(StockMovement.quantidade).label('total_moved')
        ).join(
            StockMovement, InventoryItem.id == StockMovement.item_id
        ).filter(
            StockMovement.data_movimento >= date_limit
        ).group_by(
            InventoryItem.id
        ).order_by(desc('total_moved')).limit(10).all()
        
        # Organizar dados diários
        daily_data = {}
        for date, tipo, total in daily_movements:
            date_str = date.strftime('%Y-%m-%d') if hasattr(date, 'strftime') else str(date)
            if date_str not in daily_data:
                daily_data[date_str] = {'entrada': 0, 'saida': 0}
            daily_data[date_str][tipo] = total
        
        return {
            'period_days': days,
            'summary': {
                tipo: {
                    'count': count,
                    'total_quantity': total_quantity
                }
                for tipo, count, total_quantity in movements_by_type
            },
            'daily_movements': daily_data,
            'most_moved_items': [
                {
                    'codigo': codigo,
                    'descricao': descricao,
                    'total_moved': total_moved
                }
                for codigo, descricao, total_moved in most_moved_items
            ]
        }
    
    @staticmethod
    def generate_consumption_report(days=30):
        """Gerar relatório de requisições de consumo"""
        date_limit = datetime.now() - timedelta(days=days)
        
        # Requisições por status
        requests_by_status = db.session.query(
            ConsumptionRequest.status,
            func.count(ConsumptionRequest.id).label('count')
        ).filter(
            ConsumptionRequest.data_requisicao >= date_limit
        ).group_by(ConsumptionRequest.status).all()
        
        # Requisições urgentes
        urgent_requests = ConsumptionRequest.query.filter(
            ConsumptionRequest.data_requisicao >= date_limit,
            ConsumptionRequest.urgente == True
        ).count()
        
        # Tempo médio de aprovação
        avg_approval_time = db.session.query(
            func.avg(
                func.julianday(ConsumptionRequest.data_aprovacao) - 
                func.julianday(ConsumptionRequest.data_requisicao)
            ).label('avg_days')
        ).filter(
            ConsumptionRequest.data_requisicao >= date_limit,
            ConsumptionRequest.status.in_(['approved', 'rejected'])
        ).scalar()
        
        # Requisições por chamado
        requests_by_chamado = db.session.query(
            ConsumptionRequest.chamado,
            func.count(ConsumptionRequest.id).label('count')
        ).filter(
            ConsumptionRequest.data_requisicao >= date_limit,
            ConsumptionRequest.chamado.isnot(None)
        ).group_by(
            ConsumptionRequest.chamado
        ).order_by(desc('count')).limit(10).all()
        
        return {
            'period_days': days,
            'summary': {
                'by_status': {
                    status: count for status, count in requests_by_status
                },
                'urgent_requests': urgent_requests,
                'avg_approval_time_days': round(avg_approval_time or 0, 2)
            },
            'top_chamados': [
                {
                    'chamado': chamado,
                    'request_count': count
                }
                for chamado, count in requests_by_chamado
            ]
        }
    
    @staticmethod
    def generate_purchase_report():
        """Gerar relatório de requisições de compra"""
        # RCs por status
        requests_by_status = db.session.query(
            PurchaseRequest.status,
            func.count(PurchaseRequest.id).label('count'),
            func.sum(PurchaseRequest.valor_estimado).label('total_value')
        ).group_by(PurchaseRequest.status).all()
        
        # RCs mais antigas em aberto
        oldest_open_requests = PurchaseRequest.query.filter_by(
            status='open'
        ).order_by(PurchaseRequest.data_abertura.asc()).limit(10).all()
        
        # Valor total estimado das RCs abertas
        total_open_value = db.session.query(
            func.sum(PurchaseRequest.valor_estimado)
        ).filter(PurchaseRequest.status == 'open').scalar() or 0
        
        # RCs por fornecedor
        requests_by_supplier = db.session.query(
            PurchaseRequest.fornecedor,
            func.count(PurchaseRequest.id).label('count'),
            func.sum(PurchaseRequest.valor_estimado).label('total_value')
        ).filter(
            PurchaseRequest.fornecedor.isnot(None)
        ).group_by(
            PurchaseRequest.fornecedor
        ).order_by(desc('count')).all()
        
        return {
            'summary': {
                'by_status': {
                    status: {
                        'count': count,
                        'total_value': float(total_value or 0)
                    }
                    for status, count, total_value in requests_by_status
                },
                'total_open_value': float(total_open_value)
            },
            'oldest_open_requests': [req.to_dict() for req in oldest_open_requests],
            'by_supplier': [
                {
                    'supplier': supplier,
                    'request_count': count,
                    'total_value': float(total_value or 0)
                }
                for supplier, count, total_value in requests_by_supplier
            ]
        }
    
    @staticmethod
    def generate_forecast_report():
        """Gerar relatório de previsão de estoque"""
        forecasts = []
        
        # Itens com estoque baixo ou crítico
        critical_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= InventoryItem.est_minimo
        ).all()
        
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
                'usage_stats': {
                    'daily_usage': round(daily_usage, 2),
                    'monthly_usage': total_usage,
                    'days_until_zero': round(days_until_zero, 1) if days_until_zero != float('inf') else None
                },
                'purchase_status': {
                    'has_open_purchase': open_purchase is not None,
                    'purchase_request': open_purchase.to_dict() if open_purchase else None
                }
            }
            
            forecasts.append(forecast)
        
        # Ordenar por urgência
        forecasts.sort(key=lambda x: x['usage_stats']['days_until_zero'] if x['usage_stats']['days_until_zero'] is not None else float('inf'))
        
        return {
            'critical_items_forecast': forecasts[:20],  # Top 20 mais críticos
            'total_critical_items': len(forecasts)
        }
    
    @staticmethod
    def generate_complete_report():
        """Gerar relatório completo do sistema"""
        return {
            'generated_at': datetime.now().isoformat(),
            'inventory': ReportService.generate_inventory_report(),
            'movements': ReportService.generate_movement_report(),
            'consumption': ReportService.generate_consumption_report(),
            'purchase': ReportService.generate_purchase_report(),
            'forecast': ReportService.generate_forecast_report()
        }

