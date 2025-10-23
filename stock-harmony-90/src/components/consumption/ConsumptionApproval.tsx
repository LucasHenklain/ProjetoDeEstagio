import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { 
  Check, 
  X, 
  Clock, 
  AlertTriangle, 
  ExternalLink, 
  Package,
  User,
  Calendar,
  MapPin,
  FileText,
  RefreshCw
} from "lucide-react";
import { 
  usePendingConsumptionRequests, 
  useUrgentConsumptionRequests,
  useApproveConsumptionRequest,
  useRejectConsumptionRequest 
} from "@/hooks/useDashboard";
import { usePaginatedApi } from "@/hooks/useApi";
import { consumptionApi } from "@/services/api";
import { useToast } from "@/hooks/use-toast";

interface ConsumptionRequest {
  id: number;
  item_id: number;
  codigo: string;
  descricao: string;
  quantidade: number;
  solicitante: string;
  data_requisicao: string;
  status: 'pending' | 'approved' | 'rejected';
  urgente: boolean;
  chamado?: string;
  ordem_servico?: string;
  observacao?: string;
  localizacao: string;
  justificativa?: string;
}

export const ConsumptionApproval = () => {
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState<'all' | 'pending' | 'approved' | 'rejected'>('all');
  const { toast } = useToast();

  // Get pending and urgent requests for stats
  const { data: pendingData } = usePendingConsumptionRequests() as { data?: { total: number } };
  const { data: urgentData } = useUrgentConsumptionRequests() as { data?: { total: number } };

  // Get all requests with pagination and filters
  const {
    data: requests,
    pagination,
    loading,
    error,
    search,
    filter,
    goToPage,
    refetch
  } = usePaginatedApi(
    consumptionApi.getRequests,
    { page: 1, per_page: 20 },
    {
      onError: (error) => {
        toast({
          title: "Erro ao carregar requisições",
          description: error.message,
          variant: "destructive"
        });
      }
    }
  );

  // Mutation hooks for approve/reject
  const { mutate: approveRequest, loading: approving } = useApproveConsumptionRequest();
  const { mutate: rejectRequest, loading: rejecting } = useRejectConsumptionRequest();

  // Handle search with debounce
  useEffect(() => {
    const timer = setTimeout(() => {
      if (searchTerm !== undefined) {
        search(searchTerm);
      }
    }, 500);

    return () => clearTimeout(timer);
  }, [searchTerm, search]);

  // Handle status filter
  useEffect(() => {
    if (statusFilter !== "all") {
      filter({ status: statusFilter });
    } else {
      filter({ status: undefined });
    }
  }, [statusFilter, filter]);

  const handleApprove = async (request: ConsumptionRequest) => {
    try {
      await approveRequest({ 
        id: request.id,
        data: {
          observacao_aprovacao: `Aprovado automaticamente via dashboard`
        }
      });
      refetch();
    } catch (error) {
      console.error('Error approving request:', error);
    }
  };

  const handleReject = async (request: ConsumptionRequest) => {
    try {
      await rejectRequest({ 
        id: request.id,
        data: {
          motivo_rejeicao: `Rejeitado via dashboard`
        }
      });
      refetch();
    } catch (error) {
      console.error('Error rejecting request:', error);
    }
  };

  const getStatusBadge = (status: string, urgent: boolean) => {
    switch (status) {
      case 'pending':
        return (
          <Badge className={`${urgent ? 'bg-red-500 hover:bg-red-600' : 'bg-yellow-500 hover:bg-yellow-600'} text-white`}>
            <Clock className="w-3 h-3 mr-1" />
            {urgent ? 'URGENTE' : 'PENDENTE'}
          </Badge>
        );
      case 'approved':
        return (
          <Badge className="bg-green-500 hover:bg-green-600 text-white">
            <Check className="w-3 h-3 mr-1" />
            APROVADO
          </Badge>
        );
      case 'rejected':
        return (
          <Badge className="bg-red-500 hover:bg-red-600 text-white">
            <X className="w-3 h-3 mr-1" />
            REJEITADO
          </Badge>
        );
      default:
        return null;
    }
  };

  const pendingCount = (pendingData as { total?: number })?.total || 0;
  const urgentCount = (urgentData as { total?: number })?.total || 0;
  const approvedCount = requests?.filter(r => r.status === 'approved').length || 0;

  if (error) {
    return (
      <Card>
        <CardContent className="p-6 text-center">
          <AlertTriangle className="h-12 w-12 mx-auto mb-4 text-destructive" />
          <p className="text-muted-foreground mb-4">Erro ao carregar requisições</p>
          <Button onClick={refetch} variant="outline">
            <RefreshCw className="h-4 w-4 mr-2" />
            Tentar Novamente
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header Stats */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card className="bg-gradient-to-r from-blue-500 to-blue-600 text-white border-0">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-100 text-sm">Total Pendentes</p>
                <p className="text-2xl font-bold">{pendingCount}</p>
              </div>
              <Clock className="h-8 w-8 text-blue-200" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-r from-red-500 to-red-600 text-white border-0">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-red-100 text-sm">Urgentes</p>
                <p className="text-2xl font-bold">{urgentCount}</p>
              </div>
              <AlertTriangle className="h-8 w-8 text-red-200" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-r from-green-500 to-green-600 text-white border-0">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-green-100 text-sm">Aprovadas Hoje</p>
                <p className="text-2xl font-bold">{approvedCount}</p>
              </div>
              <Check className="h-8 w-8 text-green-200" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="p-4">
          <div className="flex flex-col sm:flex-row gap-4">
            <Input
              placeholder="Buscar por código, descrição, solicitante, chamado..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="flex-1"
            />
            <div className="flex gap-2">
              <Button
                variant={statusFilter === 'all' ? 'default' : 'outline'}
                onClick={() => setStatusFilter('all')}
                size="sm"
              >
                Todos
              </Button>
              <Button
                variant={statusFilter === 'pending' ? 'default' : 'outline'}
                onClick={() => setStatusFilter('pending')}
                size="sm"
              >
                Pendentes
              </Button>
              <Button
                variant={statusFilter === 'approved' ? 'default' : 'outline'}
                onClick={() => setStatusFilter('approved')}
                size="sm"
              >
                Aprovados
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Requests List */}
      <div className="space-y-4">
        {loading && !requests?.length ? (
          // Loading skeleton
          Array.from({ length: 5 }).map((_, i) => (
            <Card key={i}>
              <CardHeader className="pb-3">
                <div className="flex items-start justify-between">
                  <div className="space-y-2">
                    <div className="flex items-center gap-3">
                      <Skeleton className="h-6 w-24" />
                      <Skeleton className="h-6 w-20" />
                    </div>
                    <div className="flex items-center gap-4">
                      <Skeleton className="h-4 w-32" />
                      <Skeleton className="h-4 w-24" />
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <Skeleton className="h-8 w-20" />
                    <Skeleton className="h-8 w-20" />
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <Skeleton className="h-20 w-full" />
              </CardContent>
            </Card>
          ))
        ) : requests?.length ? (
          requests.map((request) => (
            <Card key={request.id} className={`transition-all hover:shadow-lg ${
              request.urgente && request.status === 'pending' 
                ? 'border-red-200 bg-red-50 dark:border-red-800 dark:bg-red-950/30' 
                : ''
            }`}>
              <CardHeader className="pb-3">
                <div className="flex items-start justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center gap-3">
                      <CardTitle className="text-lg font-semibold">#{request.id}</CardTitle>
                      {getStatusBadge(request.status, request.urgente)}
                    </div>
                    <div className="flex items-center gap-4 text-sm text-muted-foreground">
                      <div className="flex items-center gap-1">
                        <User className="h-4 w-4" />
                        {request.solicitante}
                      </div>
                      <div className="flex items-center gap-1">
                        <Calendar className="h-4 w-4" />
                        {new Date(request.data_requisicao).toLocaleDateString('pt-BR')}
                      </div>
                    </div>
                  </div>
                  
                  {request.status === 'pending' && (
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        onClick={() => handleApprove(request)}
                        disabled={approving || rejecting}
                        className="bg-green-500 hover:bg-green-600 text-white"
                      >
                        {approving ? (
                          <RefreshCw className="h-4 w-4 mr-1 animate-spin" />
                        ) : (
                          <Check className="h-4 w-4 mr-1" />
                        )}
                        Aprovar
                      </Button>
                      <Button
                        size="sm"
                        variant="destructive"
                        onClick={() => handleReject(request)}
                        disabled={approving || rejecting}
                      >
                        {rejecting ? (
                          <RefreshCw className="h-4 w-4 mr-1 animate-spin" />
                        ) : (
                          <X className="h-4 w-4 mr-1" />
                        )}
                        Rejeitar
                      </Button>
                    </div>
                  )}
                </div>
              </CardHeader>
              
              <CardContent className="space-y-4">
                {/* Item Details */}
                <div className="bg-muted/50 rounded-lg p-4">
                  <div className="grid gap-3 md:grid-cols-2">
                    <div>
                      <p className="font-medium text-sm text-muted-foreground">ITEM</p>
                      <p className="font-semibold">{request.codigo}</p>
                      <p className="text-sm text-muted-foreground mt-1">{request.descricao}</p>
                    </div>
                    <div>
                      <p className="font-medium text-sm text-muted-foreground">QUANTIDADE</p>
                      <p className="font-semibold text-2xl text-primary">{request.quantidade}</p>
                    </div>
                  </div>
                  
                  <div className="flex items-center gap-1 mt-3 text-sm text-muted-foreground">
                    <MapPin className="h-4 w-4" />
                    <span>{request.localizacao}</span>
                  </div>
                </div>

                {/* Service Details */}
                <div className="grid gap-4 md:grid-cols-2">
                  {request.chamado && (
                    <div className="flex items-center justify-between p-3 bg-blue-50 dark:bg-blue-950/30 rounded-lg">
                      <div>
                        <p className="text-sm font-medium text-blue-700 dark:text-blue-300">Chamado ServiceNow</p>
                        <p className="font-semibold text-blue-900 dark:text-blue-100">{request.chamado}</p>
                      </div>
                      <Button size="sm" variant="outline" className="border-blue-200 text-blue-700 hover:bg-blue-100">
                        <ExternalLink className="h-4 w-4" />
                      </Button>
                    </div>
                  )}
                  
                  {request.ordem_servico && (
                    <div className="flex items-center justify-between p-3 bg-purple-50 dark:bg-purple-950/30 rounded-lg">
                      <div>
                        <p className="text-sm font-medium text-purple-700 dark:text-purple-300">Ordem de Serviço</p>
                        <p className="font-semibold text-purple-900 dark:text-purple-100">{request.ordem_servico}</p>
                      </div>
                      <Button size="sm" variant="outline" className="border-purple-200 text-purple-700 hover:bg-purple-100">
                        <ExternalLink className="h-4 w-4" />
                      </Button>
                    </div>
                  )}
                </div>

                {request.observacao && (
                  <div className="p-3 bg-amber-50 dark:bg-amber-950/30 rounded-lg">
                    <div className="flex items-start gap-2">
                      <FileText className="h-4 w-4 mt-0.5 text-amber-600" />
                      <div>
                        <p className="text-sm font-medium text-amber-700 dark:text-amber-300">Observação</p>
                        <p className="text-sm text-amber-900 dark:text-amber-100 mt-1">{request.observacao}</p>
                      </div>
                    </div>
                  </div>
                )}

                {request.justificativa && (
                  <div className="p-3 bg-gray-50 dark:bg-gray-950/30 rounded-lg">
                    <div className="flex items-start gap-2">
                      <FileText className="h-4 w-4 mt-0.5 text-gray-600" />
                      <div>
                        <p className="text-sm font-medium text-gray-700 dark:text-gray-300">Justificativa</p>
                        <p className="text-sm text-gray-900 dark:text-gray-100 mt-1">{request.justificativa}</p>
                      </div>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          ))
        ) : (
          <Card>
            <CardContent className="py-8 text-center">
              <Package className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <p className="text-muted-foreground">Nenhuma requisição encontrada</p>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Pagination */}
      {pagination.pages > 1 && (
        <div className="flex items-center justify-center space-x-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => goToPage(pagination.current_page - 1)}
            disabled={pagination.current_page <= 1}
          >
            Anterior
          </Button>
          
          <span className="text-sm text-muted-foreground">
            Página {pagination.current_page} de {pagination.pages}
          </span>

          <Button
            variant="outline"
            size="sm"
            onClick={() => goToPage(pagination.current_page + 1)}
            disabled={pagination.current_page >= pagination.pages}
          >
            Próxima
          </Button>
        </div>
      )}
    </div>
  );
};

