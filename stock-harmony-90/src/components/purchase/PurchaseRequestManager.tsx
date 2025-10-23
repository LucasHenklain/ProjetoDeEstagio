import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { 
  Plus, 
  ShoppingCart, 
  Package, 
  DollarSign,
  Calendar,
  Building2,
  AlertCircle,
  CheckCircle,
  XCircle,
  FileText
} from "lucide-react";
import { purchaseRequests } from "@/data/consumption";
import { inventoryData } from "@/data/inventory";
import { useToast } from "@/hooks/use-toast";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

export const PurchaseRequestManager = () => {
  const [requests, setRequests] = useState(purchaseRequests);
  const [searchTerm, setSearchTerm] = useState("");
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const { toast } = useToast();

  // Get items that need purchase requests (critical stock)
  const criticalItems = inventoryData.filter(item => 
    item.estAtual <= item.estMinimo && 
    !requests.some(req => req.codigo === item.codigo && req.status === 'open')
  );

  const filteredRequests = requests.filter(request =>
    request.codigo.toLowerCase().includes(searchTerm.toLowerCase()) ||
    request.descricao.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (request.fornecedor && request.fornecedor.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'open':
        return (
          <Badge className="bg-blue-500 hover:bg-blue-600 text-white">
            <AlertCircle className="w-3 h-3 mr-1" />
            ABERTA
          </Badge>
        );
      case 'closed':
        return (
          <Badge className="bg-green-500 hover:bg-green-600 text-white">
            <CheckCircle className="w-3 h-3 mr-1" />
            FECHADA
          </Badge>
        );
      case 'cancelled':
        return (
          <Badge className="bg-red-500 hover:bg-red-600 text-white">
            <XCircle className="w-3 h-3 mr-1" />
            CANCELADA
          </Badge>
        );
      default:
        return null;
    }
  };

  const createPurchaseRequest = (item: any) => {
    const newRequest = {
      id: `RC-2024-${String(requests.length + 1).padStart(3, '0')}`,
      codigo: item.codigo,
      descricao: item.descricao,
      quantidade: Math.max(item.estMinimo * 2, 50),
      status: 'open' as const,
      dataAbertura: new Date().toISOString().split('T')[0],
      justificativa: `Estoque crítico - ${item.estAtual} unidades restantes (mínimo: ${item.estMinimo})`
    };
    
    setRequests(prev => [...prev, newRequest]);
    toast({
      title: "RC Criada",
      description: `Requisição de Compra ${newRequest.id} criada com sucesso.`,
      className: "bg-gradient-to-r from-green-500 to-green-600 text-white border-0"
    });
  };

  const openCount = requests.filter(r => r.status === 'open').length;
  const totalValue = requests
    .filter(r => r.status === 'open' && r.valorEstimado)
    .reduce((sum, r) => sum + (r.valorEstimado || 0), 0);

  return (
    <div className="space-y-6">
      {/* Header Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card className="bg-gradient-to-r from-blue-500 to-blue-600 text-white border-0">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-100 text-sm">RCs Abertas</p>
                <p className="text-2xl font-bold">{openCount}</p>
              </div>
              <ShoppingCart className="h-8 w-8 text-blue-200" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-r from-green-500 to-green-600 text-white border-0">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-green-100 text-sm">Valor Total</p>
                <p className="text-2xl font-bold">R$ {totalValue.toLocaleString('pt-BR')}</p>
              </div>
              <DollarSign className="h-8 w-8 text-green-200" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-r from-orange-500 to-orange-600 text-white border-0">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-orange-100 text-sm">Itens Críticos</p>
                <p className="text-2xl font-bold">{criticalItems.length}</p>
              </div>
              <AlertCircle className="h-8 w-8 text-orange-200" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-r from-purple-500 to-purple-600 text-white border-0">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-purple-100 text-sm">Fechadas</p>
                <p className="text-2xl font-bold">{requests.filter(r => r.status === 'closed').length}</p>
              </div>
              <CheckCircle className="h-8 w-8 text-purple-200" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Critical Items Alert */}
      {criticalItems.length > 0 && (
        <Card className="border-red-200 bg-red-50 dark:border-red-800 dark:bg-red-950/30">
          <CardHeader>
            <CardTitle className="text-red-700 dark:text-red-300 flex items-center gap-2">
              <AlertCircle className="h-5 w-5" />
              Itens Críticos Precisam de RC ({criticalItems.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid gap-3">
              {criticalItems.slice(0, 3).map((item) => (
                <div key={item.codigo} className="flex items-center justify-between p-3 bg-white dark:bg-gray-800 rounded-lg">
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <span className="font-semibold">{item.codigo}</span>
                      <Badge variant="destructive" className="text-xs">
                        {item.estAtual}/{item.estMinimo}
                      </Badge>
                    </div>
                    <p className="text-sm text-muted-foreground truncate">{item.descricao}</p>
                  </div>
                  <Button
                    size="sm"
                    onClick={() => createPurchaseRequest(item)}
                    className="bg-blue-500 hover:bg-blue-600 text-white"
                  >
                    <Plus className="h-4 w-4 mr-1" />
                    Criar RC
                  </Button>
                </div>
              ))}
              {criticalItems.length > 3 && (
                <p className="text-sm text-center text-muted-foreground">
                  +{criticalItems.length - 3} itens críticos adicionais
                </p>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Search and Controls */}
      <Card>
        <CardContent className="p-4">
          <div className="flex flex-col sm:flex-row gap-4 items-center">
            <Input
              placeholder="Buscar RCs por código, descrição, fornecedor..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="flex-1"
            />
            <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
              <DialogTrigger asChild>
                <Button className="bg-gradient-to-r from-blue-500 to-blue-600 text-white border-0">
                  <Plus className="h-4 w-4 mr-2" />
                  Nova RC
                </Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Criar Nova Requisição de Compra</DialogTitle>
                  <DialogDescription>
                    Preencha os dados para criar uma nova RC
                  </DialogDescription>
                </DialogHeader>
                {/* TODO: Add form here */}
              </DialogContent>
            </Dialog>
          </div>
        </CardContent>
      </Card>

      {/* Purchase Requests List */}
      <div className="space-y-4">
        {filteredRequests.length === 0 ? (
          <Card>
            <CardContent className="py-8 text-center">
              <FileText className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <p className="text-muted-foreground">Nenhuma RC encontrada</p>
            </CardContent>
          </Card>
        ) : (
          filteredRequests.map((request) => (
            <Card key={request.id} className="transition-all hover:shadow-lg">
              <CardHeader className="pb-3">
                <div className="flex items-start justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center gap-3">
                      <CardTitle className="text-lg font-semibold">{request.id}</CardTitle>
                      {getStatusBadge(request.status)}
                    </div>
                    <div className="flex items-center gap-4 text-sm text-muted-foreground">
                      <div className="flex items-center gap-1">
                        <Calendar className="h-4 w-4" />
                        {new Date(request.dataAbertura).toLocaleDateString('pt-BR')}
                      </div>
                      {request.fornecedor && (
                        <div className="flex items-center gap-1">
                          <Building2 className="h-4 w-4" />
                          {request.fornecedor}
                        </div>
                      )}
                    </div>
                  </div>
                  
                  {request.valorEstimado && (
                    <div className="text-right">
                      <p className="text-sm text-muted-foreground">Valor Estimado</p>
                      <p className="text-xl font-bold text-green-600">
                        R$ {request.valorEstimado.toLocaleString('pt-BR')}
                      </p>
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
                </div>

                {/* Justification */}
                <div className="p-3 bg-blue-50 dark:bg-blue-950/30 rounded-lg">
                  <div className="flex items-start gap-2">
                    <FileText className="h-4 w-4 mt-0.5 text-blue-600" />
                    <div>
                      <p className="text-sm font-medium text-blue-700 dark:text-blue-300">Justificativa</p>
                      <p className="text-sm text-blue-900 dark:text-blue-100 mt-1">{request.justificativa}</p>
                    </div>
                  </div>
                </div>

                {request.observacao && (
                  <div className="p-3 bg-amber-50 dark:bg-amber-950/30 rounded-lg">
                    <div className="flex items-start gap-2">
                      <AlertCircle className="h-4 w-4 mt-0.5 text-amber-600" />
                      <div>
                        <p className="text-sm font-medium text-amber-700 dark:text-amber-300">Observação</p>
                        <p className="text-sm text-amber-900 dark:text-amber-100 mt-1">{request.observacao}</p>
                      </div>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          ))
        )}
      </div>
    </div>
  );
};