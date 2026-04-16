"use client";

import { useEffect, useState } from "react";
import { zeroclaw, HardwareProfile } from "@/lib/zeroclaw-client";
import { Cpu, ShieldCheck, Zap, Layers, Beaker, Terminal, Play, MessageSquareOff } from "lucide-react";
import ConstraintWizard from "@/components/ui/ConstraintWizard";
import ChatAssistant from "@/components/ui/ChatAssistant";

export default function Home() {
  const [profile, setProfile] = useState<HardwareProfile | null>(null);
  const [mounted, setMounted] = useState(false);
  const [idea, setIdea] = useState("");
  const [sessionId, setSessionId] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setMounted(true);
    async function fetchProfile() {
      try {
        const data = await zeroclaw.getProfile();
        setProfile(data.profile);
      } catch (e) {
        console.error("No se pudo cargar el perfil de hardware. ¿Está el Gateway encendido?");
        // Mock fallback para demo visual si la API no responde
        setProfile({
          name: "mac_m_series_16gb",
          runtime: "docker+mlx",
          models: { structured: "qwen2.5:7b", prose: "gemma2:9b" },
          max_workers: 4,
          rag_mode: "chroma_full"
        });
      }
    }
    fetchProfile();
  }, []);

  const handleStartPlan = async () => {
    if (!idea) return;
    setLoading(true);
    try {
      const { session_id } = await zeroclaw.startPlan({
        user_id: "user_1",
        idea,
        industry: "Logistics/Tech",
        region: "Mexico"
      });
      setSessionId(session_id);
      alert(`Sesión iniciada: ${session_id}`);
    } catch (e) {
      console.error(e);
      alert("Error al iniciar sesión. Crea un ID manual para probar candados.");
      setSessionId("demo_session_" + Date.now());
    } finally {
      setLoading(false);
    }
  };

  if (!mounted) return null;

  return (
    <div className="container" style={{ padding: '2rem', minHeight: '100vh', display: 'flex', flexDirection: 'column', gap: '2.5rem' }}>
      {/* Header / Hardware HUD */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 className="accent-text" style={{ fontSize: '2.5rem', fontWeight: 800 }}>OPEN ZERO PLAN</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>Adaptive Business Intelligence Suite</p>
        </div>
        
        <div className="glass-panel" style={{ padding: '1rem 1.5rem', display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
          <div style={{ textAlign: 'right' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Hardware Profile</div>
            <div style={{ fontWeight: 600, color: 'var(--accent)' }}>{profile?.name || "Detecting..."}</div>
          </div>
          <div className="ai-glow" style={{ width: '40px', height: '40px', borderRadius: '50%', background: 'var(--accent)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Cpu size={20} color="#000" />
          </div>
        </div>
      </header>

      {/* Main Grid: Chat v2.1 + Specs */}
      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 350px', gap: '2.5rem', flex: 1 }}>
        
        {/* Chat-First Assistant Section */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {sessionId ? (
            <ChatAssistant sessionId={sessionId} />
          ) : (
            <section className="glass-panel" style={{ padding: '3rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '2rem', textAlign: 'center' }}>
              <div className="ai-glow" style={{ padding: '2rem', borderRadius: '50%', background: 'rgba(0, 210, 255, 0.05)', border: '1px solid var(--accent)' }}>
                <Zap size={48} color="var(--accent)" />
              </div>
              <div>
                <h2 style={{ fontSize: '1.8rem', marginBottom: '0.5rem' }}>Inicia tu Asesor de Negocios v2.1</h2>
                <p style={{ color: 'var(--text-secondary)', maxWidth: '450px' }}>
                  Define una idea base para activar el orquestador conversacional y comenzar el cumplimiento industrial CBIT-01.
                </p>
              </div>
              <textarea 
                value={idea}
                onChange={(e) => setIdea(e.target.value)}
                placeholder="Describe tu visión de negocio (mínimo 10 caracteres)..."
                style={{ 
                  width: '100%', 
                  maxWidth: '500px',
                  height: '100px', 
                  background: 'rgba(255,255,255,0.03)', 
                  border: '1px solid var(--glass-border)', 
                  borderRadius: '12px',
                  padding: '1rem',
                  color: '#fff',
                  fontSize: '1rem',
                  resize: 'none',
                  outline: 'none'
                }}
              />
              <button 
                className="btn-primary" 
                onClick={handleStartPlan}
                disabled={loading || idea.length < 10}
                style={{ minWidth: '250px', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.75rem', opacity: (loading || idea.length < 10) ? 0.6 : 1 }}
              >
                <Play size={18} fill="currentColor" /> {loading ? "Activando Núcleo..." : "Activar ZeroClaw v2.1"}
              </button>
            </section>
          )}
          
          {/* Status Bar Section */}
          <div className="glass-panel" style={{ padding: '1rem', display: 'flex', gap: '2rem', fontSize: '0.8rem', color: '#666' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: sessionId ? 'var(--success)' : '#444' }}></div>
              SESIÓN: {sessionId || "NO ACTIVA"}
            </div>
            <div style={{ borderLeft: '1px solid #333', paddingLeft: '2rem' }}>
              MODO: CBIT-01 COMPLIANT
            </div>
            <div style={{ borderLeft: '1px solid #333', paddingLeft: '2rem' }}>
              LLM ROUTING: QWEN / GEMMA
            </div>
          </div>
        </div>

        {/* Sidebar: Constraints & Hardware Stats */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          
          {/* Constraint Guard Wizard */}
          <ConstraintWizard sessionId={sessionId} />

          {/* Specs Card */}
          <section className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
            <h3 style={{ fontSize: '1.1rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Layers size={18} /> Hardware Tier Context
            </h3>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--glass-border)', paddingBottom: '0.5rem' }}>
                <span style={{ color: '#888' }}>Tier Selected</span>
                <code style={{ color: 'var(--accent)' }}>{profile?.name || "Tier 1"}</code>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--glass-border)', paddingBottom: '0.5rem' }}>
                <span style={{ color: '#888' }}>Max Workers</span>
                <code style={{ color: 'var(--accent)' }}>{profile?.max_workers || 2}</code>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--glass-border)', paddingBottom: '0.5rem' }}>
                <span style={{ color: '#888' }}>RAG Engine</span>
                <code style={{ color: 'var(--accent)' }}>{profile?.rag_mode || "SQLite FTS"}</code>
              </div>
            </div>
          </section>

        </div>

      </div>

      {/* Real-time SSE Log Stream (Footer Mini) */}
      <footer className="glass-panel" style={{ marginTop: 'auto', padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem', fontSize: '0.85rem' }}>
        <Terminal size={16} color="var(--text-secondary)" />
        <span style={{ color: 'var(--text-secondary)' }}>Status:</span>
        <span style={{ color: 'var(--success)' }}>Adaptive Gateway Connected</span>
        <div style={{ marginLeft: 'auto', display: 'flex', gap: '1rem' }}>
          <span style={{ color: '#555' }}>V1.0 - ZeroClaw Core</span>
        </div>
      </footer>

    </div>
  );
}
