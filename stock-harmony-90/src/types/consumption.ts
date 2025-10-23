export interface ConsumptionRequest {
  id: string;
  codigo: string;
  descricao: string;
  quantidade: number;
  chamado?: string;
  ordemServico?: string;
  solicitante: string;
  dataRequisicao: string;
  status: 'pending' | 'approved' | 'rejected';
  urgente: boolean;
  observacao?: string;
  rcVinculada?: string;
  localizacao: string;
}

export interface PurchaseRequest {
  id: string;
  codigo: string;
  descricao: string;
  quantidade: number;
  status: 'open' | 'closed' | 'cancelled';
  dataAbertura: string;
  fornecedor?: string;
  valorEstimado?: number;
  justificativa: string;
  observacao?: string;
}

export interface StockAlert {
  id: string;
  codigo: string;
  descricao: string;
  estAtual: number;
  estMinimo: number;
  localizacao: string;
  criticidade: 'baixo' | 'critico' | 'zerado';
  rcAberta?: boolean;
  ultimaRequisicao?: string;
}