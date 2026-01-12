import { useState, useEffect } from "react";
import axios from "axios";
import { API } from "@/App";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Clock, CheckCircle2, XCircle, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useNavigate } from "react-router-dom";

const RecentActions = ({ userId, limit = 5 }) => {
  const [actions, setActions] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadActions();
  }, []);

  const loadActions = async () => {
    try {
      const response = await axios.get(`${API}/agent/actions`, {
        params: { user_id: userId, limit }
      });
      setActions(response.data.actions || []);
    } catch (error) {
      console.error("Failed to load recent actions:", error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case "completed":
        return <CheckCircle2 className="w-4 h-4 text-green-500" />;
      case "failed":
        return <XCircle className="w-4 h-4 text-red-500" />;
      default:
        return <Clock className="w-4 h-4 text-gray-500" />;
    }
  };

  return (
    <Card data-testid="recent-actions-card">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span className="flex items-center space-x-2">
            <Clock className="w-5 h-5" />
            <span>Recent Actions</span>
          </span>
          <Button
            data-testid="btn-view-all-logs"
            variant="ghost"
            size="sm"
            onClick={() => navigate("/logs")}
          >
            View All
          </Button>
        </CardTitle>
      </CardHeader>
      <CardContent>
        {loading ? (
          <div className="text-center py-8" data-testid="recent-actions-loading">
            <Loader2 className="w-6 h-6 animate-spin mx-auto" />
          </div>
        ) : actions.length === 0 ? (
          <p className="text-gray-500 text-center py-8" data-testid="recent-actions-empty">
            No recent actions
          </p>
        ) : (
          <div className="space-y-3">
            {actions.map((action, idx) => (
              <div
                key={idx}
                data-testid={`recent-action-${idx}`}
                className="flex items-start space-x-3 p-3 border rounded hover:bg-gray-50 transition-colors"
              >
                <div className="mt-0.5">{getStatusIcon(action.status)}</div>
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-sm truncate">
                    {action.tool}.{action.function}
                  </p>
                  <p className="text-xs text-gray-500">
                    {new Date(action.timestamp).toLocaleString()}
                  </p>
                </div>
                <Badge
                  variant={action.status === "completed" ? "success" : "secondary"}
                  className="capitalize text-xs"
                >
                  {action.status}
                </Badge>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default RecentActions;