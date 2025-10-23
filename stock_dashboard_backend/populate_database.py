#!/usr/bin/env python3
import sys
import os
import json
import pandas as pd
from datetime import datetime

# Adicionar o diretório do projeto ao path
sys.path.insert(0, os.path.dirname(__file__))

from src.main import app
from src.models.user import db, User
from src.models.inventory import InventoryItem
from src.models.movement import StockMovement, ConsumptionRequest
from src.models.purchase import PurchaseRequest
from src.models.alert import StockAlert, Notification

def create_default_users():
    """Criar usuários padrão"""
    print("Criando usuários padrão...")
    
    # Admin
    admin = User(
        username='admin',
        email='admin@empresa.com',
        nome_completo='Administrador do Sistema',
        role='admin'
    )
    admin.set_password('admin123')
    
    # Manager
    manager = User(
        username='gestor',
        email='gestor@empresa.com',
        nome_completo='Gestor de Estoque',
        role='manager'
    )
    manager.set_password('gestor123')
    
    # User
    user = User(
        username='usuario',
        email='usuario@empresa.com',
        nome_completo='Usuário Padrão',
        role='user'
    )
    user.set_password('user123')
    
    db.session.add_all([admin, manager, user])
    db.session.commit()
    
    print(f"Usuários criados: {admin.id}, {manager.id}, {user.id}")
    return admin, manager, user

def load_inventory_from_excel():
    """Carregar dados do inventário da planilha Excel"""
    print("Carregando dados da planilha Excel...")
    
    try:
        # Ler dados processados do JSON
        with open('/home/ubuntu/inventory_data.json', 'r', encoding='utf-8') as f:
            inventory_data = json.load(f)
        
        items_created = 0
        
        for item_data in inventory_data:
            # Verificar se item já existe
            existing_item = InventoryItem.query.filter_by(codigo=item_data['codigo']).first()
            if existing_item:
                continue
            
            # Criar novo item
            item = InventoryItem(
                codigo=item_data['codigo'],
                descricao=item_data['descricao'],
                unidade=item_data['unidade'],
                est_inicial=int(item_data.get('estInicial', 0)),
                est_minimo=int(item_data.get('estMinimo', 0)),
                est_atual=int(item_data.get('estAtual', 0)),
                localizacao=item_data.get('localizacao', ''),
                fornecedor=item_data.get('fornecedor', '')
            )
            
            db.session.add(item)
            items_created += 1
            
            # Commit a cada 100 itens para evitar problemas de memória
            if items_created % 100 == 0:
                db.session.commit()
                print(f"Processados {items_created} itens...")
        
        db.session.commit()
        print(f"Total de {items_created} itens criados no inventário")
        
    except Exception as e:
        print(f"Erro ao carregar dados da planilha: {e}")
        db.session.rollback()

def create_sample_movements(admin, manager, user):
    """Criar movimentações de exemplo"""
    print("Criando movimentações de exemplo...")
    
    # Pegar alguns itens do inventário
    items = InventoryItem.query.limit(10).all()
    
    movements_created = 0
    
    for i, item in enumerate(items):
        # Criar algumas entradas
        entry = StockMovement(
            item_id=item.id,
            tipo='entrada',
            quantidade=50,
            usuario_id=admin.id,
            observacao=f'Entrada inicial - item {item.codigo}',
            aprovado=True,
            data_aprovacao=datetime.utcnow()
        )
        db.session.add(entry)
        
        # Criar algumas saídas
        if item.est_atual > 10:
            exit_movement = StockMovement(
                item_id=item.id,
                tipo='saida',
                quantidade=5,
                chamado=f'CHM-2024-{i+1:03d}',
                ordem_servico=f'OS-2024-{i+1:03d}',
                usuario_id=user.id,
                observacao=f'Consumo para manutenção - {item.codigo}',
                aprovado=True,
                data_aprovacao=datetime.utcnow()
            )
            db.session.add(exit_movement)
            movements_created += 2
    
    db.session.commit()
    print(f"Criadas {movements_created} movimentações de exemplo")

def create_sample_consumption_requests(user, manager):
    """Criar requisições de consumo de exemplo"""
    print("Criando requisições de consumo de exemplo...")
    
    # Pegar alguns itens
    items = InventoryItem.query.limit(5).all()
    
    for i, item in enumerate(items):
        req = ConsumptionRequest(
            item_id=item.id,
            quantidade=3,
            chamado=f'CHM-2024-{i+10:03d}',
            ordem_servico=f'OS-2024-{i+10:03d}',
            solicitante_id=user.id,
            urgente=(i % 2 == 0),  # Alternar entre urgente e normal
            observacao=f'Requisição de teste para {item.codigo}'
        )
        db.session.add(req)
    
    db.session.commit()
    print("Criadas 5 requisições de consumo de exemplo")

