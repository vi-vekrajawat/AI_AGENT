import { Link, useLocation } from "react-router-dom";
import { Brain, MessageSquare, Clock, Database, Home } from "lucide-react";
import { Button } from "@/components/ui/button";

const Sidebar = ({ userId, currentPage }) => {
  const location = useLocation();

  const navItems = [
    { name: "Dashboard", path: "/", icon: Home, testId: "nav-dashboard" },
    { name: "Chat", path: "/chat", icon: MessageSquare, testId: "nav-chat" },
    { name: "Memory", path: "/memory", icon: Database, testId: "nav-memory" },
    { name: "Logs", path: "/logs", icon: Clock, testId: "nav-logs" },
  ];

  return (
    <div className="w-64 bg-white border-r border-gray-200 h-screen sticky top-0" data-testid="sidebar">
      <div className="p-6">
        <div className="flex items-center space-x-3 mb-8">
          <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
            <Brain className="w-6 h-6 text-white" />
          </div>
          <div>
            <h2 className="font-bold text-lg">AI OS</h2>
            <p className="text-xs text-gray-500">v1.0.0</p>
          </div>
        </div>

        <nav className="space-y-2">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            return (
              <Link key={item.path} to={item.path}>
                <Button
                  data-testid={item.testId}
                  variant={isActive ? "default" : "ghost"}
                  className="w-full justify-start"
                >
                  <Icon className="w-4 h-4 mr-3" />
                  {item.name}
                </Button>
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="absolute bottom-0 left-0 right-0 p-6 border-t border-gray-200">
        <div className="text-xs text-gray-500">
          <p className="font-semibold mb-1">User ID</p>
          <p className="font-mono truncate">{userId}</p>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;