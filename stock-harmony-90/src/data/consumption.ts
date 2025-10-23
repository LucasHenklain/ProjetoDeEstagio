import { ConsumptionRequest, PurchaseRequest } from '@/types/consumption';

export const consumptionRequests: ConsumptionRequest[] = [
  {
    id: "REQ-001",
    codigo: "0003",
    descricao: "TOMADA SOBREPOR 2P+T32A  6H  REF:S3206 AZUL",
    quantidade: 5,
    chamado: "CHM-2024-001",
    ordemServico: "OS-2024-001",
    solicitante: "João Silva",
    dataRequisicao: "2024-01-15",
    status: "pending",
    urgente: true,
    observacao: "Necessário para manutenção urgente",
    localizacao: "R2  B-6"
  },
  {
    id: "REQ-002", 
    codigo: "0165",
    descricao: "FITA ISOLANTE 19MM X 20MT",
    quantidade: 10,
    chamado: "CHM-2024-002",
    solicitante: "Maria Santos",
    dataRequisicao: "2024-01-14",
    status: "approved",
    urgente: false,
    localizacao: "ARMÁRIO 5"
  },
  {
    id: "REQ-003",
    codigo: "0020",
    descricao: "DISJUNTOR GE BIPOLAR 40A",
    quantidade: 2,
    ordemServico: "OS-2024-003",
    solicitante: "Carlos Lima",
    dataRequisicao: "2024-01-13",
    status: "pending",
    urgente: true,
    observacao: "Disjuntor queimou na subestação",
    localizacao: "R2  G-3"
  }
];

export const purchaseRequests: PurchaseRequest[] = [
  {
    id: "RC-2024-001",
    codigo: "0003",
    descricao: "TOMADA SOBREPOR 2P+T32A  6H  REF:S3206 AZUL",
    quantidade: 100,
    status: "open",
    dataAbertura: "2024-01-10",
    fornecedor: "Fornecedor ABC",
    valorEstimado: 2500.00,
    justificativa: "Estoque crítico - apenas 28 unidades restantes"
  },
  {
    id: "RC-2024-002",
    codigo: "0020",
    descricao: "DISJUNTOR GE BIPOLAR 40A",
    quantidade: 50,
    status: "open",
    dataAbertura: "2024-01-12",
    valorEstimado: 5000.00,
    justificativa: "Estoque baixo - 12 unidades restantes"
  }
];