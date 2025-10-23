/* eslint-disable @typescript-eslint/no-explicit-any */
import { useApi, usePolling, useMutation } from './useApi';
import { 
  dashboardApi, 
  inventoryApi, 
  movementsApi, 
  consumptionApi, 
  purchaseApi,
  alertsApi 
} from '../services/api';

// Dashboard Stats Hook
export function useDashboardStats(polling = true) {
  return usePolling(
    dashboardApi.getStats,
    30000, // Update every 30 seconds
    { enabled: polling }
  );
}

// Dashboard Alerts Hook
export function useDashboardAlerts(polling = true) {
  return usePolling(
    dashboardApi.getAlerts,
    60000, // Update every minute
    { enabled: polling }
  );
}

// Most Used Items Hook
export function useMostUsedItems(limit = 10, days = 30) {
  return useApi(
    () => dashboardApi.getMostUsedItems(limit, days),
    [limit, days]
  );
}

// Recent Movements Hook
export function useRecentMovements(limit = 10, polling = true) {
  return usePolling(
    () => dashboardApi.getRecentMovements(limit),
    45000, // Update every 45 seconds
    { enabled: polling }
  );
}

// Movement Trends Hook
export function useMovementTrends(days = 30) {
  return useApi(
    () => dashboardApi.getMovementTrends(days),
    [days]
  );
}

// Stock Forecast Hook
export function useStockForecast() {
  return useApi(
    dashboardApi.getStockForecast,
    []
  );
}

// Inventory Hooks
export function useInventoryItems(params = {}) {
  return useApi(
    () => inventoryApi.getItems(params),
    [JSON.stringify(params)]
  );
}

export function useInventoryAlerts(polling = true) {
  return usePolling(
    async () => {
      const response = await inventoryApi.getAlerts();
      const resp = response as any;
      if (resp && resp.alerts) {
        return {
          alerts: resp.alerts.map((alert: any) => ({
            id: alert.id,
            codigo: alert.item_codigo ?? alert.codigo,
            descricao: alert.item_descricao ?? alert.descricao,
            est_atual: alert.est_atual,
            est_minimo: alert.est_minimo,
            localizacao: alert.item_localizacao ?? alert.localizacao,
            alert_level: alert.tipo ?? alert.alert_level,
            data_criacao: alert.data_criacao,
          }))
        };
      }
      return response;
    },
    60000, // Update every minute
    { enabled: polling }
  );
}

export function useInventoryStats() {
  return useApi(
    inventoryApi.getStats,
    []
  );
}

// Movements Hooks
export function useMovements(params = {}) {
  return useApi(
    () => movementsApi.getMovements(params),
    [JSON.stringify(params)]
  );
}

export function useMovementsByChamado(chamado: string) {
  return useApi(
    () => movementsApi.getByChamado(chamado),
    [chamado],
    { immediate: !!chamado }
  );
}

export function useMovementsByOrdemServico(ordemServico: string) {
  return useApi(
    () => movementsApi.getByOrdemServico(ordemServico),
    [ordemServico],
    { immediate: !!ordemServico }
  );
}

// Consumption Requests Hooks
export function useConsumptionRequests(params = {}) {
  return useApi(
    () => consumptionApi.getRequests(params),
    [JSON.stringify(params)]
  );
}

export function usePendingConsumptionRequests(polling = true) {
  return usePolling(
    consumptionApi.getPending,
    30000, // Update every 30 seconds
    { enabled: polling }
  );
}

export function useUrgentConsumptionRequests(polling = true) {
  return usePolling(
    consumptionApi.getUrgent,
    15000, // Update every 15 seconds for urgent requests
    { enabled: polling }
  );
}

// Purchase Requests Hooks
export function usePurchaseRequests(params = {}) {
  return useApi(
    () => purchaseApi.getRequests(params),
    [JSON.stringify(params)]
  );
}

export function useOpenPurchaseRequests(polling = true) {
  return usePolling(
    purchaseApi.getOpen,
    60000, // Update every minute
    { enabled: polling }
  );
}

export function usePurchaseRequestsStats() {
  return useApi(
    purchaseApi.getStats,
    []
  );
}

// Alerts Hooks
export function useAlertsStatus(polling = true) {
  return usePolling(
    alertsApi.getSummary,
    30000, // Update every 30 seconds
    { enabled: polling }
  );
}

// Mutation Hooks
export function useCreateMovement() {
  return useMutation(
    movementsApi.createMovement,
    {
      successMessage: "Movimentação registrada com sucesso"
    }
  );
}

export function useCreateConsumptionRequest() {
  return useMutation(
    consumptionApi.createRequest,
    {
      successMessage: "Requisição de consumo criada com sucesso"
    }
  );
}

export function useApproveConsumptionRequest() {
  return useMutation(
    ({ id, data }: { id: number; data?: any }) => consumptionApi.approveRequest(id, data),
    {
      successMessage: "Requisição aprovada com sucesso"
    }
  );
}

export function useRejectConsumptionRequest() {
  return useMutation(
    ({ id, data }: { id: number; data?: any }) => consumptionApi.rejectRequest(id, data),
    {
      successMessage: "Requisição rejeitada"
    }
  );
}

export function useCreatePurchaseRequest() {
  return useMutation(
    purchaseApi.createRequest,
    {
      successMessage: "Requisição de compra criada com sucesso"
    }
  );
}

export function useAutoGeneratePurchaseRequests() {
  return useMutation(
    purchaseApi.autoGenerate,
    {
      successMessage: "Requisições de compra geradas automaticamente"
    }
  );
}

export function useCompletePurchaseRequest() {
  return useMutation(
    (id: number) => purchaseApi.completeRequest(id),
    {
      successMessage: "Requisição de compra concluída"
    }
  );
}

export function useCancelPurchaseRequest() {
  return useMutation(
    (id: number) => purchaseApi.cancelRequest(id),
    {
      successMessage: "Requisição de compra cancelada"
    }
  );
}

export function useCreateInventoryItem() {
  return useMutation(
    inventoryApi.createItem,
    {
      successMessage: "Item criado com sucesso"
    }
  );
}

export function useUpdateInventoryItem() {
  return useMutation(
    ({ id, data }: { id: number; data: any }) => inventoryApi.updateItem(id, data),
    {
      successMessage: "Item atualizado com sucesso"
    }
  );
}

export function useDeleteInventoryItem() {
  return useMutation(
    (id: number) => inventoryApi.deleteItem(id),
    {
      successMessage: "Item removido com sucesso"
    }
  );
}

// Alert Management Hooks
export function useCheckAlerts() {
  return useMutation(
    alertsApi.checkAlerts,
    {
      successMessage: "Verificação de alertas concluída"
    }
  );
}

export function useAutoCreatePurchaseRequests() {
  return useMutation(
    alertsApi.autoCreatePurchaseRequests,
    {
      successMessage: "Requisições de compra criadas automaticamente"
    }
  );
}

export function useDeactivateResolvedAlerts() {
  return useMutation(
    alertsApi.deactivateResolved,
    {
      successMessage: "Alertas resolvidos desativados"
    }
  );
}

export function useRunDailyMaintenance() {
  return useMutation(
    alertsApi.runDailyMaintenance,
    {
      successMessage: "Manutenção diária executada com sucesso"
    }
  );
}

