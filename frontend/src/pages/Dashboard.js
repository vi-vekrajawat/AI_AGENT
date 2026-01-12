import { useState, useEffect } from "react";
import axios from "axios";
import { API } from "@/App";
import Sidebar from "@/components/Sidebar";
import AgentStatus from "@/components/AgentStatus";
import ToolCards from "@/components/ToolCards";
import RecentActions from "@/components/RecentActions";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Brain, MessageSquare, Clock, Database } from "lucide-react";
import { toast } from "sonner";
import { useNavigate, useSearchParams } from "react-router-dom";

const Dashboard = ({ userId }) => {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  useEffect(() => {
    loadStatus();
    
    // Check if redirected from OAuth
    if (searchParams.get('connected')) {
      toast.success(`${searchParams.get('connected')} connected successfully!`);
    }
  }, [searchParams]);

  const loadStatus = async () => {
    try {
      const response = await axios.get(`${API}/agent/status`, {
        params: { user_id: userId }
      });
      setStatus(response.data);
    } catch (error) {
      console.error("Failed to load status:", error);
      toast.error("Failed to load agent status");
    } finally {
      setLoading(false);
    }
  };

  const handleConnectGmail = async () => {
    try {
      const response = await axios.get(`${API}/auth/google/login`, {
        params: { user_id: userId }
      });
      window.location.href = response.data.authorization_url;
    } catch (error) {
      console.error("Failed to initiate OAuth:", error);
      toast.error("Failed to connect Gmail");
    }
  };

  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar userId={userId} currentPage="dashboard" />
      
      <div className="flex-1 p-8">
        <div className="max-w-7xl mx-auto space-y-8">
          {/* Header */}
          <div>
            <h1 className="text-4xl font-bold text-gray-900 mb-2" data-testid="dashboard-title">
              AI Operating System
            </h1>
            <p className="text-gray-600">Your personal AI assistant for real-world tasks</p>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <Card data-testid="stat-card-tools">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-gray-600">Connected Tools</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">
                  {status ? Object.values(status.tools).filter(t => t.connected).length : '-'}
                  <span className="text-gray-400 text-lg">/3</span>
                </div>
              </CardContent>
            </Card>

            <Card data-testid="stat-card-mode">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-gray-600">Permission Mode</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold capitalize">
                  {status?.permission_mode || 'Manual'}
                </div>
              </CardContent>
            </Card>

            <Card data-testid="stat-card-status">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-gray-600">Agent Status</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
                  <span className="text-xl font-semibold">Active</span>
                </div>
              </CardContent>
            </Card>

            <Card data-testid="stat-card-email">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium text-gray-600">Account</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-sm font-medium truncate">
                  {status?.user_email || 'Not connected'}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Main Content */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Left Column */}
            <div className="lg:col-span-2 space-y-6">
              <AgentStatus userId={userId} status={status} onConnect={handleConnectGmail} />
              <ToolCards userId={userId} tools={status?.tools} onConnect={handleConnectGmail} />
            </div>

            {/* Right Column */}
            <div className="space-y-6">
              {/* Quick Actions */}
              <Card data-testid="quick-actions-card">
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <Brain className="w-5 h-5" />
                    <span>Quick Actions</span>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <Button
                    data-testid="btn-start-chat"
                    className="w-full justify-start"
                    onClick={() => navigate("/chat")}
                  >
                    <MessageSquare className="w-4 h-4 mr-2" />
                    Start Chat
                  </Button>
                  <Button
                    data-testid="btn-view-memory"
                    variant="outline"
                    className="w-full justify-start"
                    onClick={() => navigate("/memory")}
                  >
                    <Database className="w-4 h-4 mr-2" />
                    View Memory
                  </Button>
                  <Button
                    data-testid="btn-view-logs"
                    variant="outline"
                    className="w-full justify-start"
                    onClick={() => navigate("/logs")}
                  >
                    <Clock className="w-4 h-4 mr-2" />
                    Action Logs
                  </Button>
                </CardContent>
              </Card>

              {/* Recent Actions */}
              <RecentActions userId={userId} limit={5} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;