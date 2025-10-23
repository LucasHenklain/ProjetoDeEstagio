from flask import Blueprint, request, jsonify
from ..models.user import db, User
from ..models.alert import Notification

notification_bp = Blueprint('notification', __name__)

@notification_bp.route('', methods=['GET'])
def get_notifications():
    """Obter notificações do usuário"""
    try:
        user_id = request.args.get('user_id', type=int)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        lida = request.args.get('lida', type=bool)
        
        if not user_id:
            return jsonify({'error': 'ID do usuário é obrigatório'}), 400
        
        query = Notification.query.filter_by(usuario_id=user_id)
        
        # Filtro por status de leitura
        if lida is not None:
            query = query.filter_by(lida=lida)
        
        # Ordenar por data mais recente
        query = query.order_by(Notification.data_criacao.desc())
        
        # Paginação
        notifications = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'notifications': [notif.to_dict() for notif in notifications.items],
            'total': notifications.total,
            'pages': notifications.pages,
            'current_page': page,
            'per_page': per_page,
            'unread_count': Notification.query.filter_by(usuario_id=user_id, lida=False).count()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notification_bp.route('/<int:notification_id>', methods=['GET'])
def get_notification(notification_id):
    """Obter notificação específica"""
    try:
        notification = Notification.query.get(notification_id)
        
        if not notification:
            return jsonify({'error': 'Notificação não encontrada'}), 404
        
        return jsonify({'notification': notification.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notification_bp.route('', methods=['POST'])
def create_notification():
    """Criar nova notificação"""
    try:
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['usuario_id', 'titulo', 'mensagem']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        # Verificar se usuário existe
        user = User.query.get(data['usuario_id'])
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        notification = Notification(
            usuario_id=data['usuario_id'],
            titulo=data['titulo'],
            mensagem=data['mensagem'],
            tipo=data.get('tipo', 'info')
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return jsonify({
            'message': 'Notificação criada com sucesso',
            'notification': notification.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notification_bp.route('/<int:notification_id>/read', methods=['PUT'])
def mark_notification_as_read(notification_id):
    """Marcar notificação como lida"""
    try:
        notification = Notification.query.get(notification_id)
        
        if not notification:
            return jsonify({'error': 'Notificação não encontrada'}), 404
        
        notification.mark_as_read()
        
        return jsonify({
            'message': 'Notificação marcada como lida',
            'notification': notification.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notification_bp.route('/mark-all-read', methods=['PUT'])
def mark_all_notifications_as_read():
    """Marcar todas as notificações do usuário como lidas"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'ID do usuário é obrigatório'}), 400
        
        # Atualizar todas as notificações não lidas do usuário
        updated_count = Notification.query.filter_by(
            usuario_id=user_id,
            lida=False
        ).update({'lida': True})
        
        db.session.commit()
        
        return jsonify({
            'message': f'{updated_count} notificações marcadas como lidas'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notification_bp.route('/unread-count', methods=['GET'])
def get_unread_count():
    """Obter contagem de notificações não lidas"""
    try:
        user_id = request.args.get('user_id', type=int)
        
        if not user_id:
            return jsonify({'error': 'ID do usuário é obrigatório'}), 400
        
        unread_count = Notification.query.filter_by(
            usuario_id=user_id,
            lida=False
        ).count()
        
        return jsonify({'unread_count': unread_count}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notification_bp.route('/send-bulk', methods=['POST'])
def send_bulk_notifications():
    """Enviar notificação para múltiplos usuários"""
    try:
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['user_ids', 'titulo', 'mensagem']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        user_ids = data['user_ids']
        titulo = data['titulo']
        mensagem = data['mensagem']
        tipo = data.get('tipo', 'info')
        
        # Verificar se todos os usuários existem
        users = User.query.filter(User.id.in_(user_ids)).all()
        if len(users) != len(user_ids):
            return jsonify({'error': 'Alguns usuários não foram encontrados'}), 404
        
        # Criar notificações para todos os usuários
        notifications = []
        for user_id in user_ids:
            notification = Notification(
                usuario_id=user_id,
                titulo=titulo,
                mensagem=mensagem,
                tipo=tipo
            )
            notifications.append(notification)
            db.session.add(notification)
        
        db.session.commit()
        
        return jsonify({
            'message': f'{len(notifications)} notificações enviadas com sucesso',
            'notifications': [notif.to_dict() for notif in notifications]
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notification_bp.route('/send-to-managers', methods=['POST'])
def send_notification_to_managers():
    """Enviar notificação para todos os gestores"""
    try:
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['titulo', 'mensagem']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        titulo = data['titulo']
        mensagem = data['mensagem']
        tipo = data.get('tipo', 'info')
        
        # Buscar todos os gestores e administradores
        managers = User.query.filter(
            User.role.in_(['manager', 'admin']),
            User.ativo == True
        ).all()
        
        # Criar notificações para todos os gestores
        notifications = []
        for manager in managers:
            notification = Notification(
                usuario_id=manager.id,
                titulo=titulo,
                mensagem=mensagem,
                tipo=tipo
            )
            notifications.append(notification)
            db.session.add(notification)
        
        db.session.commit()
        
        return jsonify({
            'message': f'{len(notifications)} notificações enviadas para gestores',
            'notifications': [notif.to_dict() for notif in notifications]
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

