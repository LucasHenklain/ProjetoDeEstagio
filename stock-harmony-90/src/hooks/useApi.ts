/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState, useEffect, useCallback } from 'react';
import { useToast } from './use-toast';

// Generic hook for API calls with loading and error states
export function useApi<T>(
  apiCall: () => Promise<T>,
  dependencies: any[] = [],
  options: {
    immediate?: boolean;
    onSuccess?: (data: T) => void;
    onError?: (error: Error) => void;
    showToast?: boolean;
  } = {}
) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const { toast } = useToast();

  const {
    immediate = true,
    onSuccess,
    onError,
    showToast = true
  } = options;

  const execute = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await apiCall();
      setData(result);
      onSuccess?.(result);
      return result;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Unknown error');
      setError(error);
      onError?.(error);
      
      if (showToast) {
        toast({
          title: "Erro",
          description: error.message,
          variant: "destructive"
        });
      }
      throw error;
    } finally {
      setLoading(false);
    }
  }, [apiCall, onSuccess, onError, showToast, toast]);

  useEffect(() => {
    if (immediate) {
      execute();
    }
  }, dependencies);

  return {
    data,
    loading,
    error,
    execute,
    refetch: execute
  };
}

// Hook for paginated data
export function usePaginatedApi<T>(
  apiCall: (params: any) => Promise<{ items: T[]; total: number; pages: number; current_page: number; per_page: number }>,
  initialParams: any = {},
  options: {
    immediate?: boolean;
    onSuccess?: (data: any) => void;
    onError?: (error: Error) => void;
  } = {}
) {
  const [params, setParams] = useState(initialParams);
  const [allData, setAllData] = useState<T[]>([]);
  const [pagination, setPagination] = useState({
    total: 0,
    pages: 0,
    current_page: 1,
    per_page: 50
  });

  const { data, loading, error, execute } = useApi(
    () => apiCall(params),
    [params],
    {
      ...options,
      onSuccess: (result) => {
        setAllData(result.items);
        setPagination({
          total: result.total,
          pages: result.pages,
          current_page: result.current_page,
          per_page: result.per_page
        });
        options.onSuccess?.(result);
      }
    }
  );

  const updateParams = useCallback((newParams: any) => {
    setParams(prev => ({ ...prev, ...newParams }));
  }, []);

  const goToPage = useCallback((page: number) => {
    updateParams({ page });
  }, [updateParams]);

  const changePerPage = useCallback((perPage: number) => {
    updateParams({ per_page: perPage, page: 1 });
  }, [updateParams]);

  const search = useCallback((searchTerm: string) => {
    updateParams({ search: searchTerm, page: 1 });
  }, [updateParams]);

  const filter = useCallback((filters: any) => {
    updateParams({ ...filters, page: 1 });
  }, [updateParams]);

  return {
    data: allData,
    pagination,
    loading,
    error,
    params,
    updateParams,
    goToPage,
    changePerPage,
    search,
    filter,
    refetch: execute
  };
}

// Hook for mutations (create, update, delete)
export function useMutation<T, P = any>(
  mutationFn: (params: P) => Promise<T>,
  options: {
    onSuccess?: (data: T, params: P) => void;
    onError?: (error: Error, params: P) => void;
    showSuccessToast?: boolean;
    showErrorToast?: boolean;
    successMessage?: string;
  } = {}
) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const { toast } = useToast();

  const {
    onSuccess,
    onError,
    showSuccessToast = true,
    showErrorToast = true,
    successMessage = "Operação realizada com sucesso"
  } = options;

  const mutate = useCallback(async (params: P) => {
    try {
      setLoading(true);
      setError(null);
      const result = await mutationFn(params);
      
      onSuccess?.(result, params);
      
      if (showSuccessToast) {
        toast({
          title: "Sucesso",
          description: successMessage,
          className: "bg-gradient-to-r from-green-500 to-green-600 text-white border-0"
        });
      }
      
      return result;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Unknown error');
      setError(error);
      onError?.(error, params);
      
      if (showErrorToast) {
        toast({
          title: "Erro",
          description: error.message,
          variant: "destructive"
        });
      }
      
      throw error;
    } finally {
      setLoading(false);
    }
  }, [mutationFn, onSuccess, onError, showSuccessToast, showErrorToast, successMessage, toast]);

  return {
    mutate,
    loading,
    error
  };
}

// Hook for real-time data updates
export function usePolling<T>(
  apiCall: () => Promise<T>,
  interval: number = 30000, // 30 seconds default
  options: {
    enabled?: boolean;
    onSuccess?: (data: T) => void;
    onError?: (error: Error) => void;
  } = {}
) {
  const { enabled = true, onSuccess, onError } = options;
  
  const { data, loading, error, execute } = useApi(
    apiCall,
    [],
    {
      immediate: enabled,
      onSuccess,
      onError,
      showToast: false // Don't show toast for polling errors
    }
  );

  useEffect(() => {
    if (!enabled) return;

    const intervalId = setInterval(() => {
      execute();
    }, interval);

    return () => clearInterval(intervalId);
  }, [enabled, interval, execute]);

  return {
    data,
    loading,
    error,
    refetch: execute
  };
}

