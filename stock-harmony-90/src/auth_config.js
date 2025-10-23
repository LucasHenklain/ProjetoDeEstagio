import { PublicClientApplication } from '@azure/msal-browser';

import { CONFIG } from "./config";

const msalConfig = {
    auth: {
        clientId: CONFIG.CLIENT_ID,
        authority: `https://login.microsoftonline.com/${CONFIG.TENANT_ID}`,
        redirectUri: CONFIG.REDIRECT_URI,
    },
    cache: {
        cacheLocation: 'sessionStorage',
        storeAuthStateInCookie: false,
    },
};

export const loginRequest = {
    scopes: ['User.Read'],
};

export const pca = new PublicClientApplication(msalConfig);

export async function initializeMsal() {
    try {
        await pca.initialize();
        console.log('MSAL inicializado com sucesso.');
    } catch (error) {
        console.error('Erro ao inicializar o MSAL:', error);
    }
}
