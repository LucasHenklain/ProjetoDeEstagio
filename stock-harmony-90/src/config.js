// Configuração centralizada da aplicação
export const CONFIG = {
  // Backend API
  API_BASE_URL: import.meta.env.VITE_API_ROUTE || 'https://homolog.scaladatacenters.com/',
  BASE_URL: import.meta.env.VITE_API_ROUTE || 'https://homolog.scaladatacenters.com/',
  PROCESSAR_ENDPOINT: '/processar',
  TIMEOUT: 120000, // 2 minutos para processamento
  
  // Azure AD / MSAL
  CLIENT_ID: import.meta.env.VITE_CLIENT_ID,
  TENANT_ID: import.meta.env.VITE_TENANT_ID,
  REDIRECT_URI: import.meta.env.VITE_REDIRECT || '/',
  
  // Environment
  NODE_ENV: import.meta.env.MODE || 'development',
  EXTEND_ESLINT: import.meta.env.VITE_EXTEND_ESLINT === 'true'
};

// Função helper para construir URLs da API
export const getApiUrl = (endpoint = '') => {
  const baseUrl = CONFIG.BASE_URL.endsWith('/') 
    ? CONFIG.BASE_URL.slice(0, -1) 
    : CONFIG.BASE_URL;
  
  const cleanEndpoint = endpoint.startsWith('/') 
    ? endpoint 
    : `/${endpoint}`;
    
  return `${baseUrl}${cleanEndpoint}`;
};

// Log de configuração (apenas em desenvolvimento)
if (CONFIG.NODE_ENV === 'development') {
  console.log('🔧 Configuração da aplicação:', {
    BASE_URL: CONFIG.BASE_URL,
    CLIENT_ID: CONFIG.CLIENT_ID ? '***configurado***' : 'não configurado',
    TENANT_ID: CONFIG.TENANT_ID ? '***configurado***' : 'não configurado',
    NODE_ENV: CONFIG.NODE_ENV
  });
}