def create_sample_purchase_requests(manager):
    """Criar requisições de compra de exemplo"""
    print("Criando requisições de compra de exemplo...")
    
    # Pegar itens com estoque baixo
    low_stock_items = InventoryItem.query.filter(
        InventoryItem.est_atual < InventoryItem.est_minimo
    ).limit(3).all()
    
    for item in low_stock_items:
        req = PurchaseRequest(
            item_id=item.id,
            quantidade=item.est_minimo * 3,  # 3x o estoque mínimo
            fornecedor=item.fornecedor or 'Fornecedor Padrão',
            valor_estimado=100.00,
            justificativa=f'Estoque baixo - atual: {item.est_atual}, mínimo: {item.est_minimo}',
            criado_por=manager.id
        )
        db.session.add(req)
    
    db.session.commit()
    print(f"Criadas {len(low_stock_items)} requisições de compra de exemplo")

def create_stock_alerts():
    """Criar alertas de estoque"""
    print("Criando alertas de estoque...")
    
    # Itens críticos (estoque zerado)
    critical_items = InventoryItem.query.filter(InventoryItem.est_atual <= 0).all()
    
    # Itens com estoque baixo
    low_stock_items = InventoryItem.query.filter(
        InventoryItem.est_atual > 0,
        InventoryItem.est_atual < InventoryItem.est_minimo
    ).all()
    
    alerts_created = 0
    
    for item in critical_items:
        alert = StockAlert(
            item_id=item.id,
            tipo='zerado'
        )
        db.session.add(alert)
        alerts_created += 1
    
    for item in low_stock_items:
        alert = StockAlert(
            item_id=item.id,
            tipo='baixo'
        )
        db.session.add(alert)
        alerts_created += 1
    
    db.session.commit()
    print(f"Criados {alerts_created} alertas de estoque")

def create_sample_notifications(admin, manager, user):
    """Criar notificações de exemplo"""
    print("Criando notificações de exemplo...")
    
    notifications = [
        Notification(
            usuario_id=manager.id,
            titulo='Sistema Inicializado',
            mensagem='O sistema de controle de estoque foi inicializado com sucesso!',
            tipo='success'
        ),
        Notification(
            usuario_id=manager.id,
            titulo='Itens com Estoque Crítico',
            mensagem='Existem itens com estoque zerado que precisam de atenção imediata.',
            tipo='error'
        ),
        Notification(
            usuario_id=user.id,
            titulo='Bem-vindo ao Sistema',
            mensagem='Bem-vindo ao sistema de controle de estoque. Você pode criar requisições de consumo.',
            tipo='info'
        )
    ]
    
    for notification in notifications:
        db.session.add(notification)
    
    db.session.commit()
    print(f"Criadas {len(notifications)} notificações de exemplo")

def main():
    """Função principal"""
    print("Iniciando população do banco de dados...")
    
    with app.app_context():
        # Criar tabelas
        db.create_all()
        
        # Verificar se já existem dados
        if User.query.count() > 0:
            print("Banco de dados já contém dados. Saindo...")
            return
        
        # Criar usuários padrão
        admin, manager, user = create_default_users()
        
        # Carregar inventário da planilha
        load_inventory_from_excel()
        
        # Criar dados de exemplo
        create_sample_movements(admin, manager, user)
        create_sample_consumption_requests(user, manager)
        create_sample_purchase_requests(manager)
        create_stock_alerts()
        create_sample_notifications(admin, manager, user)
        
        print("\n=== POPULAÇÃO DO BANCO CONCLUÍDA ===")
        print(f"Usuários: {User.query.count()}")
        print(f"Itens de inventário: {InventoryItem.query.count()}")
        print(f"Movimentações: {StockMovement.query.count()}")
        print(f"Requisições de consumo: {ConsumptionRequest.query.count()}")
        print(f"Requisições de compra: {PurchaseRequest.query.count()}")
        print(f"Alertas: {StockAlert.query.count()}")
        print(f"Notificações: {Notification.query.count()}")
        
        print("\n=== CREDENCIAIS DE ACESSO ===")
        print("Admin: admin / admin123")
        print("Gestor: gestor / gestor123")
        print("Usuário: usuario / user123")

if __name__ == '__main__':
    main()

