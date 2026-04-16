"use client";

import { useState, useEffect, useRef } from "react";
import { Send, MessageSquare, Bot, User, Terminal } from "lucide-react";
import { zeroclaw } from "@/lib/zeroclaw-client";

interface Message {
  role: "assistant" | "user";
  text: string;
  ts: number;
}

export default function ChatAssistant({ sessionId }: { sessionId: string }) {
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", text: "Bienvenido a ZeroClaw Adaptive v2.1. ¿En qué plan de negocio trabajamos hoy?", ts: Date.now() }
  ]);
  const [input, setInput] = useState("");
  const [ws, setWs] = useState<WebSocket | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (sessionId) {
      const socket = zeroclaw.connectChat(sessionId, (data) => {
        setMessages(prev => [...prev, { role: "assistant", text: data.response, ts: Date.now() }]);
      });
      setWs(socket);
      return () => socket.close();
    }
  }, [sessionId]);

  useEffect(() => {
    scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight);
  }, [messages]);

  const sendMessage = () => {
    if (!input.trim() || !ws) return;
    
    ws.send(JSON.stringify({ message: input }));
    setMessages(prev => [...prev, { role: "user", text: input, ts: Date.now() }]);
    setInput("");
  };

  return (
    <div className="glass-panel" style={{ height: '500px', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      {/* Chat Header */}
      <div style={{ padding: '1rem', borderBottom: '1px solid var(--glass-border)', display: 'flex', alignItems: 'center', gap: '0.75rem', background: 'rgba(255,255,255,0.02)' }}>
        <div style={{ background: 'var(--accent)', padding: '0.5rem', borderRadius: '8px' }}>
          <MessageSquare size={18} color="#000" />
        </div>
        <div>
          <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>ZeroClaw Assistant</div>
          <div style={{ fontSize: '0.7rem', color: 'var(--success)' }}>WebSocket Active • Tier Adaptive</div>
        </div>
      </div>

      {/* Messages Area */}
      <div 
        ref={scrollRef}
        style={{ flex: 1, padding: '1.5rem', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1rem' }}
      >
        {messages.map((m, i) => (
          <div key={i} style={{ 
            display: 'flex', 
            gap: '0.75rem', 
            flexDirection: m.role === 'user' ? 'row-reverse' : 'row',
            alignItems: 'flex-start'
          }}>
            <div style={{ 
              width: '32px', 
              height: '32px', 
              borderRadius: '50%', 
              background: m.role === 'user' ? 'var(--glass-bg)' : 'rgba(0, 210, 255, 0.1)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              border: `1px solid ${m.role === 'user' ? 'var(--glass-border)' : 'rgba(0, 210, 255, 0.3)'}`
            }}>
              {m.role === 'user' ? <User size={16} /> : <Bot size={16} color="var(--accent)" />}
            </div>
            <div style={{ 
              maxWidth: '80%', 
              padding: '0.75rem 1rem', 
              borderRadius: '12px',
              fontSize: '0.9rem',
              lineHeight: 1.4,
              background: m.role === 'user' ? 'rgba(255,255,255,0.05)' : 'var(--glass-bg)',
              border: `1px solid ${m.role === 'user' ? 'transparent' : 'var(--glass-border)'}`,
              color: m.role === 'user' ? '#eee' : '#fff'
            }}>
              {m.text}
            </div>
          </div>
        ))}
      </div>

      {/* Input Area */}
      <div style={{ padding: '1.2rem', borderTop: '1px solid var(--glass-border)', background: 'rgba(0,0,0,0.2)' }}>
        <div style={{ position: 'relative' }}>
          <input 
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
            placeholder="Escribe tu comando o pregunta..."
            style={{ 
              width: '100%', 
              background: 'rgba(255,255,255,0.03)', 
              border: '1px solid var(--glass-border)', 
              borderRadius: '12px', 
              padding: '0.8rem 3rem 0.8rem 1rem',
              color: '#fff',
              outline: 'none',
              fontSize: '0.9rem'
            }}
          />
          <button 
            onClick={sendMessage}
            style={{ 
              position: 'absolute', 
              right: '8px', 
              top: '50%', 
              transform: 'translateY(-50%)',
              background: 'var(--accent)',
              border: 'none',
              borderRadius: '8px',
              padding: '0.4rem',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            <Send size={16} color="#000" />
          </button>
        </div>
        <div style={{ marginTop: '0.5rem', fontSize: '0.65rem', color: '#555', display: 'flex', gap: '1rem' }}>
          <span>COMANDOS: 🔒 bloquea [campo] en [valor]</span>
          <span>📊 genera [sección]</span>
        </div>
      </div>
    </div>
  );
}
