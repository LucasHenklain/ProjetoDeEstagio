import React, { createContext, useContext, useState, useEffect, ReactNode } from "react";

export type UserRole = "super_admin" | "org_admin" | "manager" | "user";

export interface Organization {
  id: string;
  name: string;
  logoUrl?: string;
}

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  organizations: Organization[];
  currentOrganization: Organization;
  token: string;
}

interface AuthContextType {
  user: User | null;
  setUser: (user: User | null) => void;
  switchOrganization: (orgId: string) => void;
  loading: boolean;
  error: string | null;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Exemplo: função para trocar de organização
  const switchOrganization = (orgId: string) => {
    if (!user) return;
    const org = user.organizations.find(o => o.id === orgId);
    if (org) {
      setUser({ ...user, currentOrganization: org });
    } else {
      setError("Organização não encontrada");
    }
  };

  // TODO: Adicionar lógica de login/logout conforme o backend

  return (
    <AuthContext.Provider value={{ user, setUser, switchOrganization, loading, error }}>
      {children}
    </AuthContext.Provider>
  );
};

export { AuthContext };
