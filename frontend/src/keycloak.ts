import Keycloak from 'keycloak-js';

// Конфигурация Keycloak
const keycloakConfig = {
  url: process.env.REACT_APP_KEYCLOAK_URL || 'http://localhost:8080',
  realm: process.env.REACT_APP_KEYCLOAK_REALM || 'reports-realm',
  clientId: process.env.REACT_APP_KEYCLOAK_CLIENT_ID || 'reports-frontend',
};

// Инициализация Keycloak
const keycloak = new Keycloak(keycloakConfig);

// Конфигурация для React Keycloak Provider
const initOptions = {
  onLoad: 'check-sso',
  silentCheckSsoRedirectUri: window.location.origin + '/silent-check-sso.html',
  pkceMethod: 'S256'
};

export { keycloak, initOptions };