from ..models.user import db, User
from ..models.inventory import InventoryItem
from ..models.alert import StockAlert, Notification
from ..models.purchase import PurchaseRequest
from datetime import datetime

class AlertService:
    """Serviço para gerenciamento automático de alertas de estoque"""
    
    @staticmethod
    def check_and_create_alerts():
        """Verificar estoque e criar alertas necessários"""
        alerts_created = 0
        
        # Buscar todos os itens ativos
        items = InventoryItem.query.filter_by(ativo=True).all()
        
        for item in items:
            alert_type = None
            
            # Determinar tipo de alerta
            if item.est_atual <= 0:
                alert_type = 'zerado'
            elif item.est_atual < item.est_minimo * 0.2:
                alert_type = 'critico'
            elif item.est_atual < item.est_minimo:
                alert_type = 'baixo'
            
            if alert_type:
                # Verificar se já existe alerta ativo para este item
                existing_alert = StockAlert.query.filter_by(
                    item_id=item.id,
                    tipo=alert_type,
                    ativo=True
                ).first()
                
                if not existing_alert:
                    # Criar novo alerta
                    alert = StockAlert(
                        item_id=item.id,
                        tipo=alert_type
                    )
                    db.session.add(alert)
                    alerts_created += 1
                    
                    # Notificar gestores
                    AlertService.notify_managers_about_alert(item, alert_type)
        
        db.session.commit()
        return alerts_created
    
    @staticmethod
    def notify_managers_about_alert(item, alert_type):
        """Notificar gestores sobre alertas de estoque"""
        # Buscar gestores e administradores
        managers = User.query.filter(
            User.role.in_(['manager', 'admin']),
            User.ativo == True
        ).all()
        
        for manager in managers:
            Notification.create_stock_alert_notification(
                manager.id, item, alert_type
            )
    
    @staticmethod
    def auto_create_purchase_requests():
        """Criar automaticamente RCs para itens críticos"""
        created_requests = []
        
        # Buscar itens com estoque crítico que não têm RC aberta
        critical_items = db.session.query(InventoryItem).filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= 0
        ).filter(
            ~InventoryItem.id.in_(
                db.session.query(PurchaseRequest.item_id).filter(
                    PurchaseRequest.status == 'open'
                )
            )
        ).all()
        
        # Buscar um admin para criar as RCs
        admin = User.query.filter_by(role='admin', ativo=True).first()
        if not admin:
            return created_requests
        
        for item in critical_items:
            # Calcular quantidade sugerida
            quantidade_sugerida = max(item.est_minimo * 3, 50)
            
            req = PurchaseRequest(
                item_id=item.id,
                quantidade=quantidade_sugerida,
                justificativa=f'Criação automática - Estoque crítico (zerado)',
                criado_por=admin.id
            )
            
            db.session.add(req)
            created_requests.append(req)
        
        db.session.commit()
        return created_requests
    
    @staticmethod
    def deactivate_resolved_alerts():
        """Desativar alertas que foram resolvidos"""
        deactivated = 0
        
        # Buscar alertas ativos
        active_alerts = StockAlert.query.filter_by(ativo=True).all()
        
        for alert in active_alerts:
            item = alert.item
            should_deactivate = False
            
            # Verificar se o alerta ainda é válido
            if alert.tipo == 'zerado' and item.est_atual > 0:
                should_deactivate = True
            elif alert.tipo == 'baixo' and item.est_atual >= item.est_minimo:
                should_deactivate = True
            
            if should_deactivate:
                alert.ativo = False
                deactivated += 1
        
        db.session.commit()
        return deactivated
    
    @staticmethod
    def get_alert_summary():
        """Obter resumo dos alertas ativos"""
        critical_count = StockAlert.query.filter_by(tipo='zerado', ativo=True).count()
        low_stock_count = StockAlert.query.filter_by(tipo='baixo', ativo=True).count()
        
        return {
            'critical_alerts': critical_count,
            'low_stock_alerts': low_stock_count,
            'total_alerts': critical_count + low_stock_count
        }
    
    @staticmethod
    def run_daily_maintenance():
        """Executar manutenção diária dos alertas"""
        print("Iniciando manutenção diária de alertas...")
        
        # Desativar alertas resolvidos
        deactivated = AlertService.deactivate_resolved_alerts()
        print(f"Alertas desativados: {deactivated}")
        
        # Criar novos alertas
        created = AlertService.check_and_create_alerts()
        print(f"Novos alertas criados: {created}")
        
        # Criar RCs automáticas
        auto_rcs = AlertService.auto_create_purchase_requests()
        print(f"RCs automáticas criadas: {len(auto_rcs)}")
        
        return {
            'alerts_deactivated': deactivated,
            'alerts_created': created,
            'auto_purchase_requests': len(auto_rcs)
        }