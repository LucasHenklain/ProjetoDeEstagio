from flask import Blueprint, request, jsonify
from models.user import db
from models.inventory import InventoryItem
from models.purchase import PurchaseRequest

purchase_bp = Blueprint('purchase', __name__)

@purchase_bp.route('', methods=['GET'])
def get_purchase_requests():
    """Listar requisições de compra"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        status = request.args.get('status')
        criado_por = request.args.get('criado_por', type=int)
        
        query = PurchaseRequest.query
        
        # Filtros
        if status:
            query = query.filter_by(status=status)
        if criado_por:
            query = query.filter_by(criado_por=criado_por)
        
        # Ordenar por data de abertura
        query = query.order_by(PurchaseRequest.data_abertura.desc())
        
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

@purchase_bp.route('/<int:request_id>', methods=['GET'])
def get_purchase_request(request_id):
    """Obter requisição específica"""
    try:
        req = PurchaseRequest.query.get(request_id)
        
        if not req:
            return jsonify({'error': 'Requisição não encontrada'}), 404
        
        return jsonify({'request': req.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('', methods=['POST'])
def create_purchase_request():
    """Criar nova requisição de compra"""
    try:
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['item_id', 'quantidade', 'criado_por']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        # Verificar se item existe
        item = InventoryItem.query.get(data['item_id'])
        if not item:
            return jsonify({'error': 'Item não encontrado'}), 404
        
        # Criar requisição
        req = PurchaseRequest(
            item_id=data['item_id'],
            quantidade=data['quantidade'],
            fornecedor=data.get('fornecedor'),
            valor_estimado=data.get('valor_estimado'),
            justificativa=data.get('justificativa'),
            criado_por=data['criado_por']
        )
        
        db.session.add(req)
        db.session.commit()
        
        return jsonify({
            'message': 'Requisição de compra criada com sucesso',
            'request': req.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<int:request_id>', methods=['PUT'])
def update_purchase_request(request_id):
    """Atualizar requisição de compra"""
    try:
        req = PurchaseRequest.query.get(request_id)
        
        if not req:
            return jsonify({'error': 'Requisição não encontrada'}), 404
        
        if req.status in ['completed', 'cancelled']:
            return jsonify({'error': 'Não é possível atualizar requisição finalizada'}), 400
        
        data = request.get_json()
        
        # Atualizar campos permitidos
        updatable_fields = ['quantidade', 'fornecedor', 'valor_estimado', 'justificativa', 'status']
        for field in updatable_fields:
            if field in data:
                setattr(req, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Requisição atualizada com sucesso',
            'request': req.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<int:request_id>/complete', methods=['PUT'])
def complete_purchase_request(request_id):
    """Marcar requisição como concluída"""
    try:
        req = PurchaseRequest.query.get(request_id)
        
        if not req:
            return jsonify({'error': 'Requisição não encontrada'}), 404
        
        if req.status == 'completed':
            return jsonify({'error': 'Requisição já está concluída'}), 400
        
        data = request.get_json()
        quantidade_recebida = data.get('quantidade_recebida')
        
        # Completar requisição (isso criará a movimentação de entrada)
        req.complete(quantidade_recebida)
        
        return jsonify({
            'message': 'Requisição concluída com sucesso',
            'request': req.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<int:request_id>/cancel', methods=['PUT'])
def cancel_purchase_request(request_id):
    """Cancelar requisição de compra"""
    try:
        req = PurchaseRequest.query.get(request_id)
        
        if not req:
            return jsonify({'error': 'Requisição não encontrada'}), 404
        
        if req.status in ['completed', 'cancelled']:
            return jsonify({'error': 'Não é possível cancelar requisição finalizada'}), 400
        
        req.cancel()
        
        return jsonify({
            'message': 'Requisição cancelada com sucesso',
            'request': req.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/open', methods=['GET'])
def get_open_requests():
    """Obter requisições em aberto"""
    try:
        requests = PurchaseRequest.query.filter_by(status='open').order_by(
            PurchaseRequest.data_abertura.asc()
        ).all()
        
        return jsonify({
            'open_requests': [req.to_dict() for req in requests],
            'total': len(requests)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/auto-generate', methods=['POST'])
def auto_generate_purchase_requests():
    """Gerar automaticamente RCs para itens com estoque baixo"""
    try:
        data = request.get_json()
        criado_por = data.get('criado_por')
        
        if not criado_por:
            return jsonify({'error': 'ID do criador é obrigatório'}), 400
        
        # Buscar itens com estoque baixo ou crítico
        items_needing_purchase = InventoryItem.query.filter(
            InventoryItem.ativo == True,
            InventoryItem.est_atual <= InventoryItem.est_minimo
        ).all()
        
        created_requests = []
        
        for item in items_needing_purchase:
            # Verificar se já existe RC aberta para este item
            existing_request = PurchaseRequest.query.filter_by(
                item_id=item.id,
                status='open'
            ).first()
            
            if not existing_request:
                # Calcular quantidade sugerida (3x o estoque mínimo)
                quantidade_sugerida = max(item.est_minimo * 3, 50)
                
                req = PurchaseRequest(
                    item_id=item.id,
                    quantidade=quantidade_sugerida,
                    justificativa=f'Geração automática - Estoque atual: {item.est_atual}, Mínimo: {item.est_minimo}',
                    criado_por=criado_por
                )
                
                db.session.add(req)
                created_requests.append(req)
        
        db.session.commit()
        
        return jsonify({
            'message': f'{len(created_requests)} requisições criadas automaticamente',
            'requests': [req.to_dict() for req in created_requests]
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/stats', methods=['GET'])
def get_purchase_stats():
    """Obter estatísticas das requisições de compra"""
    try:
        total_requests = PurchaseRequest.query.count()
        open_requests = PurchaseRequest.query.filter_by(status='open').count()
        in_progress_requests = PurchaseRequest.query.filter_by(status='in_progress').count()
        completed_requests = PurchaseRequest.query.filter_by(status='completed').count()
        
        # Valor total estimado das RCs abertas
        total_estimated_value = db.session.query(
            db.func.sum(PurchaseRequest.valor_estimado)
        ).filter(PurchaseRequest.status.in_(['open', 'in_progress'])).scalar() or 0
        
        return jsonify({
            'total_requests': total_requests,
            'open_requests': open_requests,
            'in_progress_requests': in_progress_requests,
            'completed_requests': completed_requests,
            'total_estimated_value': float(total_estimated_value)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

