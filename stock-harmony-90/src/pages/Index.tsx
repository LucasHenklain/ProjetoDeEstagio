import { useState } from "react";
import { Sidebar } from "@/components/layout/Sidebar";
import { DashboardStats } from "@/components/dashboard/DashboardStats";
import { InventoryTable } from "@/components/inventory/InventoryTable";
import { StockAlerts } from "@/components/alerts/StockAlerts";
import { MovementHistory } from "@/components/movements/MovementHistory";
import { MostUsedItems } from "@/components/dashboard/MostUsedItems";
import { ConsumptionApproval } from "@/components/consumption/ConsumptionApproval";
import { PurchaseRequestManager } from "@/components/purchase/PurchaseRequestManager";

const Index = () => {
  const [currentPage, setCurrentPage] = useState("dashboard");

  const renderContent = () => {
    switch (currentPage) {
      case "dashboard":
        return (
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
              <p className="text-muted-foreground">
                Visão geral do sistema de gestão de estoque
              </p>
            </div>
            <DashboardStats />
            <div className="grid gap-6 lg:grid-cols-2">
              <StockAlerts />
              <MostUsedItems />
            </div>
          </div>
        );
      
      case "inventory":
        return (
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Estoque</h1>
              <p className="text-muted-foreground">
                Controle completo do seu inventário
              </p>
            </div>
            <InventoryTable />
          </div>
        );
      
      case "movements":
        return (
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Movimentações</h1>
              <p className="text-muted-foreground">
                Histórico de entradas e saídas do estoque
              </p>
            </div>
            <MovementHistory />
          </div>
        );
      
      case "consumption":
        return (
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Aprovação de Consumo</h1>
              <p className="text-muted-foreground">
                Aprove ou rejeite requisições de consumo de estoque
              </p>
            </div>
            <ConsumptionApproval />
          </div>
        );
      
      case "purchase":
        return (
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Requisições de Compra</h1>
              <p className="text-muted-foreground">
                Gerencie RCs e monitore itens que precisam de reposição
              </p>
            </div>
            <PurchaseRequestManager />
          </div>
        );
      
      case "alerts":
        return (
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Alertas</h1>
              <p className="text-muted-foreground">
                Monitore itens com estoque baixo ou zerado
              </p>
            </div>
            <StockAlerts />
          </div>
        );
      
      case "reports":
        return (
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Relatórios</h1>
              <p className="text-muted-foreground">
                Análises e relatórios detalhados
              </p>
            </div>
            <div className="grid gap-6 lg:grid-cols-2">
              <MostUsedItems />
              <DashboardStats />
            </div>
          </div>
        );
      
      case "settings":
        return (
          <div className="space-y-6">
            <div>
              <h1 className="text-3xl font-bold tracking-tight">Configurações</h1>
              <p className="text-muted-foreground">
                Configure parâmetros do sistema
              </p>
            </div>
            <div className="text-center py-12 text-muted-foreground">
              <p>Página de configurações em desenvolvimento</p>
            </div>
          </div>
        );
      
      default:
        return (
          <div className="space-y-6">
            <DashboardStats />
            <div className="grid gap-6 lg:grid-cols-2">
              <StockAlerts />
              <MostUsedItems />
            </div>
          </div>
        );
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="flex h-screen">
        <Sidebar currentPage={currentPage} onPageChange={setCurrentPage} />
        <main className="flex-1 overflow-auto">
          <div className="container mx-auto p-6 lg:p-8">
            {renderContent()}
          </div>
        </main>
      </div>
    </div>
  );
};

export default Index;
