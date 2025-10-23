/* eslint-disable @typescript-eslint/no-explicit-any */
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Package, AlertTriangle, TrendingUp, Warehouse, RefreshCw } from "lucide-react";
import { useDashboardStats } from "@/hooks/useDashboard";
import { Button } from "@/components/ui/button";

export const DashboardStats = () => {
  type DashboardStatsType = {
    inventory?: {
      total_items?: number;
      critical_items?: number;
      low_stock_items?: number;
      total_stock_value?: number;
      alert_percentage?: number;
    };
    movements?: {
      net_movement?: number;
      monthly_entries?: number;
      monthly_exits?: number;
    };
    requests?: {
      pending_consumption?: number;
      urgent_consumption?: number;
      open_purchase_requests?: number;
    };
  };
  const { data: stats, loading, error, refetch } = useDashboardStats() as { data: DashboardStatsType, loading: boolean, error: any, refetch: () => void };

  if (loading && !stats) {
    return (
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Card key={i}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <Skeleton className="h-4 w-24" />
              <Skeleton className="h-4 w-4" />
            </CardHeader>
            <CardContent>
              <Skeleton className="h-8 w-16 mb-2" />
              <Skeleton className="h-3 w-32" />
            </CardContent>
          </Card>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <Card className="col-span-full">
        <CardContent className="p-6 text-center">
          <AlertTriangle className="h-12 w-12 mx-auto mb-4 text-destructive" />
          <p className="text-muted-foreground mb-4">Erro ao carregar estatísticas</p>
          <Button onClick={refetch} variant="outline">
            <RefreshCw className="h-4 w-4 mr-2" />
            Tentar Novamente
          </Button>
        </CardContent>
      </Card>
    );
  }

  if (!stats) return null;

  const dashboardStats = [
    {
      title: "Total de Itens",
      value: stats.inventory?.total_items?.toString() || "0",
      icon: Package,
      description: "Produtos cadastrados",
      variant: "default" as const,
      trend: null
    },
    {
      title: "Estoque Crítico",
      value: stats.inventory?.critical_items?.toString() || "0",
      icon: AlertTriangle,
      description: "Itens sem estoque",
      variant: "destructive" as const,
      trend: stats.inventory?.critical_items > 0 ? "up" : null
    },
    {
      title: "Estoque Baixo",
      value: stats.inventory?.low_stock_items?.toString() || "0",
      icon: TrendingUp,
      description: "Abaixo do mínimo",
      variant: "warning" as const,
      trend: stats.inventory?.low_stock_items > 0 ? "up" : null
    },
    {
      title: "Valor Total",
      value: stats.inventory?.total_stock_value?.toLocaleString() || "0",
      icon: Warehouse,
      description: "Unidades em estoque",
      variant: "success" as const,
      trend: stats.movements?.net_movement > 0 ? "up" : stats.movements?.net_movement < 0 ? "down" : null
    }
  ];

  const getVariantClasses = (variant: string) => {
    switch (variant) {
      case 'warning':
        return 'border-yellow-200 bg-yellow-50 dark:border-yellow-800 dark:bg-yellow-950/30';
      case 'destructive':
        return 'border-red-200 bg-red-50 dark:border-red-800 dark:bg-red-950/30';
      case 'success':
        return 'border-green-200 bg-green-50 dark:border-green-800 dark:bg-green-950/30';
      default:
        return 'border-blue-200 bg-blue-50 dark:border-blue-800 dark:bg-blue-950/30';
    }
  };

  const getIconClasses = (variant: string) => {
    switch (variant) {
      case 'warning':
        return 'text-yellow-600 dark:text-yellow-400';
      case 'destructive':
        return 'text-red-600 dark:text-red-400';
      case 'success':
        return 'text-green-600 dark:text-green-400';
      default:
        return 'text-blue-600 dark:text-blue-400';
    }
  };

  const getTrendIcon = (trend: string | null) => {
    if (!trend) return null;
    return trend === 'up' ? '↗️' : '↘️';
  };

  return (
    <div className="space-y-4">
      {/* Alert Percentage */}
      {stats.inventory?.alert_percentage > 0 && (
        <Card className="border-amber-200 bg-amber-50 dark:border-amber-800 dark:bg-amber-950/30">
          <CardContent className="p-4">
            <div className="flex items-center gap-2">
              <AlertTriangle className="h-5 w-5 text-amber-600" />
              <span className="text-sm font-medium">
                {stats.inventory.alert_percentage.toFixed(1)}% dos itens precisam de atenção
              </span>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Main Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {dashboardStats.map((stat) => {
          const Icon = stat.icon;
          const trend = getTrendIcon(stat.trend);
          
          return (
            <Card 
              key={stat.title} 
              className={`${getVariantClasses(stat.variant)} transition-all hover:shadow-md cursor-pointer`}
            >
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">{stat.title}</CardTitle>
                <div className="flex items-center gap-1">
                  {trend && <span className="text-xs">{trend}</span>}
                  <Icon className={`h-4 w-4 ${getIconClasses(stat.variant)}`} />
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stat.value}</div>
                <p className="text-xs text-muted-foreground">{stat.description}</p>
                {loading && (
                  <div className="flex items-center gap-1 mt-1">
                    <RefreshCw className="h-3 w-3 animate-spin" />
                    <span className="text-xs text-muted-foreground">Atualizando...</span>
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Additional Stats */}
      {/* {stats.requests && (
        <div className="grid gap-4 md:grid-cols-3">
          <Card className="border-purple-200 bg-purple-50 dark:border-purple-800 dark:bg-purple-950/30">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-purple-700 dark:text-purple-300">
                    Requisições Pendentes
                  </p>
                  <p className="text-2xl font-bold text-purple-900 dark:text-purple-100">
                    {stats.requests.pending_consumption}
                  </p>
                </div>
                <Package className="h-8 w-8 text-purple-600 dark:text-purple-400" />
              </div>
            </CardContent>
          </Card>

          <Card className="border-orange-200 bg-orange-50 dark:border-orange-800 dark:bg-orange-950/30">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-orange-700 dark:text-orange-300">
                    Requisições Urgentes
                  </p>
                  <p className="text-2xl font-bold text-orange-900 dark:text-orange-100">
                    {stats.requests.urgent_consumption}
                  </p>
                </div>
                <AlertTriangle className="h-8 w-8 text-orange-600 dark:text-orange-400" />
              </div>
            </CardContent>
          </Card>

          <Card className="border-indigo-200 bg-indigo-50 dark:border-indigo-800 dark:bg-indigo-950/30">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-indigo-700 dark:text-indigo-300">
                    RCs Abertas
                  </p>
                  <p className="text-2xl font-bold text-indigo-900 dark:text-indigo-100">
                    {stats.requests.open_purchase_requests}
                  </p>
                </div>
                <TrendingUp className="h-8 w-8 text-indigo-600 dark:text-indigo-400" />
              </div>
            </CardContent>
          </Card>
        </div>
      )} */}

      {/* Movement Stats */}
      {stats.movements && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Movimentações do Mês</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid gap-4 md:grid-cols-3">
              <div className="text-center">
                <p className="text-2xl font-bold text-green-600">
                  {stats.movements.monthly_entries}
                </p>
                <p className="text-sm text-muted-foreground">Entradas</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-red-600">
                  {stats.movements.monthly_exits}
                </p>
                <p className="text-sm text-muted-foreground">Saídas</p>
              </div>
              <div className="text-center">
                <p className={`text-2xl font-bold ${
                  stats.movements.net_movement >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {stats.movements.net_movement >= 0 ? '+' : ''}{stats.movements.net_movement}
                </p>
                <p className="text-sm text-muted-foreground">Saldo</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

