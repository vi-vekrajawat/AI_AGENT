import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Mail, Calendar, MessageCircle, CheckCircle, XCircle, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";

const ToolCards = ({ userId, tools, onConnect }) => {
  const toolsConfig = [
    {
      name: "Gmail",
      key: "gmail",
      icon: Mail,
      description: "Send and read emails",
      capabilities: ["Send emails", "Read inbox", "Search messages"],
    },
    {
      name: "Google Calendar",
      key: "calendar",
      icon: Calendar,
      description: "Manage calendar events",
      capabilities: ["Create events", "List events", "Delete events"],
    },
    {
      name: "WhatsApp",
      key: "whatsapp",
      icon: MessageCircle,
      description: "Send WhatsApp messages",
      capabilities: ["Send messages", "Real-time delivery"],
    },
  ];

  return (
    <Card data-testid="tools-card">
      <CardHeader>
        <CardTitle>Connected Tools</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {toolsConfig.map((tool) => {
          const Icon = tool.icon;
          const toolStatus = tools?.[tool.key];
          const isConnected = toolStatus?.connected;

          return (
            <div
              key={tool.key}
              data-testid={`tool-${tool.key}`}
              className="flex items-start space-x-4 p-4 border rounded-lg hover:border-gray-300 transition-colors"
            >
              <div className="mt-1">
                <div
                  className={`w-12 h-12 rounded-full flex items-center justify-center ${
                    isConnected ? "bg-green-100" : "bg-gray-100"
                  }`}
                >
                  <Icon className={`w-6 h-6 ${isConnected ? "text-green-600" : "text-gray-500"}`} />
                </div>
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between mb-1">
                  <h3 className="font-semibold text-lg">{tool.name}</h3>
                  <Badge
                    variant={isConnected ? "success" : "secondary"}
                    data-testid={`tool-${tool.key}-status`}
                  >
                    {isConnected ? (
                      <>
                        <CheckCircle className="w-3 h-3 mr-1" />
                        Connected
                      </>
                    ) : (
                      <>
                        <XCircle className="w-3 h-3 mr-1" />
                        Not Connected
                      </>
                    )}
                  </Badge>
                </div>
                <p className="text-sm text-gray-600 mb-3">{tool.description}</p>
                <div className="flex flex-wrap gap-2">
                  {tool.capabilities.map((cap, idx) => (
                    <Badge key={idx} variant="outline" className="text-xs">
                      {cap}
                    </Badge>
                  ))}
                </div>
                {!isConnected && tool.key !== "whatsapp" && (
                  <Button
                    data-testid={`btn-connect-${tool.key}`}
                    size="sm"
                    variant="outline"
                    className="mt-3"
                    onClick={onConnect}
                  >
                    Connect {tool.name}
                  </Button>
                )}
                {!isConnected && tool.key === "whatsapp" && (
                  <div className="mt-3 text-sm text-gray-500">
                    WhatsApp requires separate setup (Node.js service)
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </CardContent>
    </Card>
  );
};

export default ToolCards;