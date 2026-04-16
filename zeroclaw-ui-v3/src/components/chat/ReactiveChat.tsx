"use client";

import { useState, useEffect, useRef } from "react";
import { Send, MessageSquare, Bot, User, Loader2 } from "lucide-react";
import { zeroclaw } from "@/lib/zeroclaw-client";

interface Msg {
  role: "assistant" | "user";
  text: string;
}

export default function ReactiveChat({ sessionId }: { sessionId: string }) {
  const [messages, setMessages] = useState<Msg[]>([
    { role: "assistant", text: "ZeroClaw v3.0 Activo. ¿En qué plan de negocio trabajamos?" }
  ]);
  const [input, setInput] = useState("");
  const [ws, setWs] = useState<WebSocket | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (sessionId) {
      const socket = zeroclaw.connectChat(sessionId, (data) => {
        setMessages(prev => [...prev, { role: "assistant", text: data.response }]);
      });
      setWs(socket);
      return () => socket.close();
    }
  }, [sessionId]);

  useEffect(() => {
    scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight);
  }, [messages]);

  const send = () => {
    if (!input.trim() || !ws) return;
    ws.send(JSON.stringify({ message: input }));
    setMessages(prev => [...prev, { role: "user", text: input }]);
    setInput("");
  };

  return (
    <div className="glass" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      <div style={{ padding: '1rem', borderBottom: '1px solid var(--glass-border)', display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
        <MessageSquare size={16} color="var(--accent)" />
        <span style={{ fontSize: '0.8rem', fontWeight: 600, letterSpacing: '1px' }}>ORQUESTADOR CONVERSACIONAL</span>
      </div>

      <div ref={scrollRef} style={{ flex: 1, padding: '1.5rem', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        {messages.map((m, i) => (
          <div key={i} style={{ display: 'flex', gap: '1rem', flexDirection: m.role==='user'?'row-reverse':'row' }}>
             <div style={{ 
               width: '28px', height: '28px', borderRadius: '6px', 
               background: m.role==='user'?'#222':'rgba(0, 210, 255, 0.1)', 
               display: 'flex', alignItems: 'center', justifyContent: 'center',
               border: '1px solid var(--glass-border)'
             }}>
               {m.role==='user' ? <User size={14} /> : <Bot size={14} color="var(--accent)" />}
             </div>
             <div style={{ 
               maxWidth: '80%', padding: '0.75rem 1rem', borderRadius: '12px', fontSize: '0.9rem',
               background: m.role==='user'?'rgba(255,255,255,0.05)':'transparent',
               border: m.role==='user'?'none':'1px solid var(--glass-border)',
               lineHeight: 1.5
             }}>
               {m.text}
             </div>
          </div>
        ))}
      </div>

      <div style={{ padding: '1rem', borderTop: '1px solid var(--glass-border)', background: 'rgba(0,0,0,0.2)' }}>
        <div style={{ position: 'relative' }}>
          <input 
            className="glass"
            style={{ width: '100%', borderRadius: '12px', padding: '0.75rem 3rem 0.75rem 1rem', background: 'rgba(255,255,255,0.02)', color: '#fff', outline: 'none' }}
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key==='Enter' && send()}
            placeholder="Comando (ej: bloquea presupuesto en 50000)..."
          />
          <button onClick={send} style={{ position: 'absolute', right: '8px', top: '50%', transform: 'translateY(-50%)', background: 'var(--accent)', border: 'none', borderRadius: '8px', padding: '0.4rem', cursor: 'pointer' }}>
            <Send size={14} color="#000" />
          </button>
        </div>
      </div>
    </div>
  );
}
