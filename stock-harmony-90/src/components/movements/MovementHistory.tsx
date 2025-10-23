/* eslint-disable no-empty */
/* eslint-disable @typescript-eslint/no-explicit-any */
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { TrendingUp, TrendingDown, Search, Plus } from "lucide-react";
import { useState } from "react";
import { dashboardApi } from "@/services/api";
import { useApi } from "@/hooks/useApi";

interface Movement {
  id: string;
  codigo: string;
  descricao: string;
  tipo: 'entrada' | 'saida';
  quantidade: number;
  data: string;
  usuario: string;
  chamado?: string;
  ordemServico?: string;
}

export const MovementHistory = () => {
  const [modalOpen, setModalOpen] = useState(false);
  const [selectedItemId, setSelectedItemId] = useState<number | null>(null);
  const [movementType, setMovementType] = useState<'entrada' | 'saida'>('entrada');
  const [quantity, setQuantity] = useState<number>(0);
  const [creating, setCreating] = useState(false);
  const [items, setItems] = useState<any[]>([]);
  const [chamado, setChamado] = useState("");
  const [ordemServico, setOrdemServico] = useState("");

  // Carregar todos os itens do inventário para seleção (paginando)
  useState(() => {
    (async () => {
      try {
        const res = await import('@/services/api');
        let allItems: any[] = [];
        let page = 1;
        let totalPages = 1;
        do {
          const data = await res.inventoryApi.getItems({ page, per_page: 200 });
          allItems = allItems.concat(data.items || []);
          totalPages = data.pages || 1;
          page++;
        } while (page <= totalPages);
        setItems(allItems);
      } catch {}
    })();
  });

  const handleCreateMovement = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedItemId || quantity <= 0) return;
    setCreating(true);
    try {
      const res = await import('@/services/api');
      const usuario_id = 1; // Troque para o id real do usuário logado
      await res.movementsApi.createMovement({
        item_id: selectedItemId,
        tipo: movementType,
        quantidade: quantity,
        usuario_id,
        chamado: chamado || undefined,
        ordem_servico: ordemServico || undefined
      });
      setModalOpen(false);
      setSelectedItemId(null);
      setQuantity(0);
      setMovementType('entrada');
      setChamado("");
      setOrdemServico("");
      refetch();
      if (typeof window !== 'undefined') {
        setTimeout(() => {
          refetch();
          if (window.location.pathname.includes('estoque')) {
            window.location.reload();
          }
        }, 500);
      }
    } catch {}
    setCreating(false);
  };
  const [searchTerm, setSearchTerm] = useState("");
  const { data, loading, error, refetch } = useApi(() => dashboardApi.getRecentMovements(50), [searchTerm]);
  // Adaptar os campos recebidos do backend para o frontend
  const movements = ((data as { recent_movements?: any[] })?.recent_movements || []).map(movement => ({
    id: movement.id,
    codigo: movement.item_codigo ?? '',
    descricao: movement.item_descricao ?? '',
    tipo: movement.tipo,
    quantidade: movement.quantidade,
    data: movement.data_movimento,
    usuario: movement.usuario_nome ?? '',
    chamado: movement.chamado ?? '',
    ordemServico: movement.ordem_servico ?? '',
  }));
  const filteredMovements = movements.filter(movement =>
    (movement.codigo?.toLowerCase() ?? "").includes(searchTerm.toLowerCase()) ||
    (movement.descricao?.toLowerCase() ?? "").includes(searchTerm.toLowerCase()) ||
    (movement.chamado?.toLowerCase() ?? "").includes(searchTerm.toLowerCase()) ||
    (movement.ordemServico?.toLowerCase() ?? "").includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-xl">Histórico de Movimentações</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="py-8 text-center text-muted-foreground">
            Carregando movimentações...
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-xl">Histórico de Movimentações</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="py-8 text-center text-destructive">
            Erro ao carregar movimentações
            <Button onClick={refetch} variant="outline" className="mt-4">Tentar Novamente</Button>
          </div>
        </CardContent>
      </Card>
    );
  }

  if (!filteredMovements.length) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-xl">Histórico de Movimentações</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="py-8 text-center text-muted-foreground">
            Nenhuma movimentação encontrada
          </div>
        </CardContent>
      </Card>
    );
  }

  const getMovementIcon = (tipo: string) => {
    return tipo === 'entrada' ? TrendingUp : TrendingDown;
  };

  const getMovementBadge = (tipo: string) => {
    return tipo === 'entrada' 
      ? { label: 'Entrada', classes: 'bg-success text-success-foreground' }
      : { label: 'Saída', classes: 'bg-warning text-warning-foreground' };
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-col space-y-4 sm:flex-row sm:items-center sm:justify-between sm:space-y-0">
          <CardTitle className="text-xl">Histórico de Movimentações</CardTitle>
          <div className="flex flex-col space-y-2 sm:flex-row sm:space-x-2 sm:space-y-0">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Buscar por código, chamado, OS..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10 w-full sm:w-80"
              />
            </div>
            <Button className="bg-primary hover:bg-primary-hover" onClick={() => setModalOpen(true)}>
              <Plus className="mr-2 h-4 w-4" />
              Nova Movimentação
            </Button>
      {/* Modal Nova Movimentação */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-40">
          <form onSubmit={handleCreateMovement} className="bg-white rounded-lg shadow-lg p-6 w-full max-w-md">
            <h2 className="text-lg font-bold mb-4">Nova Movimentação</h2>
            <div className="mb-4">
              <label className="block mb-1 font-medium">Item</label>
              <select
                className="w-full border rounded px-2 py-1"
                value={selectedItemId ?? ''}
                onChange={e => setSelectedItemId(Number(e.target.value))}
                required
              >
                <option value="">Selecione um item</option>
                {items.map(item => (
                  <option key={item.id} value={item.id}>{item.codigo} - {item.descricao}</option>
                ))}
              </select>
            </div>
            <div className="mb-4">
              <label className="block mb-1 font-medium">Tipo</label>
              <select
                className="w-full border rounded px-2 py-1"
                value={movementType}
                onChange={e => setMovementType(e.target.value as 'entrada' | 'saida')}
                required
              >
                <option value="entrada">Entrada</option>
                <option value="saida">Saída</option>
              </select>
            </div>
            <div className="mb-4">
              <label className="block mb-1 font-medium">Quantidade</label>
              <input
                type="number"
                min={1}
                className="w-full border rounded px-2 py-1"
                value={quantity}
                onChange={e => setQuantity(Number(e.target.value))}
                required
              />
            </div>
            <div className="mb-4">
              <label className="block mb-1 font-medium">Chamado</label>
              <input
                type="text"
                className="w-full border rounded px-2 py-1"
                value={chamado}
                onChange={e => setChamado(e.target.value)}
                placeholder="Número do chamado (opcional)"
              />
            </div>
            <div className="mb-4">
              <label className="block mb-1 font-medium">Ordem de Serviço</label>
              <input
                type="text"
                className="w-full border rounded px-2 py-1"
                value={ordemServico}
                onChange={e => setOrdemServico(e.target.value)}
                placeholder="Número da OS (opcional)"
              />
            </div>
            <div className="flex justify-end gap-2">
              <Button type="button" variant="outline" onClick={() => setModalOpen(false)} disabled={creating}>Cancelar</Button>
              <Button type="submit" className="bg-primary" disabled={creating}>
                {creating ? 'Salvando...' : 'Salvar'}
              </Button>
            </div>
          </form>
        </div>
      )}
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Data</TableHead>
                <TableHead>Código</TableHead>
                <TableHead>Descrição</TableHead>
                <TableHead>Tipo</TableHead>
                <TableHead>Quantidade</TableHead>
                <TableHead>Usuário</TableHead>
                <TableHead>Chamado</TableHead>
                <TableHead>OS</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredMovements.map((movement) => {
                const Icon = getMovementIcon(movement.tipo);
                const badge = getMovementBadge(movement.tipo);
                
                return (
                  <TableRow key={movement.id}>
                    <TableCell>{movement.data ? new Date(movement.data).toLocaleString('pt-BR') : '-'}</TableCell>
                    <TableCell className="font-medium">{movement.codigo || '-'}</TableCell>
                    <TableCell className="max-w-xs truncate">{movement.descricao || '-'}</TableCell>
                    <TableCell>
                      <Badge className={badge.classes}>
                        <Icon className="mr-1 h-3 w-3" />
                        {badge.label}
                      </Badge>
                    </TableCell>
                    <TableCell className="font-semibold">{movement.quantidade}</TableCell>
                    <TableCell>{movement.usuario || '-'}</TableCell>
                    <TableCell>
                      {movement.chamado ? (
                        <Badge variant="outline" className="text-xs">{movement.chamado}</Badge>
                      ) : '-'}
                    </TableCell>
                    <TableCell>
                      {movement.ordemServico ? (
                        <Badge variant="outline" className="text-xs">{movement.ordemServico}</Badge>
                      ) : '-'}
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  );
};