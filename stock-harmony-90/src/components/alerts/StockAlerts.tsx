import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { AlertTriangle, Package, ShoppingCart, RefreshCw, CheckCircle } from "lucide-react";
import { useInventoryAlerts, useCreatePurchaseRequest, useAutoGeneratePurchaseRequests } from "@/hooks/useDashboard";
import { useToast } from "@/hooks/use-toast";

interface AlertItem {
  id: number;
  codigo: string;
  descricao: string;
  est_atual: number;
  est_minimo: number;
  localizacao: string;
  alert_level: 'zerado' | 'critico' | 'baixo';
  data_criacao: string;
  item_codigo?: string;
  item_descricao?: string;
  item_localizacao?: string;
}

export const StockAlerts = () => {
  const { data: alertsData, loading, error, refetch } = useInventoryAlerts();
  const { mutate: createPurchaseRequest, loading: creatingPR } = useCreatePurchaseRequest();
  const { mutate: autoGeneratePRs, loading: autoGenerating } = useAutoGeneratePurchaseRequests();
  const { toast } = useToast();

  const handleCreatePurchaseRequest = async (item: AlertItem) => {
    try {
      const suggestedQuantity = Math.max(item.est_minimo * 2, 10); // Suggest double minimum or 10, whichever is higher
      
      await createPurchaseRequest({
        item_id: item.id,
        quantidade_solicitada: suggestedQuantity,
        justificativa: `Estoque crítico - Item: ${item.codigo}. Estoque atual: ${item.est_atual}, Mínimo: ${item.est_minimo}`,
        urgente: item.alert_level === 'zerado',
        observacao: `Gerado automaticamente devido ao alerta de estoque ${item.alert_level}`
      });
      
      // Refresh alerts after creating PR
      refetch();
    } catch (error) {
      console.error('Error creating purchase request:', error);
    }
  };

  const handleAutoGenerateAll = async () => {
    try {
      await autoGeneratePRs({});
      refetch();
    } catch (error) {
      console.error('Error auto-generating purchase requests:', error);
    }
  };

  const getCriticalityBadge = (alertLevel: string) => {
    switch (alertLevel) {
      case 'zerado':
        return { 
          label: 'SEM ESTOQUE', 
          variant: 'destructive', 
          icon: AlertTriangle,
          bgClass: 'bg-red-500 hover:bg-red-600 text-white'
        };
      case 'critico':
        return { 
          label: 'CRÍTICO', 
          variant: 'warning', 
          icon: AlertTriangle,
          bgClass: 'bg-orange-500 hover:bg-orange-600 text-white'
        };
      case 'baixo':
        return { 
          label: 'BAIXO', 
          variant: 'secondary', 
          icon: Package,
          bgClass: 'bg-yellow-500 hover:bg-yellow-600 text-white'
        };
      default:
        return { 
          label: 'NORMAL', 
          variant: 'success', 
          icon: Package,
          bgClass: 'bg-green-500 hover:bg-green-600 text-white'
        };
    }
  };

  const getItemPriority = (alertLevel: string) => {
    const priorities = { zerado: 3, critico: 2, baixo: 1 };
    return priorities[alertLevel as keyof typeof priorities] || 0;
  };

  if (loading && !alertsData) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-warning" />
            <Skeleton className="h-6 w-48" />
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-start gap-3 flex-1">
                  <Skeleton className="h-5 w-5 mt-0.5" />
                  <div className="flex-1 space-y-2">
                    <div className="flex items-center gap-2">
                      <Skeleton className="h-4 w-16" />
                      <Skeleton className="h-6 w-20" />
                    </div>
                    <Skeleton className="h-4 w-64" />
                    <div className="flex items-center gap-4">
                      <Skeleton className="h-4 w-16" />
                      <Skeleton className="h-4 w-16" />
                      <Skeleton className="h-4 w-24" />
                    </div>
                  </div>
                </div>
                <Skeleton className="h-8 w-20" />
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-destructive" />
            Erro ao Carregar Alertas
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <AlertTriangle className="h-12 w-12 mx-auto mb-4 text-destructive" />
            <p className="text-muted-foreground mb-4">Não foi possível carregar os alertas de estoque</p>
            <Button onClick={refetch} variant="outline">
              <RefreshCw className="h-4 w-4 mr-2" />
              Tentar Novamente
            </Button>
          </div>
        </CardContent>
      </Card>
    );
  }

  const alerts = (alertsData as { alerts: AlertItem[] } | undefined)?.alerts || [];
  const sortedAlerts = [...alerts].sort((a, b) => 
    getItemPriority(b.alert_level) - getItemPriority(a.alert_level)
  );

  const criticalCount = alerts.filter(item => item.alert_level === 'zerado').length;
  const warningCount = alerts.filter(item => item.alert_level === 'critico').length;
  const lowCount = alerts.filter(item => item.alert_level === 'baixo').length;

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-warning" />
            Alertas de Estoque ({alerts.length})
            {loading && <RefreshCw className="h-4 w-4 animate-spin text-muted-foreground" />}
          </CardTitle>
          
          {alerts.length > 0 && (
            <Button 
              onClick={handleAutoGenerateAll}
              disabled={autoGenerating}
              className="bg-blue-500 hover:bg-blue-600 text-white"
            >
              {autoGenerating ? (
                <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <ShoppingCart className="h-4 w-4 mr-2" />
              )}
              Gerar RCs Automáticas
            </Button>
          )}
        </div>
        
        {/* Alert Summary */}
        {alerts.length > 0 && (
          <div className="flex gap-4 mt-4">
            {criticalCount > 0 && (
              <div className="flex items-center gap-2 text-sm">
                <div className="w-3 h-3 bg-red-500 rounded-full"></div>
                <span>{criticalCount} sem estoque</span>
              </div>
            )}
            {warningCount > 0 && (
              <div className="flex items-center gap-2 text-sm">
                <div className="w-3 h-3 bg-orange-500 rounded-full"></div>
                <span>{warningCount} críticos</span>
              </div>
            )}
            {lowCount > 0 && (
              <div className="flex items-center gap-2 text-sm">
                <div className="w-3 h-3 bg-yellow-500 rounded-full"></div>
                <span>{lowCount} baixos</span>
              </div>
            )}
          </div>
        )}
      </CardHeader>
      
      <CardContent>
        <div className="space-y-4">
          {alerts.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              <CheckCircle className="h-12 w-12 mx-auto mb-4 text-green-500" />
              <p className="text-lg font-medium text-green-600 mb-2">Tudo em ordem!</p>
              <p>Nenhum alerta de estoque no momento</p>
            </div>
          ) : (
            sortedAlerts.map((item) => {
              const criticality = getCriticalityBadge(item.alert_level);
              const Icon = criticality.icon;
              const percentage = item.est_minimo > 0 ? (item.est_atual / item.est_minimo) * 100 : 0;

              // Prioriza campos do backend se existirem
              const codigo = item.codigo ?? item.item_codigo;
              const descricao = item.descricao ?? item.item_descricao;
              const localizacao = item.localizacao ?? item.item_localizacao;

              return (
                <div 
                  key={item.id} 
                  className={`flex items-center justify-between p-4 border rounded-lg hover:shadow-sm transition-all ${
                    item.alert_level === 'zerado' ? 'border-red-200 bg-red-50 dark:border-red-800 dark:bg-red-950/30' :
                    item.alert_level === 'critico' ? 'border-orange-200 bg-orange-50 dark:border-orange-800 dark:bg-orange-950/30' :
                    'border-yellow-200 bg-yellow-50 dark:border-yellow-800 dark:bg-yellow-950/30'
                  }`}
                >
                  <div className="flex items-start gap-3 flex-1">
                    <Icon className={`h-5 w-5 mt-0.5 ${
                      item.alert_level === 'zerado' ? 'text-red-600' :
                      item.alert_level === 'critico' ? 'text-orange-600' : 'text-yellow-600'
                    }`} />

                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-medium">{codigo}</span>
                        <Badge className={criticality.bgClass}>
                          {criticality.label}
                        </Badge>
                        {percentage < 50 && (
                          <Badge variant="outline" className="text-xs">
                            {percentage.toFixed(0)}% do mínimo
                          </Badge>
                        )}
                      </div>

                      <p className="text-sm text-muted-foreground truncate mb-2" title={descricao}>
                        {descricao}
                      </p>

                      <div className="flex items-center gap-4 text-sm">
                        <span className={`font-semibold ${
                          item.est_atual === 0 ? 'text-red-600' : 'text-orange-600'
                        }`}>
                          Atual: {item.est_atual}
                        </span>
                        <span>Mínimo: <strong>{item.est_minimo}</strong></span>
                        <span>Local: <strong>{localizacao}</strong></span>
                      </div>

                      {/* Progress bar for stock level */}
                      <div className="mt-2">
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div 
                            className={`h-2 rounded-full transition-all ${
                              percentage === 0 ? 'bg-red-500' :
                              percentage < 50 ? 'bg-orange-500' : 'bg-yellow-500'
                            }`}
                            style={{ width: `${Math.min(percentage, 100)}%` }}
                          ></div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="flex flex-col gap-2 ml-4">
                    <Button 
                      size="sm" 
                      onClick={() => handleCreatePurchaseRequest(item)}
                      disabled={creatingPR}
                      className="bg-primary hover:bg-primary/90"
                    >
                      {creatingPR ? (
                        <RefreshCw className="h-4 w-4 mr-1 animate-spin" />
                      ) : (
                        <ShoppingCart className="h-4 w-4 mr-1" />
                      )}
                      Solicitar RC
                    </Button>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </CardContent>
    </Card>
  );
};

