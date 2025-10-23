from flask import Blueprint, request, jsonify
from models.user import db
from models.inventory import InventoryItem
from models.movement import ConsumptionRequest
from models.alert import Notification

consumption_bp = Blueprint('consumption', __name__)

@consumption_bp.route('', methods=['GET'])
def get_consumption_requests():
    """Listar requisições de consumo"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        status = request.args.get('status')
        urgente = request.args.get('urgente', type=bool)
        solicitante_id = request.args.get('solicitante_id', type=int)
        
        query = ConsumptionRequest.query
        
        # Filtros
        if status:
            query = query.filter_by(status=status)
        if urgente is not None:
            query = query.filter_by(urgente=urgente)
        if solicitante_id:
            query = query.filter_by(solicitante_id=solicitante_id)
        
        # Ordenar por urgência e data
        query = query.order_by(
            ConsumptionRequest.urgente.desc(),
            ConsumptionRequest.data_requisicao.desc()
        )
        
        # Paginação
        requests = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'requests': [req.to_dict() for req in requests.items],
            'total': requests.total,
            'pages': requests.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@consumption_bp.route('/<int:request_id>', methods=['GET'])
def get_consumption_request(request_id):
    """Obter requisição específica"""
    try:
        req = ConsumptionRequest.query.get(request_id)
        
        if not req:
            return jsonify({'error': 'Requisição não encontrada'}), 404
        
        return jsonify({'request': req.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@consumption_bp.route('', methods=['POST'])
def create_consumption_request():
    """Criar nova requisição de consumo"""
    try:
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['item_id', 'quantidade', 'solicitante_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        # Verificar se item existe
        item = InventoryItem.query.get(data['item_id'])
        if not item:
            return jsonify({'error': 'Item não encontrado'}), 404
        
        # Criar requisição
        req = ConsumptionRequest(
            item_id=data['item_id'],
            quantidade=data['quantidade'],
            chamado=data.get('chamado'),
            ordem_servico=data.get('ordem_servico'),
            solicitante_id=data['solicitante_id'],
            urgente=data.get('urgente', False),
            observacao=data.get('observacao')
        )
        
        db.session.add(req)
        db.session.commit()
        
        # Criar notificação para gestores
        # TODO: Implementar notificação para usuários com role 'manager' ou 'admin'
        
        return jsonify({
            'message': 'Requisição criada com sucesso',
            'request': req.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@consumption_bp.route('/<int:request_id>/approve', methods=['PUT'])
def approve_consumption_request(request_id):
    """Aprovar requisição de consumo"""
    try:
        req = ConsumptionRequest.query.get(request_id)
        
        if not req:
            return jsonify({'error': 'Requisição não encontrada'}), 404
        
        if req.status != 'pending':
            return jsonify({'error': 'Requisição já foi processada'}), 400
        
        # Verificar estoque disponível
        if req.item.est_atual < req.quantidade:
            return jsonify({'error': 'Estoque insuficiente'}), 400
        
        data = request.get_json()
        aprovador_id = data.get('aprovador_id')
        
        if not aprovador_id:
            return jsonify({'error': 'ID do aprovador é obrigatório'}), 400
        
        # Aprovar requisição (isso criará a movimentação automaticamente)
        req.approve(aprovador_id)
        
        # Criar notificação para o solicitante
        Notification.create_consumption_notification(
            req.solicitante_id, req, 'approved'
        )
        
        return jsonify({
            'message': 'Requisição aprovada com sucesso',
            'request': req.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@consumption_bp.route('/<int:request_id>/reject', methods=['PUT'])
def reject_consumption_request(request_id):
    """Rejeitar requisição de consumo"""
    try:
        req = ConsumptionRequest.query.get(request_id)
        
        if not req:
            return jsonify({'error': 'Requisição não encontrada'}), 404
        
        if req.status != 'pending':
            return jsonify({'error': 'Requisição já foi processada'}), 400
        
        data = request.get_json()
        aprovador_id = data.get('aprovador_id')
        
        if not aprovador_id:
            return jsonify({'error': 'ID do aprovador é obrigatório'}), 400
        
        # Rejeitar requisição
        req.reject(aprovador_id)
        
        # Criar notificação para o solicitante
        Notification.create_consumption_notification(
            req.solicitante_id, req, 'rejected'
        )
        
        return jsonify({
            'message': 'Requisição rejeitada',
            'request': req.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@consumption_bp.route('/pending', methods=['GET'])
def get_pending_requests():
    """Obter requisições pendentes"""
    try:
        requests = ConsumptionRequest.query.filter_by(status='pending').order_by(
            ConsumptionRequest.urgente.desc(),
            ConsumptionRequest.data_requisicao.asc()
        ).all()
        
        return jsonify({
            'pending_requests': [req.to_dict() for req in requests],
            'total': len(requests)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@consumption_bp.route('/urgent', methods=['GET'])
def get_urgent_requests():
    """Obter requisições urgentes"""
    try:
        requests = ConsumptionRequest.query.filter_by(
            urgente=True,
            status='pending'
        ).order_by(ConsumptionRequest.data_requisicao.asc()).all()
        
        return jsonify({
            'urgent_requests': [req.to_dict() for req in requests],
            'total': len(requests)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@consumption_bp.route('/by-chamado/<chamado>', methods=['GET'])
def get_requests_by_chamado(chamado):
    """Obter requisições por número de chamado"""
    try:
        requests = ConsumptionRequest.query.filter_by(chamado=chamado).all()
        
        return jsonify({
            'requests': [req.to_dict() for req in requests],
            'total': len(requests)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@consumption_bp.route('/by-ordem-servico/<ordem_servico>', methods=['GET'])
def get_requests_by_ordem_servico(ordem_servico):
    """Obter requisições por ordem de serviço"""
    try:
        requests = ConsumptionRequest.query.filter_by(ordem_servico=ordem_servico).all()
        
        return jsonify({
            'requests': [req.to_dict() for req in requests],
            'total': len(requests)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

