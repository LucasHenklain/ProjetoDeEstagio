import { useState } from 'react';
import { useEffect, useState as useReactState } from 'react';
import { pca } from "@/msal_service";
import { LoginPage } from "@/pages/LoginPage";
import { Toaster } from "@/components/ui/toaster";
import { ThemeProvider } from "@/components/theme/ThemeProvider";
import { Sidebar } from "@/components/layout/Sidebar";
import { DashboardStats } from "@/components/dashboard/DashboardStats";
import { InventoryTable } from "@/components/inventory/InventoryTable";
import { StockAlerts } from "@/components/alerts/StockAlerts";
import { MostUsedItems } from "@/components/dashboard/MostUsedItems";
import { ConsumptionApproval } from "@/components/consumption/ConsumptionApproval";
import { MovementHistory } from "@/components/movements/MovementHistory";
import { PurchaseRequestManager } from "@/components/purchase/PurchaseRequestManager";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { 
  BarChart3, 
  Package, 
  AlertTriangle, 
  TrendingUp, 
  CheckSquare, 
  History,
  ShoppingCart,
  RefreshCw,
  Wifi,
  WifiOff
} from "lucide-react";

// Navigation items
const navigationItems = [
  { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
  { id: 'inventory', label: 'Inventário', icon: Package },
  { id: 'alerts', label: 'Alertas', icon: AlertTriangle },
  { id: 'most-used', label: 'Mais Utilizados', icon: TrendingUp },
  { id: 'approval', label: 'Aprovações', icon: CheckSquare },
  { id: 'movements', label: 'Movimentações', icon: History },
  { id: 'purchase', label: 'Requisições de Compra', icon: ShoppingCart },
];

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [isAuthenticated, setIsAuthenticated] = useReactState(false);
  const [isOnline, setIsOnline] = useState(navigator.onLine);

  useEffect(() => {
    const accounts = pca.getAllAccounts();
    setIsAuthenticated(accounts.length > 0);
  }, [setIsAuthenticated]);

  // Monitor connection status
  useEffect(() => {
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);

    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);

    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, []);

  if (!isAuthenticated) {
    return <LoginPage />;
  }

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h1 className="text-3xl font-bold">Dashboard de Controle de Estoque</h1>
              <div className="flex items-center gap-2">
                {isOnline ? (
                  <Badge className="bg-green-500 text-white">
                    <Wifi className="w-3 h-3 mr-1" />
                    Online
                  </Badge>
                ) : (
                  <Badge className="bg-red-500 text-white">
                    <WifiOff className="w-3 h-3 mr-1" />
                    Offline
                  </Badge>
                )}
              </div>
            </div>
            
            <DashboardStats />
            
            <div className="grid gap-6 lg:grid-cols-2">
              <StockAlerts />
              <MostUsedItems />
            </div>
          </div>
        );

      case 'inventory':
        return (
          <div className="space-y-6">
            <h1 className="text-3xl font-bold">Controle de Inventário</h1>
            <InventoryTable />
          </div>
        );

      case 'alerts':
        return (
          <div className="space-y-6">
            <h1 className="text-3xl font-bold">Alertas de Estoque</h1>
            <StockAlerts />
          </div>
        );

      case 'most-used':
        return (
          <div className="space-y-6">
            <h1 className="text-3xl font-bold">Itens Mais Utilizados</h1>
            <MostUsedItems />
          </div>
        );

      case 'approval':
        return (
          <div className="space-y-6">
            <h1 className="text-3xl font-bold">Aprovação de Requisições</h1>
            <ConsumptionApproval />
          </div>
        );

      case 'movements':
        return (
          <div className="space-y-6">
            <h1 className="text-3xl font-bold">Histórico de Movimentações</h1>
            <MovementHistory />
          </div>
        );

      case 'purchase':
        return (
          <div className="space-y-6">
            <h1 className="text-3xl font-bold">Requisições de Compra</h1>
            <PurchaseRequestManager />
          </div>
        );

      default:
        return (
          <div className="space-y-6">
            <h1 className="text-3xl font-bold">Dashboard de Controle de Estoque</h1>
            <DashboardStats />
          </div>
        );
    }
  };

  return (
    <ThemeProvider defaultTheme="system" storageKey="stock-dashboard-theme">
      <div className="flex h-screen bg-background">
        {/* Sidebar com ThemeToggle */}
        <Sidebar currentPage={activeTab} onPageChange={setActiveTab} />

        {/* Main Content */}
        <div className="flex-1 overflow-auto">
          <div className="p-6">
            {!isOnline && (
              <Card className="mb-6 border-orange-200 bg-orange-50 dark:border-orange-800 dark:bg-orange-950/30">
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 text-orange-700 dark:text-orange-300">
                    <WifiOff className="h-5 w-5" />
                    <span className="font-medium">
                      Você está offline. Algumas funcionalidades podem estar limitadas.
                    </span>
                  </div>
                </CardContent>
              </Card>
            )}
            {renderContent()}
          </div>
        </div>
      </div>
      <Toaster />
    </ThemeProvider>
  );
}

export default App;

