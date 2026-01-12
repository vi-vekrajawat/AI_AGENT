import { useState, useEffect, useRef } from "react";
import axios from "axios";
import { API } from "@/App";
import Sidebar from "@/components/Sidebar";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Loader2, Send, Check, X } from "lucide-react";
import { toast } from "sonner";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";

const Chat = ({ userId }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [pendingAction, setPendingAction] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = input.trim();
    setInput("");
    setMessages(prev => [...prev, { role: "user", content: userMessage }]);
    setLoading(true);

    try {
      const response = await axios.post(`${API}/agent/command`, {
        command: userMessage,
        user_id: userId
      });

      const assistantMessage = response.data.message;
      setMessages(prev => [...prev, { role: "assistant", content: assistantMessage }]);

      // Check if action requires approval
      if (response.data.requires_approval && response.data.tool_calls?.length > 0) {
        setPendingAction({
          action_id: response.data.action_id,
          tool_calls: response.data.tool_calls
        });
      }
    } catch (error) {
      console.error("Failed to process command:", error);
      toast.error("Failed to process your request");
      setMessages(prev => [
        ...prev,
        { role: "error", content: "I encountered an error. Please try again." }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async () => {
    if (!pendingAction) return;

    try {
      const response = await axios.post(
        `${API}/agent/execute/${pendingAction.action_id}`,
        null,
        { params: { user_id: userId } }
      );

      if (response.data.success) {
        toast.success(response.data.message || "Action executed successfully");
        setMessages(prev => [
          ...prev,
          { role: "system", content: `✓ Action approved and executed: ${response.data.message}` }
        ]);
      } else if (response.data.error) {
        toast.error(response.data.error);
        setMessages(prev => [
          ...prev,
          { role: "error", content: `✗ Action failed: ${response.data.error}` }
        ]);
      }
    } catch (error) {
      console.error("Failed to execute action:", error);
      toast.error("Failed to execute action");
    } finally {
      setPendingAction(null);
    }
  };

  const handleReject = async () => {
    if (!pendingAction) return;

    try {
      await axios.post(
        `${API}/agent/reject/${pendingAction.action_id}`,
        null,
        { params: { user_id: userId } }
      );
      toast.info("Action rejected");
      setMessages(prev => [
        ...prev,
        { role: "system", content: "✗ Action rejected by user" }
      ]);
    } catch (error) {
      console.error("Failed to reject action:", error);
    } finally {
      setPendingAction(null);
    }
  };

  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar userId={userId} currentPage="chat" />

      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 p-6">
          <h1 className="text-2xl font-bold text-gray-900" data-testid="chat-title">AI Chat</h1>
          <p className="text-sm text-gray-600">Command your AI assistant</p>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.length === 0 ? (
            <div className="text-center text-gray-500 mt-20" data-testid="chat-empty-state">
              <p className="text-lg mb-4">Start a conversation with your AI assistant</p>
              <p className="text-sm">Try: "Send an email to john@example.com about tomorrow's meeting"</p>
              <p className="text-sm">"Check my calendar for this week"</p>
              <p className="text-sm">"Send a WhatsApp message to +1234567890"</p>
            </div>
          ) : (
            messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                data-testid={`message-${msg.role}`}
              >
                <Card
                  className={`max-w-[80%] ${
                    msg.role === "user"
                      ? "bg-blue-600 text-white"
                      : msg.role === "error"
                      ? "bg-red-100 border-red-300"
                      : msg.role === "system"
                      ? "bg-gray-100"
                      : "bg-white"
                  }`}
                >
                  <CardContent className="p-4">
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                  </CardContent>
                </Card>
              </div>
            ))
          )}
          {loading && (
            <div className="flex justify-start" data-testid="chat-loading">
              <Card className="bg-white">
                <CardContent className="p-4 flex items-center space-x-2">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Thinking...</span>
                </CardContent>
              </Card>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="bg-white border-t border-gray-200 p-6">
          <div className="flex space-x-4">
            <Input
              data-testid="chat-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && !e.shiftKey && handleSend()}
              placeholder="Type your command..."
              disabled={loading}
              className="flex-1"
            />
            <Button
              data-testid="chat-send-btn"
              onClick={handleSend}
              disabled={loading || !input.trim()}
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
            </Button>
          </div>
        </div>
      </div>

      {/* Approval Dialog */}
      <AlertDialog open={!!pendingAction} onOpenChange={(open) => !open && setPendingAction(null)}>
        <AlertDialogContent data-testid="approval-dialog">
          <AlertDialogHeader>
            <AlertDialogTitle>Approve Action?</AlertDialogTitle>
            <AlertDialogDescription>
              {pendingAction && (
                <div className="space-y-2 mt-4">
                  <p>The AI wants to perform the following action:</p>
                  {pendingAction.tool_calls.map((call, idx) => (
                    <div key={idx} className="bg-gray-100 p-3 rounded">
                      <p className="font-semibold">{call.tool}.{call.function}</p>
                      <pre className="text-xs mt-2 overflow-x-auto">
                        {JSON.stringify(call.parameters, null, 2)}
                      </pre>
                    </div>
                  ))}
                </div>
              )}
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel data-testid="btn-reject" onClick={handleReject}>
              <X className="w-4 h-4 mr-2" />
              Reject
            </AlertDialogCancel>
            <AlertDialogAction data-testid="btn-approve" onClick={handleApprove}>
              <Check className="w-4 h-4 mr-2" />
              Approve
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
};

export default Chat;