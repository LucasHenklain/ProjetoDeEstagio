/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Search, Plus, Edit2, Eye, RefreshCw, AlertTriangle } from "lucide-react";
import { usePaginatedApi } from "@/hooks/useApi";
import { inventoryApi } from "@/services/api";
import { useToast } from "@/hooks/use-toast";
import { Dialog, DialogContent, DialogHeader, DialogFooter, DialogTitle, DialogDescription, DialogClose } from "@/components/ui/dialog";

interface InventoryItem {
  id: number;
  codigo: string;
  descricao: string;
  unidade: string;
  est_atual: number;
  est_minimo: number;
  est_inicial: number;
  localizacao: string;
  fornecedor?: string;
  data_criacao: string;
  data_atualizacao: string;
}

export const InventoryTable = () => {
  const [viewModalOpen, setViewModalOpen] = useState(false);
  const [editModalOpen, setEditModalOpen] = useState(false);
  const [selectedItem, setSelectedItem] = useState<InventoryItem | null>(null);
  const [editForm, setEditForm] = useState({
    descricao: "",
    unidade: "",
    est_minimo: 0,
    localizacao: "",
    fornecedor: ""
  });
  const [updating, setUpdating] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [alertFilter, setAlertFilter] = useState<string>("all");
  const { toast } = useToast();
  const [modalOpen, setModalOpen] = useState(false);
  const [creating, setCreating] = useState(false);
  const [form, setForm] = useState({
    codigo: "",
    descricao: "",
    unidade: "",
    est_inicial: 0,
    est_minimo: 0,
    est_atual: 0,
    localizacao: "",
    fornecedor: ""
  });

  const {
    data: items,
    pagination,
    loading,
    error,
    search,
    filter,
    goToPage,
    changePerPage,
    refetch
  } = usePaginatedApi(
    inventoryApi.getItems,
    { page: 1, per_page: 50 },
    {
      onError: (error) => {
        toast({
          title: "Erro ao carregar inventário",
          description: error.message,
          variant: "destructive"
        });
      }
    }
  );

  // Handle search with debounce
  useEffect(() => {
    const timer = setTimeout(() => {
      if (searchTerm !== undefined) {
        search(searchTerm);
      }
    }, 500);

    return () => clearTimeout(timer);
  }, [searchTerm, search]);

  // Handle alert filter
  useEffect(() => {
    if (alertFilter !== "all") {
      filter({ alert_level: alertFilter });
    } else {
      filter({ alert_level: undefined });
    }
  }, [alertFilter, filter]);

  const getStockStatus = (item: InventoryItem) => {
    if (item.est_atual === 0) {
      return { label: "SEM ESTOQUE", variant: "destructive" as const, priority: 3 };
    } else if (item.est_atual <= item.est_minimo) {
      return { label: "ESTOQUE BAIXO", variant: "warning" as const, priority: 2 };
    } else {
      return { label: "NORMAL", variant: "success" as const, priority: 1 };
    }
  };

  const getBadgeClasses = (variant: string) => {
    switch (variant) {
      case 'warning':
        return 'bg-yellow-500 hover:bg-yellow-600 text-white';
      case 'destructive':
        return 'bg-red-500 hover:bg-red-600 text-white';
      case 'success':
        return 'bg-green-500 hover:bg-green-600 text-white';
      default:
        return 'bg-blue-500 hover:bg-blue-600 text-white';
    }
  };

  const handleCreateItem = () => {
    setModalOpen(true);
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmitNewItem = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    try {
      await inventoryApi.createItem(form);
      toast({
        title: "Item criado com sucesso",
        description: `O item ${form.codigo} foi cadastrado.`,
        variant: "default"
      });
      setModalOpen(false);
      setForm({
        codigo: "",
        descricao: "",
        unidade: "",
        est_inicial: 0,
        est_minimo: 0,
        est_atual: 0,
        localizacao: "",
        fornecedor: ""
      });
      refetch();
    } catch (error: any) {
      toast({
        title: "Erro ao criar item",
        description: error.message || "Não foi possível cadastrar o item.",
        variant: "destructive"
      });
    } finally {
      setCreating(false);
    }
  };

  const handleViewItem = (item: InventoryItem) => {
  setSelectedItem(item);
  setViewModalOpen(true);
  };

  const handleEditItem = (item: InventoryItem) => {
    setSelectedItem(item);
    setEditForm({
      descricao: item.descricao,
      unidade: item.unidade,
      est_minimo: item.est_minimo,
      localizacao: item.localizacao,
      fornecedor: item.fornecedor || ""
    });
    setEditModalOpen(true);
  };

  const handleEditChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setEditForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmitEditItem = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedItem) return;
    setUpdating(true);
    try {
      await inventoryApi.updateItem(selectedItem.id, editForm);
      toast({
        title: "Item atualizado",
        description: `O item ${selectedItem.codigo} foi atualizado com sucesso!`,
        variant: "default"
      });
      setEditModalOpen(false);
      setSelectedItem(null);
      refetch();
    } catch (error: any) {
      toast({
        title: "Erro ao atualizar item",
        description: error.message || "Não foi possível atualizar o item.",
        variant: "destructive"
      });
    } finally {
      setUpdating(false);
    }
  };

  if (error) {
    return (
      <Card>
        <CardContent className="p-6 text-center">
          <AlertTriangle className="h-12 w-12 mx-auto mb-4 text-destructive" />
          <p className="text-muted-foreground mb-4">Erro ao carregar inventário</p>
          <Button onClick={refetch} variant="outline">
            <RefreshCw className="h-4 w-4 mr-2" />
            Tentar Novamente
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <>
      <Card>
        <CardHeader>
          <div className="flex flex-col space-y-4 sm:flex-row sm:items-center sm:justify-between sm:space-y-0">
            <div className="flex items-center gap-2">
              <CardTitle className="text-xl">Controle de Estoque</CardTitle>
              {loading && <RefreshCw className="h-4 w-4 animate-spin text-muted-foreground" />}
            </div>
            <div className="flex flex-col space-y-2 sm:flex-row sm:space-x-2 sm:space-y-0">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  placeholder="Buscar por código, descrição ou localização..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10 w-full sm:w-80"
                />
              </div>
              <Select value={alertFilter} onValueChange={setAlertFilter}>
                <SelectTrigger className="w-full sm:w-40">
                  <SelectValue placeholder="Filtrar por status" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Todos</SelectItem>
                  <SelectItem value="zerado">Sem Estoque</SelectItem>
                  <SelectItem value="baixo">Estoque Baixo</SelectItem>
                  <SelectItem value="normal">Normal</SelectItem>
                </SelectContent>
              </Select>
              <Button onClick={handleCreateItem} className="bg-primary hover:bg-primary/90">
                <Plus className="mr-2 h-4 w-4" />
                Novo Item
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {/* Pagination Info */}
          {pagination.total > 0 && (
            <div className="flex items-center justify-between mb-4 text-sm text-muted-foreground">
              <span>
                Mostrando {((pagination.current_page - 1) * pagination.per_page) + 1} a{' '}
                {Math.min(pagination.current_page * pagination.per_page, pagination.total)} de{' '}
                {pagination.total} itens
              </span>
              <div className="flex items-center gap-2">
                <span>Itens por página:</span>
                <Select 
                  value={pagination.per_page.toString()} 
                  onValueChange={(value) => changePerPage(parseInt(value))}
                >
                  <SelectTrigger className="w-20">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="25">25</SelectItem>
                    <SelectItem value="50">50</SelectItem>
                    <SelectItem value="100">100</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
          )}

          <div className="rounded-md border">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Código</TableHead>
                  <TableHead>Descrição</TableHead>
                  <TableHead>Unidade</TableHead>
                  <TableHead className="text-center">Est. Atual</TableHead>
                  <TableHead className="text-center">Est. Mínimo</TableHead>
                  <TableHead className="text-center">Status</TableHead>
                  <TableHead>Localização</TableHead>
                  <TableHead className="text-center">Ações</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {loading && !items?.length ? (
                  // Loading skeleton
                  Array.from({ length: 10 }).map((_, i) => (
                    <TableRow key={i}>
                      <TableCell><Skeleton className="h-4 w-16" /></TableCell>
                      <TableCell><Skeleton className="h-4 w-48" /></TableCell>
                      <TableCell><Skeleton className="h-4 w-12" /></TableCell>
                      <TableCell><Skeleton className="h-4 w-12" /></TableCell>
                      <TableCell><Skeleton className="h-4 w-12" /></TableCell>
                      <TableCell><Skeleton className="h-6 w-20" /></TableCell>
                      <TableCell><Skeleton className="h-4 w-24" /></TableCell>
                      <TableCell><Skeleton className="h-8 w-20" /></TableCell>
                    </TableRow>
                  ))
                ) : items?.length ? (
                  items.map((item) => {
                    const status = getStockStatus(item);
                    return (
                      <TableRow key={item.id} className="hover:bg-muted/50">
                        <TableCell className="font-medium">{item.codigo}</TableCell>
                        <TableCell className="max-w-xs">
                          <div className="truncate" title={item.descricao}>
                            {item.descricao}
                          </div>
                        </TableCell>
                        <TableCell>{item.unidade}</TableCell>
                        <TableCell className="text-center font-semibold">
                          <span className={item.est_atual === 0 ? 'text-red-600' : 
                                         item.est_atual <= item.est_minimo ? 'text-yellow-600' : 
                                         'text-green-600'}>
                            {item.est_atual}
                          </span>
                        </TableCell>
                        <TableCell className="text-center">{item.est_minimo}</TableCell>
                        <TableCell className="text-center">
                          <Badge className={getBadgeClasses(status.variant)}>
                            {status.label}
                          </Badge>
                        </TableCell>
                        <TableCell>{item.localizacao}</TableCell>
                        <TableCell>
                          <div className="flex justify-center space-x-2">
                            <Button 
                              variant="outline" 
                              size="sm"
                              onClick={() => handleViewItem(item)}
                            >
                              <Eye className="h-4 w-4" />
                            </Button>
                            <Button 
                              variant="outline" 
                              size="sm"
                              onClick={() => handleEditItem(item)}
                            >
                              <Edit2 className="h-4 w-4" />
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    );
                  })
                ) : (
                  <TableRow>
                    <TableCell colSpan={8} className="text-center py-8 text-muted-foreground">
                      Nenhum item encontrado
                    </TableCell>
                  </TableRow>
                )}
              </TableBody>
            </Table>
          </div>

          {/* Pagination */}
          {pagination.pages > 1 && (
            <div className="flex items-center justify-center space-x-2 mt-4">
              <Button
                variant="outline"
                size="sm"
                onClick={() => goToPage(pagination.current_page - 1)}
                disabled={pagination.current_page <= 1}
              >
                Anterior
              </Button>
              
              <div className="flex items-center space-x-1">
                {Array.from({ length: Math.min(5, pagination.pages) }, (_, i) => {
                  const page = i + 1;
                  return (
                    <Button
                      key={page}
                      variant={pagination.current_page === page ? "default" : "outline"}
                      size="sm"
                      onClick={() => goToPage(page)}
                    >
                      {page}
                    </Button>
                  );
                })}
                
                {pagination.pages > 5 && (
                  <>
                    <span className="text-muted-foreground">...</span>
                    <Button
                      variant={pagination.current_page === pagination.pages ? "default" : "outline"}
                      size="sm"
                      onClick={() => goToPage(pagination.pages)}
                    >
                      {pagination.pages}
                    </Button>
                  </>
                )}
              </div>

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
        </CardContent>
      </Card>
      {/* Modal de cadastro de item */}
      <Dialog open={modalOpen} onOpenChange={setModalOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Novo Item de Inventário</DialogTitle>
            <DialogDescription>Preencha os dados para cadastrar um novo item.</DialogDescription>
          </DialogHeader>
          <form onSubmit={handleSubmitNewItem} className="space-y-4">
            <Input name="codigo" placeholder="Código" value={form.codigo} onChange={handleChange} required />
            <Input name="descricao" placeholder="Descrição" value={form.descricao} onChange={handleChange} required />
            <Input name="unidade" placeholder="Unidade" value={form.unidade} onChange={handleChange} required />
            <Input name="est_inicial" type="number" placeholder="Estoque Inicial" value={form.est_inicial} onChange={handleChange} required />
            <Input name="est_minimo" type="number" placeholder="Estoque Mínimo" value={form.est_minimo} onChange={handleChange} required />
            <Input name="est_atual" type="number" placeholder="Estoque Atual" value={form.est_atual} onChange={handleChange} required />
            <Input name="localizacao" placeholder="Localização" value={form.localizacao} onChange={handleChange} />
            <Input name="fornecedor" placeholder="Fornecedor" value={form.fornecedor} onChange={handleChange} />
            <DialogFooter>
              <Button type="submit" disabled={creating}>Cadastrar</Button>
              <DialogClose asChild>
                <Button type="button" variant="outline">Cancelar</Button>
              </DialogClose>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Modal de visualização de item */}
      <Dialog open={viewModalOpen} onOpenChange={setViewModalOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Detalhes do Item</DialogTitle>
          </DialogHeader>
          {selectedItem && (
            <div className="space-y-2">
              <div><strong>Código:</strong> {selectedItem.codigo}</div>
              <div><strong>Descrição:</strong> {selectedItem.descricao}</div>
              <div><strong>Unidade:</strong> {selectedItem.unidade}</div>
              <div><strong>Estoque Inicial:</strong> {selectedItem.est_inicial}</div>
              <div><strong>Estoque Atual:</strong> {selectedItem.est_atual}</div>
              <div><strong>Estoque Mínimo:</strong> {selectedItem.est_minimo}</div>
              <div><strong>Localização:</strong> {selectedItem.localizacao}</div>
              <div><strong>Fornecedor:</strong> {selectedItem.fornecedor}</div>
              <div><strong>Criado em:</strong> {selectedItem.data_criacao}</div>
              <div><strong>Atualizado em:</strong> {selectedItem.data_atualizacao}</div>
            </div>
          )}
        </DialogContent>
      </Dialog>

      {/* Modal de edição de item */}
      <Dialog open={editModalOpen} onOpenChange={setEditModalOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Editar Item</DialogTitle>
            <DialogDescription>Altere os campos desejados e salve.</DialogDescription>
          </DialogHeader>
          {selectedItem && (
            <form onSubmit={handleSubmitEditItem} className="space-y-4">
              <div><strong>Código:</strong> {selectedItem.codigo}</div>
              <Input name="descricao" placeholder="Descrição" value={editForm.descricao} onChange={handleEditChange} required />
              <Input name="unidade" placeholder="Unidade" value={editForm.unidade} onChange={handleEditChange} required />
              <Input name="est_minimo" type="number" placeholder="Estoque Mínimo" value={editForm.est_minimo} onChange={handleEditChange} required />
              <Input name="localizacao" placeholder="Localização" value={editForm.localizacao} onChange={handleEditChange} />
              <Input name="fornecedor" placeholder="Fornecedor" value={editForm.fornecedor} onChange={handleEditChange} />
              <DialogFooter>
                <Button type="submit" disabled={updating}>Salvar</Button>
                <DialogClose asChild>
                  <Button type="button" variant="outline">Cancelar</Button>
                </DialogClose>
              </DialogFooter>
            </form>
          )}
        </DialogContent>
      </Dialog>
    </>
  );
};

