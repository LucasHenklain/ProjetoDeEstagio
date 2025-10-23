from flask import Blueprint, request, jsonify
from models.user import db
from models.inventory import InventoryItem
from models.movement import StockMovement
from datetime import datetime

movement_bp = Blueprint('movement', __name__)

@movement_bp.route('', methods=['GET'])
def get_movements():
    """Listar movimentações de estoque"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        item_id = request.args.get('item_id', type=int)
        tipo = request.args.get('tipo')
        chamado = request.args.get('chamado')
        ordem_servico = request.args.get('ordem_servico')
        
        query = StockMovement.query
        
        # Filtros
        if item_id:
            query = query.filter_by(item_id=item_id)
        if tipo:
            query = query.filter_by(tipo=tipo)
        if chamado:
            query = query.filter(StockMovement.chamado.contains(chamado))
        if ordem_servico:
            query = query.filter(StockMovement.ordem_servico.contains(ordem_servico))
        
        # Ordenar por data mais recente
        query = query.order_by(StockMovement.data_movimento.desc())
        
        # Paginação
        movements = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'movements': [movement.to_dict() for movement in movements.items],
            'total': movements.total,
            'pages': movements.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@movement_bp.route('/<int:movement_id>', methods=['GET'])
def get_movement(movement_id):
    """Obter movimentação específica"""
    try:
        movement = StockMovement.query.get(movement_id)
        
        if not movement:
            return jsonify({'error': 'Movimentação não encontrada'}), 404
        
        return jsonify({'movement': movement.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@movement_bp.route('', methods=['POST'])
def create_movement():
    """Registrar nova movimentação de estoque"""
    try:
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['item_id', 'tipo', 'quantidade', 'usuario_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        # Verificar se item existe
        item = InventoryItem.query.get(data['item_id'])
        if not item:
            return jsonify({'error': 'Item não encontrado'}), 404
        
        # Verificar se há estoque suficiente para saída
        if data['tipo'] == 'saida' and item.est_atual < data['quantidade']:
            return jsonify({'error': 'Estoque insuficiente'}), 400
        
        # Criar movimentação
        movement = StockMovement(
            item_id=data['item_id'],
            tipo=data['tipo'],
            quantidade=data['quantidade'],
            chamado=data.get('chamado'),
            ordem_servico=data.get('ordem_servico'),
            usuario_id=data['usuario_id'],
            observacao=data.get('observacao'),
            aprovado=data.get('aprovado', True)  # Por padrão aprovado
        )
        
        if movement.aprovado:
            movement.data_aprovacao = datetime.utcnow()
        
        db.session.add(movement)
        
        # Atualizar estoque do item
        item.update_stock(data['quantidade'], data['tipo'])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Movimentação registrada com sucesso',
            'movement': movement.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@movement_bp.route('/<int:movement_id>/approve', methods=['PUT'])
def approve_movement(movement_id):
    """Aprovar movimentação de estoque"""
    try:
        movement = StockMovement.query.get(movement_id)
        
        if not movement:
            return jsonify({'error': 'Movimentação não encontrada'}), 404
        
        if movement.aprovado:
            return jsonify({'error': 'Movimentação já aprovada'}), 400
        
        # Verificar estoque para saídas
        if movement.tipo == 'saida' and movement.item.est_atual < movement.quantidade:
            return jsonify({'error': 'Estoque insuficiente para aprovação'}), 400
        
        movement.aprovado = True
        movement.data_aprovacao = datetime.utcnow()
        
        # Atualizar estoque
        movement.item.update_stock(movement.quantidade, movement.tipo)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Movimentação aprovada com sucesso',
            'movement': movement.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@movement_bp.route('/recent', methods=['GET'])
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

@movement_bp.route('/by-chamado/<chamado>', methods=['GET'])
def get_movements_by_chamado(chamado):
    """Obter movimentações por número de chamado"""
    try:
        movements = StockMovement.query.filter_by(chamado=chamado).all()
        
        return jsonify({
            'movements': [movement.to_dict() for movement in movements],
            'total': len(movements)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@movement_bp.route('/by-ordem-servico/<ordem_servico>', methods=['GET'])
def get_movements_by_ordem_servico(ordem_servico):
    """Obter movimentações por ordem de serviço"""
    try:
        movements = StockMovement.query.filter_by(ordem_servico=ordem_servico).all()
        
        return jsonify({
            'movements': [movement.to_dict() for movement in movements],
            'total': len(movements)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

