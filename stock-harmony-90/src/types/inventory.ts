export interface InventoryItem {
  codigo: string;
  descricao: string;
  unidade: string;
  estInicial: number;
  estMinimo: number;
  data: string;
  fornecedor: string;
  entrada: number;
  saida: number;
  estAtual: number;
  localizacao: string;
  chamado?: string;
  ordemServico?: string;
}

export interface StockMovement {
  id: string;
  codigo: string;
  tipo: 'entrada' | 'saida';
  quantidade: number;
  data: string;
  observacao?: string;
  chamado?: string;
  ordemServico?: string;
  usuario: string;
}

export interface StockAlert {
  id: string;
  codigo: string;
  descricao: string;
  estAtual: number;
  estMinimo: number;
  localizacao: string;
  criticidade: 'baixo' | 'critico' | 'zerado';
}