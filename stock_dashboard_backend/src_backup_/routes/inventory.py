from flask import Blueprint, request, jsonify
from models.user import db
from models.inventory import InventoryItem
from models.movement import StockMovement
from services.alert_service import AlertService
from sqlalchemy import desc, func

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('', methods=['GET'])
def get_inventory():
    """Listar todos os itens do inventário"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        search = request.args.get('search', '')
        alert_level = request.args.get('alert_level', '')
        
        query = InventoryItem.query.filter_by(ativo=True)
        
        # Filtro de busca
        if search:
            query = query.filter(
                (InventoryItem.codigo.contains(search)) |
                (InventoryItem.descricao.contains(search))
            )
        
        # Filtro por nível de alerta
        if alert_level == 'zerado':
            query = query.filter(InventoryItem.est_atual <= 0)
        elif alert_level == 'baixo':
            query = query.filter(
                (InventoryItem.est_atual > 0) & 
                (InventoryItem.est_atual < InventoryItem.est_minimo)
            )
        elif alert_level == 'critico':
            query = query.filter(InventoryItem.est_atual <= InventoryItem.est_minimo)
        
        # Paginação
        items = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'items': [item.to_dict() for item in items.items],
            'total': items.total,
            'pages': items.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/<int:item_id>', methods=['GET'])
def get_inventory_item(item_id):
    """Obter item específico do inventário"""
    try:
        item = InventoryItem.query.get(item_id)
        
        if not item:
            return jsonify({'error': 'Item não encontrado'}), 404
        
        return jsonify({'item': item.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('', methods=['POST'])
def create_inventory_item():
    """Criar novo item no inventário"""
    try:
        data = request.get_json()
        # Verificar se código já existe
        if InventoryItem.query.filter_by(codigo=data.get('codigo')).first():
            return jsonify({'error': 'Código já existe'}), 400

        item = InventoryItem(
            codigo=data.get('codigo'),
            descricao=data.get('descricao'),
            unidade=data.get('unidade'),
            est_inicial=data.get('est_inicial', 0),
            est_minimo=data.get('est_minimo', 0),
            est_atual=data.get('est_atual', 0),
            localizacao=data.get('localizacao'),
            fornecedor=data.get('fornecedor')
        )

        db.session.add(item)
        db.session.commit()
        # Chama o serviço de verificação de alertas
        AlertService.check_and_create_alerts()

        return jsonify({
            'message': 'Item criado com sucesso',
            'item': item.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/<int:item_id>', methods=['PUT'])
def update_inventory_item(item_id):
    """Atualizar item do inventário"""
    try:
        item = InventoryItem.query.get(item_id)
        if not item:
            return jsonify({'error': 'Item não encontrado'}), 404

        data = request.get_json()
        # Atualizar campos relevantes
        for field in ['descricao', 'unidade', 'est_minimo', 'est_atual', 'localizacao', 'fornecedor']:
            if field in data:
                setattr(item, field, data[field])

        db.session.commit()
        # Chama o serviço de verificação de alertas
        AlertService.check_and_create_alerts()

        return jsonify({
            'message': 'Item atualizado com sucesso',
            'item': item.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/<int:item_id>', methods=['DELETE'])
def delete_inventory_item(item_id):
    """Remover item do inventário (soft delete)"""
    try:
        item = InventoryItem.query.get(item_id)
        
        if not item:
            return jsonify({'error': 'Item não encontrado'}), 404
        
        item.ativo = False
        db.session.commit()
        
        return jsonify({'message': 'Item removido com sucesso'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/alerts', methods=['GET'])
def get_stock_alerts():
    """Obter itens com estoque baixo ou crítico"""
    try:
        # Itens com estoque zerado
        critical_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= 0
        ).all()
        
        # Itens com estoque baixo
        low_stock_items = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual > 0,
            InventoryItem.est_atual < InventoryItem.est_minimo
        ).all()
        
        return jsonify({
            'critical_items': [item.to_dict() for item in critical_items],
            'low_stock_items': [item.to_dict() for item in low_stock_items],
            'total_critical': len(critical_items),
            'total_low_stock': len(low_stock_items)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/most-used', methods=['GET'])
def get_most_used_items():
    """Obter itens mais utilizados"""
    try:
        # Calcular itens mais utilizados baseado nas saídas
        most_used = db.session.query(
            InventoryItem,
            func.sum(StockMovement.quantidade).label('total_usado')
        ).join(
            StockMovement, InventoryItem.id == StockMovement.item_id
        ).filter(
            StockMovement.tipo == 'saida',
            InventoryItem.ativo == True
        ).group_by(
            InventoryItem.id
        ).order_by(
            desc('total_usado')
        ).limit(10).all()
        
        result = []
        for item, total_usado in most_used:
            item_dict = item.to_dict()
            item_dict['total_usado'] = total_usado
            result.append(item_dict)
        
        return jsonify({'most_used_items': result}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/stats', methods=['GET'])
def get_inventory_stats():
    """Obter estatísticas do inventário"""
    try:
        total_items = InventoryItem.query.filter_by(ativo=True).count()
        critical_count = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= 0
        ).count()
        low_stock_count = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual > 0,
            InventoryItem.est_atual < InventoryItem.est_minimo
        ).count()
        
        total_value = db.session.query(
            func.sum(InventoryItem.est_atual)
        ).filter(InventoryItem.ativo == True).scalar() or 0
        
        return jsonify({
            'total_items': total_items,
            'critical_items': critical_count,
            'low_stock_items': low_stock_count,
            'total_stock_value': total_value,
            'alert_percentage': round((critical_count + low_stock_count) / total_items * 100, 2) if total_items > 0 else 0
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

