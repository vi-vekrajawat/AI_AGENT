import { useState, useEffect } from "react";
import axios from "axios";
import { API } from "@/App";
import Sidebar from "@/components/Sidebar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Button } from "@/components/ui/button";
import { Loader2, Brain, MessageSquare, Users, Lightbulb } from "lucide-react";
import { toast } from "sonner";

const Memory = ({ userId }) => {
  const [memories, setMemories] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    loadMemories();
  }, []);

  const loadMemories = async () => {
    try {
      const response = await axios.get(`${API}/agent/memory`, {
        params: { user_id: userId, limit: 100 }
      });
      setMemories(response.data.memories || []);
    } catch (error) {
      console.error("Failed to load memories:", error);
      toast.error("Failed to load memory");
    } finally {
      setLoading(false);
    }
  };

  const loadSummary = async (days = 7) => {
    setSummaryLoading(true);
    try {
      const response = await axios.get(`${API}/agent/summary`, {
        params: { user_id: userId, days }
      });
      setSummary(response.data);
    } catch (error) {
      console.error("Failed to load summary:", error);
      toast.error("Failed to generate summary");
    } finally {
      setSummaryLoading(false);
    }
  };

  const getMemoryIcon = (type) => {
    switch (type) {
      case "conversation":
        return <MessageSquare className="w-5 h-5 text-blue-500" />;
      case "preference":
        return <Lightbulb className="w-5 h-5 text-yellow-500" />;
      case "contact":
        return <Users className="w-5 h-5 text-green-500" />;
      default:
        return <Brain className="w-5 h-5 text-purple-500" />;
    }
  };

  const filteredMemories = memories.filter(memory => {
    if (filter === "all") return true;
    return memory.memory_type === filter;
  });

  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar userId={userId} currentPage="memory" />

      <div className="flex-1 p-8">
        <div className="max-w-6xl mx-auto">
          {/* Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2" data-testid="memory-title">
              AI Memory
            </h1>
            <p className="text-gray-600">What your AI assistant remembers about you</p>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <Card data-testid="memory-stat-total">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-gray-600">Total Memories</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{memories.length}</div>
              </CardContent>
            </Card>
            <Card data-testid="memory-stat-conversations">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-gray-600">Conversations</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">
                  {memories.filter(m => m.memory_type === "conversation").length}
                </div>
              </CardContent>
            </Card>
            <Card data-testid="memory-stat-preferences">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-gray-600">Preferences</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">
                  {memories.filter(m => m.memory_type === "preference").length}
                </div>
              </CardContent>
            </Card>
            <Card data-testid="memory-stat-actions">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-gray-600">Actions</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">
                  {memories.filter(m => m.memory_type === "action").length}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Summary Section */}
          <Card className="mb-6" data-testid="memory-summary-card">
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span>Activity Summary</span>
                <Button
                  data-testid="btn-generate-summary"
                  onClick={() => loadSummary(7)}
                  disabled={summaryLoading}
                  size="sm"
                >
                  {summaryLoading ? (
                    <Loader2 className="w-4 h-4 animate-spin mr-2" />
                  ) : null}
                  Generate Summary
                </Button>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {summary ? (
                <div className="space-y-4">
                  <div className="prose max-w-none">
                    <p className="whitespace-pre-wrap">{summary.summary}</p>
                  </div>
                  {summary.stats && (
                    <div className="grid grid-cols-3 gap-4 pt-4 border-t">
                      <div>
                        <p className="text-sm text-gray-600">Total Actions</p>
                        <p className="text-2xl font-bold">{summary.stats.total_actions}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Total Memories</p>
                        <p className="text-2xl font-bold">{summary.stats.total_memories}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Period</p>
                        <p className="text-2xl font-bold">{summary.stats.period_days} days</p>
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-gray-500 text-center py-8">
                  Click "Generate Summary" to see your recent activity
                </p>
              )}
            </CardContent>
          </Card>

          {/* Memory Tabs */}
          <Tabs value={filter} onValueChange={setFilter} className="w-full">
            <TabsList>
              <TabsTrigger value="all" data-testid="tab-all">All</TabsTrigger>
              <TabsTrigger value="conversation" data-testid="tab-conversation">Conversations</TabsTrigger>
              <TabsTrigger value="preference" data-testid="tab-preference">Preferences</TabsTrigger>
              <TabsTrigger value="action" data-testid="tab-action">Actions</TabsTrigger>
            </TabsList>

            <TabsContent value={filter} className="mt-6 space-y-4">
              {loading ? (
                <div className="text-center py-12" data-testid="memory-loading">
                  <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4" />
                  <p className="text-gray-600">Loading memories...</p>
                </div>
              ) : filteredMemories.length === 0 ? (
                <Card data-testid="memory-empty">
                  <CardContent className="text-center py-12">
                    <p className="text-gray-600">No memories found</p>
                  </CardContent>
                </Card>
              ) : (
                filteredMemories.map((memory, idx) => (
                  <Card key={idx} data-testid={`memory-${idx}`}>
                    <CardContent className="p-6">
                      <div className="flex items-start space-x-4">
                        <div className="mt-1">{getMemoryIcon(memory.memory_type)}</div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center justify-between mb-2">
                            <span className="text-sm font-medium text-gray-600 capitalize">
                              {memory.memory_type}
                            </span>
                            <span className="text-sm text-gray-500">
                              {new Date(memory.timestamp).toLocaleString()}
                            </span>
                          </div>
                          <p className="text-gray-800">{memory.content}</p>
                          {memory.analysis && (
                            <div className="mt-3 p-3 bg-purple-50 rounded">
                              <p className="text-sm text-gray-700">
                                <strong>AI Analysis:</strong> {memory.analysis}
                              </p>
                            </div>
                          )}
                          {memory.metadata && Object.keys(memory.metadata).length > 0 && (
                            <div className="mt-2">
                              <details className="text-sm">
                                <summary className="cursor-pointer text-gray-600">Metadata</summary>
                                <pre className="text-xs mt-2 bg-gray-100 p-2 rounded overflow-x-auto">
                                  {JSON.stringify(memory.metadata, null, 2)}
                                </pre>
                              </details>
                            </div>
                          )}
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

export default Memory;