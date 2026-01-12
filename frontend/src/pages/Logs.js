import { useState, useEffect } from "react";
import axios from "axios";
import { API } from "@/App";
import Sidebar from "@/components/Sidebar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Badge } from "@/components/ui/badge";
import { CheckCircle2, XCircle, Clock, Loader2 } from "lucide-react";
import { toast } from "sonner";

const Logs = ({ userId }) => {
  const [actions, setActions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    loadActions();
  }, []);

  const loadActions = async () => {
    try {
      const response = await axios.get(`${API}/agent/actions`, {
        params: { user_id: userId, limit: 100 }
      });
      setActions(response.data.actions || []);
    } catch (error) {
      console.error("Failed to load actions:", error);
      toast.error("Failed to load action logs");
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case "completed":
        return <CheckCircle2 className="w-5 h-5 text-green-500" />;
      case "failed":
        return <XCircle className="w-5 h-5 text-red-500" />;
      case "pending":
        return <Clock className="w-5 h-5 text-yellow-500" />;
      case "executing":
        return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />;
      default:
        return <Clock className="w-5 h-5 text-gray-500" />;
    }
  };

  const getStatusBadge = (status) => {
    const variants = {
      completed: "success",
      failed: "destructive",
      pending: "secondary",
      executing: "default",
      approved: "default",
      rejected: "outline"
    };
    return (
      <Badge variant={variants[status] || "outline"} className="capitalize">
        {status}
      </Badge>
    );
  };

  const filteredActions = actions.filter(action => {
    if (filter === "all") return true;
    return action.status === filter;
  });

  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar userId={userId} currentPage="logs" />

      <div className="flex-1 p-8">
        <div className="max-w-6xl mx-auto">
          {/* Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2" data-testid="logs-title">
              Action Logs
            </h1>
            <p className="text-gray-600">History of all AI actions and their status</p>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <Card data-testid="stat-total">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-gray-600">Total Actions</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{actions.length}</div>
              </CardContent>
            </Card>
            <Card data-testid="stat-completed">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-gray-600">Completed</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-green-600">
                  {actions.filter(a => a.status === "completed").length}
                </div>
              </CardContent>
            </Card>
            <Card data-testid="stat-pending">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-gray-600">Pending</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-yellow-600">
                  {actions.filter(a => a.status === "pending").length}
                </div>
              </CardContent>
            </Card>
            <Card data-testid="stat-failed">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-gray-600">Failed</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-red-600">
                  {actions.filter(a => a.status === "failed").length}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Tabs */}
          <Tabs value={filter} onValueChange={setFilter} className="w-full">
            <TabsList>
              <TabsTrigger value="all" data-testid="tab-all">All</TabsTrigger>
              <TabsTrigger value="completed" data-testid="tab-completed">Completed</TabsTrigger>
              <TabsTrigger value="pending" data-testid="tab-pending">Pending</TabsTrigger>
              <TabsTrigger value="failed" data-testid="tab-failed">Failed</TabsTrigger>
            </TabsList>

            <TabsContent value={filter} className="mt-6 space-y-4">
              {loading ? (
                <div className="text-center py-12" data-testid="logs-loading">
                  <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4" />
                  <p className="text-gray-600">Loading action logs...</p>
                </div>
              ) : filteredActions.length === 0 ? (
                <Card data-testid="logs-empty">
                  <CardContent className="text-center py-12">
                    <p className="text-gray-600">No actions found</p>
                  </CardContent>
                </Card>
              ) : (
                filteredActions.map((action, idx) => (
                  <Card key={idx} data-testid={`action-log-${idx}`}>
                    <CardContent className="p-6">
                      <div className="flex items-start justify-between">
                        <div className="flex items-start space-x-4 flex-1">
                          <div className="mt-1">{getStatusIcon(action.status)}</div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center space-x-3 mb-2">
                              <h3 className="font-semibold text-lg">
                                {action.tool}.{action.function}
                              </h3>
                              {getStatusBadge(action.status)}
                            </div>
                            <div className="space-y-2">
                              <div>
                                <p className="text-sm text-gray-600">Action ID:</p>
                                <p className="text-sm font-mono text-gray-800">{action.action_id}</p>
                              </div>
                              <div>
                                <p className="text-sm text-gray-600">Parameters:</p>
                                <pre className="text-xs bg-gray-100 p-3 rounded overflow-x-auto">
                                  {JSON.stringify(action.parameters, null, 2)}
                                </pre>
                              </div>
                              {action.result && (
                                <div>
                                  <p className="text-sm text-gray-600">Result:</p>
                                  <pre className="text-xs bg-green-50 p-3 rounded overflow-x-auto">
                                    {JSON.stringify(action.result, null, 2)}
                                  </pre>
                                </div>
                              )}
                              {action.error && (
                                <div>
                                  <p className="text-sm text-red-600">Error:</p>
                                  <p className="text-sm bg-red-50 p-3 rounded">{action.error}</p>
                                </div>
                              )}
                            </div>
                          </div>
                        </div>
                        <div className="text-right text-sm text-gray-500 ml-4">
                          {new Date(action.timestamp).toLocaleString()}
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))
              )}
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  );
};

export default Logs;