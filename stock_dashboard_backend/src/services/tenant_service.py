from flask import g
from sqlalchemy import and_
import logging
from ..models import db

logger = logging.getLogger(__name__)

class TenantService:
    """Serviço para aplicar filtros automáticos por organização"""
    
    @staticmethod
    def filter_by_organization(query, model_class):
        """Aplica filtro automático por organização"""
        # Verificar se o modelo tem campo organization_id
        if not hasattr(model_class, 'organization_id'):
            logger.warning(f"Model {model_class.__name__} does not have organization_id field")
            return query
        
        # Verificar se há contexto de organização
        if not hasattr(g, 'current_organization_id') or not g.current_organization_id:
            logger.warning("No organization context found for filtering")
            return query
        
        # Aplicar filtro
        return query.filter(model_class.organization_id == g.current_organization_id)
    
    @staticmethod
    def get_inventory_items(filters=None, page=1, per_page=50):
        """Busca itens de inventário da organização atual"""
        from ..models.inventory import InventoryItem
        
        # Query base filtrada por organização
        query = InventoryItem.query.filter_by(ativo=True)
        query = TenantService.filter_by_organization(query, InventoryItem)
        
        # Aplicar filtros adicionais
        if filters:
            if filters.get('search'):
                search_term = f"%{filters['search']}%"
                query = query.filter(
                    (InventoryItem.codigo.like(search_term)) |
                    (InventoryItem.descricao.like(search_term))
                )
            
            if filters.get('alert_level'):
                alert_level = filters['alert_level']
                if alert_level == 'zerado':
                    query = query.filter(InventoryItem.est_atual <= 0)
                elif alert_level == 'baixo':
                    query = query.filter(
                        and_(
                            InventoryItem.est_atual > 0,
                            InventoryItem.est_atual < InventoryItem.est_minimo
                        )
                    )
                elif alert_level == 'critico':
                    query = query.filter(InventoryItem.est_atual <= InventoryItem.est_minimo)
            
            if filters.get('localizacao'):
                query = query.filter(InventoryItem.localizacao.like(f"%{filters['localizacao']}%"))
            
            if filters.get('fornecedor'):
                query = query.filter(InventoryItem.fornecedor.like(f"%{filters['fornecedor']}%"))
        
        # Paginação
        return query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
    
    @staticmethod
    def get_stock_movements(filters=None, page=1, per_page=50):
        """Busca movimentações de estoque da organização atual"""
        from ..models.movement import StockMovement
        
        query = StockMovement.query
        query = TenantService.filter_by_organization(query, StockMovement)
        
        if filters:
            if filters.get('item_id'):
                query = query.filter(StockMovement.item_id == filters['item_id'])
            
            if filters.get('tipo'):
                query = query.filter(StockMovement.tipo == filters['tipo'])
            
            if filters.get('chamado'):
                query = query.filter(StockMovement.chamado.like(f"%{filters['chamado']}%"))
            
            if filters.get('ordem_servico'):
                query = query.filter(StockMovement.ordem_servico.like(f"%{filters['ordem_servico']}%"))
            
            if filters.get('data_inicio'):
                query = query.filter(StockMovement.data_movimento >= filters['data_inicio'])
            
            if filters.get('data_fim'):
                query = query.filter(StockMovement.data_movimento <= filters['data_fim'])
        
        return query.order_by(StockMovement.data_movimento.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
    
    @staticmethod
    def get_consumption_requests(filters=None, page=1, per_page=50):
        """Busca requisições de consumo da organização atual"""
        from ..models.movement import ConsumptionRequest
        
        query = ConsumptionRequest.query
        query = TenantService.filter_by_organization(query, ConsumptionRequest)
        
        if filters:
            if filters.get('status'):
                query = query.filter(ConsumptionRequest.status == filters['status'])
            
            if filters.get('urgente') is not None:
                query = query.filter(ConsumptionRequest.urgente == filters['urgente'])
            
            if filters.get('item_id'):
                query = query.filter(ConsumptionRequest.item_id == filters['item_id'])
            
            if filters.get('solicitante_id'):
                query = query.filter(ConsumptionRequest.solicitante_id == filters['solicitante_id'])
        
        return query.order_by(ConsumptionRequest.data_requisicao.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
    
    @staticmethod
    def get_purchase_requests(filters=None, page=1, per_page=50):
        """Busca requisições de compra da organização atual"""
        from ..models.purchase import PurchaseRequest
        
        query = PurchaseRequest.query
        query = TenantService.filter_by_organization(query, PurchaseRequest)
        
        if filters:
            if filters.get('status'):
                query = query.filter(PurchaseRequest.status == filters['status'])
            
            if filters.get('item_id'):
                query = query.filter(PurchaseRequest.item_id == filters['item_id'])
        
        return query.order_by(PurchaseRequest.data_abertura.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
    
    @staticmethod
    def get_stock_alerts(active_only=True):
        """Busca alertas de estoque da organização atual"""
        from ..models.alert import StockAlert
        
        query = StockAlert.query
        query = TenantService.filter_by_organization(query, StockAlert)
        
        if active_only:
            query = query.filter(StockAlert.ativo == True)
        
        return query.order_by(StockAlert.data_criacao.desc()).all()
    
    @staticmethod
    def get_notifications(user_id=None, unread_only=False):
        """Busca notificações da organização atual"""
        from ..models.alert import Notification
        
        query = Notification.query
        query = TenantService.filter_by_organization(query, Notification)
        
        if user_id:
            query = query.filter(Notification.usuario_id == user_id)
        
        if unread_only:
            query = query.filter(Notification.lida == False)
        
        return query.order_by(Notification.data_criacao.desc()).all()
    
    @staticmethod
    def get_dashboard_stats():
        """Obtém estatísticas do dashboard para a organização atual"""
        from ..models.inventory import InventoryItem
        from ..models.movement import StockMovement, ConsumptionRequest
        from ..models.purchase import PurchaseRequest
        from ..models.alert import StockAlert
        from sqlalchemy import func
        from datetime import datetime, timedelta
        
        stats = {}
        
        # Estatísticas de inventário
        inventory_query = InventoryItem.query.filter_by(ativo=True)
        inventory_query = TenantService.filter_by_organization(inventory_query, InventoryItem)
        
        stats['total_items'] = inventory_query.count()
        stats['items_zerados'] = inventory_query.filter(InventoryItem.est_atual <= 0).count()
        stats['items_baixo'] = inventory_query.filter(
            and_(
                InventoryItem.est_atual > 0,
                InventoryItem.est_atual < InventoryItem.est_minimo
            )
        ).count()
        stats['items_criticos'] = inventory_query.filter(
            InventoryItem.est_atual <= InventoryItem.est_minimo
        ).count()
        
        # Movimentações recentes (últimos 30 dias)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        movements_query = StockMovement.query.filter(
            StockMovement.data_movimento >= thirty_days_ago
        )
        movements_query = TenantService.filter_by_organization(movements_query, StockMovement)
        stats['movimentacoes_mes'] = movements_query.count()
        
        # Requisições pendentes
        pending_requests_query = ConsumptionRequest.query.filter(
            ConsumptionRequest.status == 'pendente'
        )
        pending_requests_query = TenantService.filter_by_organization(pending_requests_query, ConsumptionRequest)
        stats['requisicoes_pendentes'] = pending_requests_query.count()
        
        # Alertas ativos
        alerts_query = StockAlert.query.filter(StockAlert.ativo == True)
        alerts_query = TenantService.filter_by_organization(alerts_query, StockAlert)
        stats['alertas_ativos'] = alerts_query.count()
        
        # Valor total do estoque (se disponível)
        try:
            total_value = inventory_query.with_entities(
                func.sum(InventoryItem.est_atual * InventoryItem.valor_unitario)
            ).scalar() or 0
            stats['valor_total_estoque'] = float(total_value)
        except:
            stats['valor_total_estoque'] = 0
        
        return stats
    
    @staticmethod
    def get_most_used_items(limit=10, days=30):
        """Obtém itens mais utilizados da organização atual"""
        from ..models.inventory import InventoryItem
        from ..models.movement import StockMovement
        from sqlalchemy import func, desc
        from datetime import datetime, timedelta
        
        # Data limite
        date_limit = datetime.utcnow() - timedelta(days=days)
        
        # Query para itens mais utilizados
        query = db.session.query(
            InventoryItem.id,
            InventoryItem.codigo,
            InventoryItem.descricao,
            InventoryItem.unidade,
            InventoryItem.est_atual,
            InventoryItem.est_minimo,
            func.sum(StockMovement.quantidade).label('total_usado')
        ).join(
            StockMovement, InventoryItem.id == StockMovement.item_id
        ).filter(
            and_(
                StockMovement.tipo == 'saida',
                StockMovement.data_movimento >= date_limit,
                InventoryItem.ativo == True
            )
        )
        
        # Filtrar por organização
        query = TenantService.filter_by_organization(query, InventoryItem)
        query = TenantService.filter_by_organization(query, StockMovement)
        
        # Agrupar e ordenar
        query = query.group_by(InventoryItem.id).order_by(desc('total_usado')).limit(limit)
        
        return query.all()
    
    @staticmethod
    def create_item_with_organization(item_data):
        """Cria item de inventário associado à organização atual"""
        from ..models.inventory import InventoryItem
        
        # Adicionar organization_id aos dados
        item_data['organization_id'] = g.current_organization_id
        
        item = InventoryItem(**item_data)
        return item
    
    @staticmethod
    def create_movement_with_organization(movement_data):
        """Cria movimentação associada à organização atual"""
        from ..models.movement import StockMovement
        
        # Adicionar organization_id aos dados
        movement_data['organization_id'] = g.current_organization_id
        
        movement = StockMovement(**movement_data)
        return movement
    
    @staticmethod
    def validate_item_access(item_id):
        """Valida se item pertence à organização atual"""
        from ..models.inventory import InventoryItem
        
        item = InventoryItem.query.get(item_id)
        if not item:
            return False, "Item não encontrado"
        
        if item.organization_id != g.current_organization_id:
            return False, "Item não pertence à sua organização"
        
        return True, item
    
    @staticmethod
    def get_organization_users():
        """Obtém usuários da organização atual"""
        from ..models.user import User
        
        if not hasattr(g, 'current_organization_id'):
            return []
        
        return User.get_by_organization(g.current_organization_id)

