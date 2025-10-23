from flask import Blueprint, jsonify, request, g
from ..models.inventory import InventoryItem
from ..models.user import db
from ..middleware.tenant_middleware import require_organization, require_permission, require_role
from ..services.tenant_service import TenantService
import logging
import datetime

logger = logging.getLogger(__name__)

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('', methods=['GET'])
@require_organization
def get_inventory():
    """Listar todos os itens do inventário da organização atual"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        search = request.args.get('search', '')
        
        # Filtros
        filters = {
            'search': search,
            'alert_level': request.args.get('alert_level', ''),
            'localizacao': request.args.get('localizacao', ''),
            'categoria': request.args.get('categoria', ''),
            'fornecedor': request.args.get('fornecedor', ''),
            'status_estoque': request.args.get('status_estoque', '')
        }
        
        # Usar serviço de tenant para buscar itens
        items_paginated = TenantService.get_inventory_items(filters, page, per_page)
        
        return jsonify({
            'items': [item.to_dict() for item in items_paginated.items],
            'total': items_paginated.total,
            'pages': items_paginated.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': items_paginated.has_next,
            'has_prev': items_paginated.has_prev,
            'organization': {
                'id': g.current_organization.id,
                'name': g.current_organization.name,
                'display_name': g.current_organization.display_name
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting inventory: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/<int:item_id>', methods=['GET'])
@require_organization
def get_inventory_item(item_id):
    """Obter item específico do inventário"""
    try:
        # Validar acesso ao item
        is_valid, result = TenantService.validate_item_access(item_id)
        if not is_valid:
            return jsonify({'error': result}), 403
        
        item = result
        return jsonify(item.to_dict())
        
    except Exception as e:
        logger.error(f"Error getting inventory item {item_id}: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('', methods=['POST'])
@require_organization
@require_permission('create_edit_items')
def create_inventory_item():
    """Criar novo item de inventário"""
    try:
        data = request.json
        
        # Validar dados obrigatórios
        required_fields = ['codigo', 'descricao', 'unidade', 'est_minimo']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Campo obrigatório: {field}'}), 400
        
        # Verificar se código já existe na organização
        existing_item = InventoryItem.get_by_codigo(data['codigo'], g.current_organization_id)
        if existing_item:
            return jsonify({'error': 'Código já existe nesta organização'}), 400
        
        # Criar item usando serviço de tenant
        item_data = {
            'codigo': data['codigo'],
            'descricao': data['descricao'],
            'unidade': data['unidade'],
            'est_minimo': data['est_minimo'],
            'est_atual': data.get('est_atual', 0),
            'est_inicial': data.get('est_inicial'),
            'localizacao': data.get('localizacao'),
            'fornecedor': data.get('fornecedor'),
            'valor_unitario': data.get('valor_unitario', 0.0),
            'categoria': data.get('categoria'),
            'observacoes': data.get('observacoes')
        }
        
        item = TenantService.create_item_with_organization(item_data)
        db.session.add(item)
        db.session.commit()
        
        logger.info(f"Item created: {item.codigo} by user {g.current_user.email}")
        
        return jsonify(item.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error creating inventory item: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/<int:item_id>', methods=['PUT'])
@require_organization
@require_permission('create_edit_items')
def update_inventory_item(item_id):
    """Atualizar item de inventário"""
    try:
        # Validar acesso ao item
        is_valid, result = TenantService.validate_item_access(item_id)
        if not is_valid:
            return jsonify({'error': result}), 403
        
        item = result
        data = request.json
        
        # Atualizar campos permitidos
        updatable_fields = [
            'descricao', 'unidade', 'est_minimo', 'localizacao', 
            'fornecedor', 'valor_unitario', 'categoria', 'observacoes'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(item, field, data[field])
        
        # Código só pode ser alterado se não existir outro com o mesmo código
        if 'codigo' in data and data['codigo'] != item.codigo:
            existing_item = InventoryItem.get_by_codigo(data['codigo'], g.current_organization_id)
            if existing_item and existing_item.id != item.id:
                return jsonify({'error': 'Código já existe nesta organização'}), 400
            item.codigo = data['codigo']
        
        db.session.commit()
        
        logger.info(f"Item updated: {item.codigo} by user {g.current_user.email}")
        
        return jsonify(item.to_dict())
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating inventory item {item_id}: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/<int:item_id>', methods=['DELETE'])
@require_organization
@require_permission('create_edit_items')
def delete_inventory_item(item_id):
    """Excluir (desativar) item de inventário"""
    try:
        # Validar acesso ao item
        is_valid, result = TenantService.validate_item_access(item_id)
        if not is_valid:
            return jsonify({'error': result}), 403
        
        item = result
        
        # Verificar se item tem movimentações
        if item.movements:
            # Apenas desativar se tem movimentações
            item.ativo = False
            action = "desativado"
        else:
            # Excluir se não tem movimentações
            db.session.delete(item)
            action = "excluído"
        
        db.session.commit()
        
        logger.info(f"Item {action}: {item.codigo} by user {g.current_user.email}")
        
        return jsonify({'message': f'Item {action} com sucesso'}), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error deleting inventory item {item_id}: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/alerts', methods=['GET'])
@require_organization
def get_inventory_alerts():
    """Obter alertas de inventário da organização"""
    try:
        # Itens com estoque zerado
        zero_items = InventoryItem.get_zero_stock_items(g.current_organization_id)
        
        # Itens com estoque baixo
        low_items = InventoryItem.get_low_stock_items(g.current_organization_id)
        
        # Remover itens zerados da lista de baixo estoque
        low_items = [item for item in low_items if item.est_atual > 0]
        
        alerts = {
            'zerado': {
                'count': len(zero_items),
                'items': [item.to_dict() for item in zero_items[:10]]  # Limitar a 10
            },
            'baixo': {
                'count': len(low_items),
                'items': [item.to_dict() for item in low_items[:10]]  # Limitar a 10
            },
            'total_alerts': len(zero_items) + len(low_items)
        }
        
        return jsonify(alerts)
        
    except Exception as e:
        logger.error(f"Error getting inventory alerts: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/stats', methods=['GET'])
@require_organization
def get_inventory_stats():
    """Obter estatísticas do inventário da organização"""
    try:
        stats = TenantService.get_dashboard_stats()
        
        # Estatísticas adicionais específicas do inventário
        additional_stats = {
            'categories': InventoryItem.get_categories(g.current_organization_id),
            'locations': InventoryItem.get_locations(g.current_organization_id),
            'suppliers': InventoryItem.get_suppliers(g.current_organization_id)
        }
        
        stats.update(additional_stats)
        
        return jsonify(stats)
        
    except Exception as e:
        logger.error(f"Error getting inventory stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/search', methods=['GET'])
@require_organization
def search_inventory():
    """Buscar itens no inventário"""
    try:
        search_term = request.args.get('q', '')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        filters = {
            'localizacao': request.args.get('localizacao'),
            'categoria': request.args.get('categoria'),
            'fornecedor': request.args.get('fornecedor'),
            'status_estoque': request.args.get('status_estoque')
        }
        
        # Remover filtros vazios
        filters = {k: v for k, v in filters.items() if v}
        
        query = InventoryItem.search_items(g.current_organization_id, search_term, filters)
        
        items_paginated = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'items': [item.to_dict() for item in items_paginated.items],
            'total': items_paginated.total,
            'pages': items_paginated.pages,
            'current_page': page,
            'search_term': search_term,
            'filters': filters
        })
        
    except Exception as e:
        logger.error(f"Error searching inventory: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/<int:item_id>/stock', methods=['PUT'])
@require_organization
@require_permission('move_stock')
def update_item_stock(item_id):
    """Atualizar estoque de um item"""
    try:
        # Validar acesso ao item
        is_valid, result = TenantService.validate_item_access(item_id)
        if not is_valid:
            return jsonify({'error': result}), 403
        
        item = result
        data = request.json
        
        if 'est_atual' not in data:
            return jsonify({'error': 'Campo est_atual é obrigatório'}), 400
        
        new_stock = data['est_atual']
        if new_stock < 0:
            return jsonify({'error': 'Estoque não pode ser negativo'}), 400
        
        old_stock = item.est_atual
        item.est_atual = new_stock
        
        # Criar movimentação de ajuste
        movement_data = {
            'item_id': item.id,
            'tipo': 'entrada' if new_stock > old_stock else 'saida',
            'quantidade': abs(new_stock - old_stock),
            'observacao': data.get('observacao', 'Ajuste manual de estoque'),
            'usuario_id': g.current_user.id,
            'aprovado': True
        }
        
        movement = TenantService.create_movement_with_organization(movement_data)
        db.session.add(movement)
        db.session.commit()
        
        logger.info(f"Stock updated for item {item.codigo}: {old_stock} -> {new_stock} by user {g.current_user.email}")
        
        return jsonify({
            'message': 'Estoque atualizado com sucesso',
            'item': item.to_dict(),
            'movement': movement.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error updating stock for item {item_id}: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/export', methods=['GET'])
@require_organization
@require_permission('view_reports')
def export_inventory():
    """Exportar inventário da organização"""
    try:
        format_type = request.args.get('format', 'json')
        
        # Buscar todos os itens da organização
        items = InventoryItem.query.filter_by(
            organization_id=g.current_organization_id,
            ativo=True
        ).all()
        
        if format_type == 'csv':
            import csv
            import io
            
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Cabeçalhos
            writer.writerow([
                'Código', 'Descrição', 'Unidade', 'Estoque Atual', 'Estoque Mínimo',
                'Localização', 'Fornecedor', 'Valor Unitário', 'Categoria', 'Status'
            ])
            
            # Dados
            for item in items:
                writer.writerow([
                    item.codigo,
                    item.descricao,
                    item.unidade,
                    item.est_atual,
                    item.est_minimo,
                    item.localizacao or '',
                    item.fornecedor or '',
                    item.valor_unitario or 0,
                    item.categoria or '',
                    item.get_stock_status()
                ])
            
            output.seek(0)
            
            from flask import Response
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename=inventario_{g.current_organization.name}.csv'}
            )
        
        else:
            # Formato JSON
            return jsonify({
                'organization': g.current_organization.display_name,
                'export_date': datetime.utcnow().isoformat(),
                'total_items': len(items),
                'items': [item.to_dict() for item in items]
            })
        
    except Exception as e:
        logger.error(f"Error exporting inventory: {str(e)}")
        return jsonify({'error': str(e)}), 500

@inventory_bp.route('/filters', methods=['GET'])
@require_organization
def get_inventory_filters():
    """Obter opções de filtros para o inventário"""
    try:
        filters = {
            'categories': InventoryItem.get_categories(g.current_organization_id),
            'locations': InventoryItem.get_locations(g.current_organization_id),
            'suppliers': InventoryItem.get_suppliers(g.current_organization_id),
            'status_options': [
                {'value': 'normal', 'label': 'Normal'},
                {'value': 'baixo', 'label': 'Estoque Baixo'},
                {'value': 'critico', 'label': 'Estoque Crítico'},
                {'value': 'zerado', 'label': 'Estoque Zerado'}
            ]
        }
        
        return jsonify(filters)
        
    except Exception as e:
        logger.error(f"Error getting inventory filters: {str(e)}")
        return jsonify({'error': str(e)}), 500

