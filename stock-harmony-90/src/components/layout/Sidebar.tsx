import { useState } from "react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { 
  Home, 
  Package, 
  History, 
  AlertTriangle, 
  FileText, 
  Settings,
  Menu,
  X,
  CheckSquare,
  ShoppingCart
} from "lucide-react";
import { ThemeToggle } from "@/components/theme/ThemeToggle";

interface SidebarProps {
  currentPage: string;
  onPageChange: (page: string) => void;
}

export const Sidebar = ({ currentPage, onPageChange }: SidebarProps) => {
  const [isOpen, setIsOpen] = useState(false);

  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: Home },
    { id: 'inventory', label: 'Estoque', icon: Package },
    { id: 'movements', label: 'Movimentações', icon: History },
    // { id: 'consumption', label: 'Aprovação Consumo', icon: CheckSquare },
    // { id: 'purchase', label: 'Requisições RC', icon: ShoppingCart },
    { id: 'alerts', label: 'Alertas', icon: AlertTriangle },
    // { id: 'reports', label: 'Relatórios', icon: FileText },
    // { id: 'settings', label: 'Configurações', icon: Settings },
  ];

  const SidebarContent = () => (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between p-6">
        <h1 className="text-xl font-bold text-primary">ERP Estoque</h1>
        <Button
          variant="ghost"
          size="sm"
          className="lg:hidden"
          onClick={() => setIsOpen(false)}
        >
          <X className="h-4 w-4" />
        </Button>
      </div>
      
      <nav className="flex-1 space-y-2 px-3">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentPage === item.id;
          
          return (
            <Button
              key={item.id}
              variant={isActive ? "default" : "ghost"}
              className={`w-full justify-start transition-all duration-200 group ${
                isActive 
                  ? "bg-gradient-to-r from-primary to-primary-hover text-primary-foreground shadow-lg shadow-primary/25" 
                  : "hover:bg-secondary hover:shadow-md"
              }`}
              onClick={() => {
                onPageChange(item.id);
                setIsOpen(false);
              }}
            >
              <Icon className={`mr-2 h-4 w-4 transition-all duration-200 ${
                isActive ? "scale-110" : "group-hover:scale-105"
              }`} />
              {item.label}
            </Button>
          );
        })}
      </nav>
      
      {/* Theme Toggle */}
      <div className="px-3 py-4 border-t border-border">
        <div className="flex items-center justify-center">
          <ThemeToggle />
        </div>
      </div>
    </div>
  );

  return (
    <>
      {/* Mobile menu button */}
      <Button
        variant="outline"
        size="sm"
        className="fixed top-4 left-4 z-50 lg:hidden"
        onClick={() => setIsOpen(true)}
      >
        <Menu className="h-4 w-4" />
      </Button>

      {/* Mobile overlay */}
      {isOpen && (
        <div 
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* Mobile sidebar */}
      <Card className={`fixed left-0 top-0 z-50 h-full w-64 transform transition-transform lg:hidden ${
        isOpen ? 'translate-x-0' : '-translate-x-full'
      }`}>
        <SidebarContent />
      </Card>

      {/* Desktop sidebar */}
      <Card className="hidden h-full w-64 lg:block">
        <SidebarContent />
      </Card>
    </>
  );
};