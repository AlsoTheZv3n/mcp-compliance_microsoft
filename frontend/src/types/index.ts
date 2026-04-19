export interface ToolCall {
  tool: string;
  input: Record<string, unknown>;
  result: Record<string, unknown>;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  toolCalls?: ToolCall[];
  durationMs?: number;
  timestamp: string;
}

export interface ChatResponse {
  reply: string;
  tool_calls: ToolCall[];
  duration_ms: number;
}

export interface QuickPrompt {
  label: string;
  prompt: string;
}
