import { useState } from "react";
import { sendChat } from "../services/api";

const PlanChat = ({ sessionId, onPlanUpdate }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim()) return;
    const userMsg = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: userMsg }]);
    setLoading(true);

    try {
      const res = await sendChat(sessionId, userMsg);
      setMessages((prev) => [...prev, { role: "assistant", content: res.data.response }]);
      if (res.data.plan) onPlanUpdate(res.data.plan);
    } catch {
      setMessages((prev) => [...prev, { role: "assistant", content: "Something went wrong. Try again." }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKey = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-6">
      <h2 className="text-lg font-semibold text-zinc-100 mb-1">Adjust Your Plan</h2>
      <p className="text-zinc-400 text-sm mb-5">Ask anything about your plan — swap exercises, adjust meals, get explanations.</p>

      <div className="space-y-3 mb-4 max-h-72 overflow-y-auto pr-1">
        {messages.length === 0 && (
          <p className="text-zinc-600 text-sm">e.g. "I'm lactose intolerant" · "Replace knee exercises" · "Add more protein"</p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className={`max-w-[80%] text-sm px-4 py-2.5 rounded-xl leading-relaxed ${
              m.role === "user"
                ? "bg-emerald-500 text-zinc-950 font-medium"
                : "bg-zinc-800 text-zinc-300"
            }`}>
              {m.content}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-zinc-800 text-zinc-400 text-sm px-4 py-2.5 rounded-xl">Thinking...</div>
          </div>
        )}
      </div>

      <div className="flex gap-3 items-end">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder="Type a message..."
          rows={4}
          className="flex-1 bg-zinc-800 border border-zinc-700 rounded-lg px-4 py-2.5 text-sm text-zinc-100 placeholder-zinc-500 focus:outline-none focus:border-emerald-500 resize-none max-h-60 overflow-y-auto"
        />
        <button
          onClick={handleSend}
          disabled={loading}
          className="bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 disabled:cursor-not-allowed text-zinc-950 font-semibold text-sm px-5 py-2.5 rounded-lg cursor-pointer transition-colors"
        >
          Send
        </button>
      </div>
    </div>
  );
};

export default PlanChat;