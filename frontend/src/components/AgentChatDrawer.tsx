import { useEffect, useRef, useState, type FormEvent } from "react";
import { ApiError, apiFetch } from "../api";
import Badge from "./Badge";
import FormattedMessage from "./FormattedMessage";
import type { Agent, AgentReply } from "../types";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  tool_calls?: { name: string; summary: string }[];
}

export default function AgentChatDrawer({
  agent,
  onClose,
}: {
  agent: Agent;
  onClose: () => void;
}) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content: `I'm ${agent.name}. ${agent.description || "Ask me about the workspace."}`,
    },
  ]);
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const logRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    logRef.current?.scrollTo({ top: logRef.current.scrollHeight });
  }, [messages]);

  async function send(event: FormEvent) {
    event.preventDefault();
    if (!input.trim()) return;
    const text = input.trim();
    setInput("");
    setError("");
    setMessages((current) => [...current, { role: "user", content: text }]);
    setBusy(true);
    try {
      const reply = await apiFetch<AgentReply>(`/api/agents/${agent.id}/chat`, {
        method: "POST",
        body: JSON.stringify({ message: text, conversation_id: conversationId }),
      });
      setConversationId(reply.conversation_id);
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: reply.message.content,
          tool_calls: reply.message.tool_calls,
        },
      ]);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Chat failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="chat-drawer" onClick={onClose}>
      <div className="chat-panel" onClick={(event) => event.stopPropagation()}>
        <div className="chat-head">
          <div>
            <div className="row">
              <h2>{agent.name}</h2>
              <Badge tone={agent.is_builtin ? "info" : "success"}>
                {agent.is_builtin ? "Built-in" : "Custom"}
              </Badge>
            </div>
            <p className="muted small" style={{ marginTop: 4 }}>{agent.description}</p>
          </div>
          <button className="button ghost small" onClick={onClose}>Close</button>
        </div>

        <div className="chat-log" ref={logRef}>
          {messages.map((message, index) => (
            <div className={`msg ${message.role}`} key={`${message.role}-${index}`}>
              <FormattedMessage content={message.content} />
              {message.tool_calls && message.tool_calls.length > 0 && (
                <div className="tool-chips">
                  {message.tool_calls.map((call) => (
                    <span className="tool-chip" key={`${call.name}-${call.summary}`}>
                      {call.name}
                    </span>
                  ))}
                </div>
              )}
            </div>
          ))}
          {busy && <div className="msg assistant">Thinking…</div>}
          {error && <div className="error-box">{error}</div>}
        </div>

        <form className="chat-input" onSubmit={send}>
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder={`Message ${agent.name}…`}
            autoFocus
          />
          <button className="button primary" type="submit" disabled={busy || !input.trim()}>
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
