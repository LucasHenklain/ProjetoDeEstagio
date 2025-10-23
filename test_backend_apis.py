#!/usr/bin/env python3
"""
Script de teste completo para validar todas as APIs do backend
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5001/api"

def test_api(endpoint, method="GET", data=None, description=""):
    """Testar uma API específica"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        elif method == "PUT":
            response = requests.put(url, json=data, timeout=10)
        
        status = "✅ PASS" if response.status_code < 400 else "❌ FAIL"
        print(f"{status} {method} {endpoint} - {response.status_code} - {description}")
        
        if response.status_code >= 400:
            print(f"   Error: {response.text[:200]}")
        
        return response.status_code < 400, response
    
    except Exception as e:
        print(f"❌ FAIL {method} {endpoint} - ERROR - {description}")
        print(f"   Exception: {str(e)}")
        return False, None

def main():
    """Executar todos os testes"""
    print("=== TESTE COMPLETO DAS APIs DO BACKEND ===")
    print(f"Iniciado em: {datetime.now()}")
    print(f"Base URL: {BASE_URL}")
    print()
    
    total_tests = 0
    passed_tests = 0
    
    # Testes de Autenticação
    print("🔐 TESTES DE AUTENTICAÇÃO")
    tests = [
        ("/auth/register", "POST", {
            "username": "teste_user",
            "email": "teste@teste.com",
            "password": "teste123",
            "nome_completo": "Usuário de Teste"
        }, "Registrar novo usuário"),
        ("/auth/login", "POST", {
            "username": "admin",
            "password": "admin123"
        }, "Login com admin"),
        ("/auth/me", "GET", None, "Obter dados do usuário atual"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Testes de Inventário
    print("📦 TESTES DE INVENTÁRIO")
    tests = [
        ("/inventory", "GET", None, "Listar todos os itens"),
        ("/inventory?per_page=5", "GET", None, "Listar com paginação"),
        ("/inventory?search=TOMADA", "GET", None, "Buscar por termo"),
        ("/inventory?alert_level=zerado", "GET", None, "Filtrar itens críticos"),
        ("/inventory/1", "GET", None, "Obter item específico"),
        ("/inventory/alerts", "GET", None, "Obter alertas de estoque"),
        ("/inventory/most-used", "GET", None, "Itens mais utilizados"),
        ("/inventory/stats", "GET", None, "Estatísticas do inventário"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Testes de Movimentações
    print("📋 TESTES DE MOVIMENTAÇÕES")
    tests = [
        ("/movements", "GET", None, "Listar movimentações"),
        ("/movements?per_page=5", "GET", None, "Movimentações com paginação"),
        ("/movements?tipo=entrada", "GET", None, "Filtrar por tipo"),
        ("/movements/recent", "GET", None, "Movimentações recentes"),
        ("/movements/1", "GET", None, "Obter movimentação específica"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Testes de Requisições de Consumo
    print("🛒 TESTES DE REQUISIÇÕES DE CONSUMO")
    tests = [
        ("/consumption-requests", "GET", None, "Listar requisições"),
        ("/consumption-requests/pending", "GET", None, "Requisições pendentes"),
        ("/consumption-requests/urgent", "GET", None, "Requisições urgentes"),
        ("/consumption-requests/1", "GET", None, "Obter requisição específica"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Testes de Requisições de Compra
    print("💰 TESTES DE REQUISIÇÕES DE COMPRA")
    tests = [
        ("/purchase-requests", "GET", None, "Listar RCs"),
        ("/purchase-requests/open", "GET", None, "RCs em aberto"),
        ("/purchase-requests/stats", "GET", None, "Estatísticas de RCs"),
        ("/purchase-requests/1", "GET", None, "Obter RC específica"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Testes de Dashboard
    print("📊 TESTES DE DASHBOARD")
    tests = [
        ("/dashboard/stats", "GET", None, "Estatísticas gerais"),
        ("/dashboard/alerts", "GET", None, "Alertas do dashboard"),
        ("/dashboard/recent-movements", "GET", None, "Movimentações recentes"),
        ("/dashboard/most-used-items", "GET", None, "Itens mais utilizados"),
        ("/dashboard/movement-trends", "GET", None, "Tendências de movimentação"),
        ("/dashboard/stock-forecast", "GET", None, "Previsão de estoque"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Testes de Notificações
    print("🔔 TESTES DE NOTIFICAÇÕES")
    tests = [
        ("/notifications?user_id=1", "GET", None, "Listar notificações do usuário"),
        ("/notifications/unread-count?user_id=1", "GET", None, "Contagem não lidas"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Testes de Alertas
    print("🚨 TESTES DE ALERTAS")
    tests = [
        ("/alerts/summary", "GET", None, "Resumo de alertas"),
        ("/alerts/check", "POST", None, "Verificar alertas"),
        ("/alerts/deactivate-resolved", "PUT", None, "Desativar alertas resolvidos"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Testes de Relatórios
    print("📈 TESTES DE RELATÓRIOS")
    tests = [
        ("/reports/inventory", "GET", None, "Relatório de inventário"),
        ("/reports/movements", "GET", None, "Relatório de movimentações"),
        ("/reports/consumption", "GET", None, "Relatório de consumo"),
        ("/reports/purchase", "GET", None, "Relatório de compras"),
        ("/reports/forecast", "GET", None, "Relatório de previsão"),
        ("/reports/complete", "GET", None, "Relatório completo"),
    ]
    
    for endpoint, method, data, desc in tests:
        success, _ = test_api(endpoint, method, data, desc)
        total_tests += 1
        if success:
            passed_tests += 1
    
    print()
    
    # Resumo dos testes
    print("=== RESUMO DOS TESTES ===")
    print(f"Total de testes: {total_tests}")
    print(f"Testes aprovados: {passed_tests}")
    print(f"Testes falharam: {total_tests - passed_tests}")
    print(f"Taxa de sucesso: {(passed_tests/total_tests)*100:.1f}%")
    
    if passed_tests == total_tests:
        print("🎉 TODOS OS TESTES PASSARAM!")
    else:
        print("⚠️  ALGUNS TESTES FALHARAM")
    
    print(f"\nFinalizado em: {datetime.now()}")

if __name__ == "__main__":
    main()

