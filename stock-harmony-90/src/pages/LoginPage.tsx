import { useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { pca, loginRequest } from "@/msal_service";

export const LoginPage = () => {
  // Removido redirecionamento automático para evitar loop

  const handleLogin = async () => {
    try {
      await pca.initialize();
      await pca.loginPopup(loginRequest);
      window.location.href = "/";
    } catch (error) {
      alert("Erro ao autenticar: " + error);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-600 via-purple-500 to-pink-400">
      <Card className="w-full max-w-sm shadow-xl">
        <CardHeader>
          <CardTitle className="text-center text-2xl font-bold">Login</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col gap-6">
            <Button className="w-full bg-primary" onClick={handleLogin}>
              Entrar com Azure AD
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
