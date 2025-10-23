import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { TrendingUp, RefreshCw, AlertTriangle, Package, ShoppingCart } from "lucide-react";
import { useMostUsedItems, useCreatePurchaseRequest } from "@/hooks/useDashboard";
import { useToast } from "@/hooks/use-toast";

interface MostUsedItem {
  id: number;
  codigo: string;
  descricao: string;
  est_atual: number;
  est_minimo: number;
  est_inicial: number;
  localizacao: string;
  total_saidas: number;
  usage_percentage: number;
  days_analyzed: number;
  needs_restock: boolean;
}

export const MostUsedItems = () => {
  const { data: itemsData, loading, error, refetch } = useMostUsedItems(10, 30);
  const { mutate: createPurchaseRequest, loading: creatingPR } = useCreatePurchaseRequest();
  const { toast } = useToast();

  const handleCreatePurchaseRequest = async (item: MostUsedItem) => {
    try {
      const suggestedQuantity = Math.max(item.est_minimo * 2, item.total_saidas);
      
      await createPurchaseRequest({
        item_id: item.id,
        quantidade_solicitada: suggestedQuantity,
        justificativa: `Item muito utilizado - ${item.total_saidas} saídas nos últimos ${item.days_analyzed} dias. Uso: ${item.usage_percentage}%`,
        urgente: item.needs_restock && item.est_atual <= item.est_minimo,
        observacao: `Gerado a partir da análise de itens mais utilizados`
      });
      
      toast({
        title: "Requisição de Compra Criada",
        description: `RC criada para ${item.codigo} - Quantidade: ${suggestedQuantity}`,
        className: "bg-gradient-to-r from-green-500 to-green-600 text-white border-0"
      });
    } catch (error) {
      console.error('Error creating purchase request:', error);
    }
  };

  const getUsageLevel = (percentage: number) => {
    if (percentage >= 70) return { 
      label: 'Alto', 
      color: 'bg-red-500', 
      textColor: 'text-red-600',
      bgColor: 'bg-red-50 dark:bg-red-950/30'
    };
    if (percentage >= 40) return { 
      label: 'Médio', 
      color: 'bg-yellow-500', 
      textColor: 'text-yellow-600',
      bgColor: 'bg-yellow-50 dark:bg-yellow-950/30'
    };
    return { 
      label: 'Baixo', 
      color: 'bg-green-500', 
      textColor: 'text-green-600',
      bgColor: 'bg-green-50 dark:bg-green-950/30'
    };
  };

  if (loading && !itemsData) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-primary" />
            <Skeleton className="h-6 w-48" />
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex-1 space-y-1">
                    <div className="flex items-center gap-2">
                      <Skeleton className="h-4 w-16" />
                      <Skeleton className="h-5 w-12" />
                    </div>
                    <Skeleton className="h-3 w-48" />
                  </div>
                  <div className="text-right space-y-1">
                    <Skeleton className="h-5 w-12" />
                    <Skeleton className="h-3 w-16" />
                  </div>
                </div>
                <Skeleton className="h-2 w-full" />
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
            <TrendingUp className="h-5 w-5 text-destructive" />
            Erro ao Carregar Dados
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <AlertTriangle className="h-12 w-12 mx-auto mb-4 text-destructive" />
            <p className="text-muted-foreground mb-4">Não foi possível carregar os itens mais utilizados</p>
            <Button onClick={refetch} variant="outline">
              <RefreshCw className="h-4 w-4 mr-2" />
              Tentar Novamente
            </Button>
          </div>
        </CardContent>
      </Card>
    );
  }

  const items = (itemsData as { most_used_items?: MostUsedItem[] })?.most_used_items || [];
  const daysAnalyzed = (itemsData as { period_days?: number })?.period_days || 30;

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-primary" />
            Itens Mais Utilizados
            {loading && <RefreshCw className="h-4 w-4 animate-spin text-muted-foreground" />}
          </CardTitle>
          <Badge variant="outline" className="text-xs">
            Últimos {daysAnalyzed} dias
          </Badge>
        </div>
      </CardHeader>
      
      <CardContent>
        <div className="space-y-4">
          {items.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              <Package className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>Nenhum dado de uso disponível</p>
              <p className="text-sm">Dados serão exibidos após movimentações de estoque</p>
            </div>
          ) : (
            items.map((item, index) => {
              const usageLevel = getUsageLevel(item.usage_percentage);
              const needsAttention = item.needs_restock || item.est_atual <= item.est_minimo;
              
              return (
                <div 
                  key={item.id} 
                  className={`space-y-3 p-3 rounded-lg border transition-all hover:shadow-sm ${
                    needsAttention ? 'border-orange-200 bg-orange-50 dark:border-orange-800 dark:bg-orange-950/30' : 
                    'border-border'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="text-xs text-muted-foreground">#{index + 1}</span>
                        <span className="font-medium text-sm">{item.codigo}</span>
                        <Badge 
                          variant="outline" 
                          className={`text-xs ${usageLevel.color.replace('bg-', 'border-')} ${usageLevel.textColor}`}
                        >
                          {usageLevel.label}
                        </Badge>
                        {needsAttention && (
                          <Badge className="bg-orange-500 text-white text-xs">
                            <AlertTriangle className="w-3 h-3 mr-1" />
                            Atenção
                          </Badge>
                        )}
                      </div>
                      <p className="text-xs text-muted-foreground truncate" title={item.descricao}>
                        {item.descricao}
                      </p>
                    </div>
                    
                    <div className="text-right ml-4">
                      <div className="text-sm font-semibold">{item.total_saidas}</div>
                      <div className="text-xs text-muted-foreground">saídas</div>
                    </div>
                  </div>
                  
                  {/* Usage Progress */}
                  <div className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span>Uso: {item.usage_percentage}%</span>
                      <span>Atual: {item.est_atual} | Mín: {item.est_minimo}</span>
                    </div>
                    <Progress 
                      value={item.usage_percentage} 
                      className="h-2"
                    />
                  </div>
                  
                  {/* Stock Status */}
                  <div className="flex items-center justify-between text-xs">
                    <div className="flex items-center gap-4">
                      <span>Local: <strong>{item.localizacao}</strong></span>
                      <span className={`font-medium ${
                        item.est_atual === 0 ? 'text-red-600' :
                        item.est_atual <= item.est_minimo ? 'text-orange-600' : 'text-green-600'
                      }`}>
                        Estoque: {item.est_atual}
                      </span>
                    </div>
                    
                    {needsAttention && (
                      <Button 
                        size="sm" 
                        variant="outline"
                        onClick={() => handleCreatePurchaseRequest(item)}
                        disabled={creatingPR}
                        className="h-6 px-2 text-xs"
                      >
                        {creatingPR ? (
                          <RefreshCw className="h-3 w-3 animate-spin" />
                        ) : (
                          <>
                            <ShoppingCart className="h-3 w-3 mr-1" />
                            RC
                          </>
                        )}
                      </Button>
                    )}
                  </div>
                  
                  {/* Usage Trend Indicator */}
                  {item.usage_percentage > 0 && (
                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                      <div className={`w-2 h-2 rounded-full ${usageLevel.color}`}></div>
                      <span>
                        Média de {(item.total_saidas / daysAnalyzed).toFixed(1)} saídas/dia
                      </span>
                      {item.est_atual > 0 && item.total_saidas > 0 && (
                        <span>
                          • Duração estimada: {Math.ceil(item.est_atual / (item.total_saidas / daysAnalyzed))} dias
                        </span>
                      )}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>
        
        {items.length > 0 && (
          <div className="mt-4 pt-4 border-t text-center">
            <p className="text-xs text-muted-foreground">
              Análise baseada em {daysAnalyzed} dias de movimentações
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

