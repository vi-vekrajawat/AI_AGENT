import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Brain, CheckCircle, XCircle } from "lucide-react";

const AgentStatus = ({ userId, status, onConnect }) => {
  const connectedTools = status
    ? Object.values(status.tools).filter(t => t.connected).length
    : 0;
  const totalTools = 3;
  const isFullyConnected = connectedTools === totalTools;

  return (
    <Card data-testid="agent-status-card">
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <Brain className="w-6 h-6" />
          <span>Agent Status</span>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-600">Connection Status</p>
            <div className="flex items-center space-x-2 mt-1">
              {isFullyConnected ? (
                <CheckCircle className="w-5 h-5 text-green-500" data-testid="status-connected" />
              ) : (
                <XCircle className="w-5 h-5 text-yellow-500" data-testid="status-not-connected" />
              )}
              <span className="font-semibold">
                {connectedTools}/{totalTools} Tools Connected
              </span>
            </div>
          </div>
          <Badge variant={isFullyConnected ? "success" : "secondary"} data-testid="status-badge">
            {isFullyConnected ? "Fully Connected" : "Partial"}
          </Badge>
        </div>

        {!isFullyConnected && (
          <div className="bg-yellow-50 border border-yellow-200 rounded p-4">
            <p className="text-sm text-yellow-800 mb-3">
              Connect tools to enable full AI capabilities
            </p>
            <Button data-testid="btn-connect-gmail" size="sm" onClick={onConnect}>
              Connect Gmail & Calendar
            </Button>
          </div>
        )}

        <div className="pt-4 border-t">
          <p className="text-sm text-gray-600 mb-2">Permission Mode</p>
          <Badge variant="outline" className="capitalize" data-testid="permission-mode-badge">
            {status?.permission_mode || "Manual"}
          </Badge>
          <p className="text-xs text-gray-500 mt-2">
            {status?.permission_mode === "manual"
              ? "All actions require your approval"
              : status?.permission_mode === "assisted"
              ? "AI suggests actions and waits for approval"
              : "AI executes safe actions automatically"}
          </p>
        </div>
      </CardContent>
    </Card>
  );
};

export default AgentStatus;