"use client";

import { useState } from "react";
import { Zap, Play, Terminal as TermIcon } from "lucide-react";
import { zeroclaw } from "@/lib/zeroclaw-client";
import HardwareHUD from "@/components/status/HardwareHUD";
import ReactiveChat from "@/components/chat/ReactiveChat";
import AuditSidebar from "@/components/sidebar/AuditSidebar";

export default function Home() {
  const [idea, setIdea] = useState("");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const startSession = async () => {
    if (!idea.trim() || idea.length < 10) return;
    setLoading(true);
    try {
      const { session_id } = await zeroclaw.startPlan(idea);
      setSessionId(session_id);
    } catch (e) {
      console.error("Failed to start session", e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main style={{ padding: '2rem', height: '100vh', display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      
      {/* Header HUD v3.0 */}
      <HardwareHUD />

      {/* Primary Interaction Area */}
      <div style={{ flex: 1, display: 'flex', gap: '2rem', overflow: 'hidden' }}>
        
        {/* Main Content Area */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '2rem' }}>
           {!sessionId ? (
             <section className="glass" style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '2rem', textAlign: 'center', padding: '4rem' }}>
               <div className="ai-glow" style={{ padding: '2rem', borderRadius: '50%', background: 'rgba(0, 210, 255, 0.05)', border: '1px solid var(--accent)' }}>
                 <Zap size={48} color="var(--accent)" />
               </div>
               <div>
                 <h1 style={{ fontSize: '2.5rem', fontWeight: 700, marginBottom: '0.75rem', letterSpacing: '-1px' }}>ZeroClaw Adaptive Core <span style={{ color: 'var(--accent)' }}>v3.0</span></h1>
                 <p style={{ color: 'var(--text-muted)', fontSize: '1.1rem', maxWidth: '600px' }}>
                   Sistema industrial de generación de planes de negocio CBIT-01 con cumplimiento institucional UNISON.
                 </p>
               </div>
               
               <div style={{ width: '100%', maxWidth: '600px', position: 'relative' }}>
                 <textarea 
                   className="glass"
                   placeholder="Describe el núcleo de tu modelo de negocio..."
                   style={{ width: '100%', height: '120px', padding: '1.25rem', fontSize: '1rem', color: '#fff', outline: 'none', resize: 'none', background: 'rgba(255,255,255,0.02)' }}
                   value={idea}
                   onChange={e => setIdea(e.target.value)}
                 />
                 <button 
                   disabled={loading || idea.length < 10}
                   onClick={startSession}
                   className="ai-glow"
                   style={{ 
                     marginTop: '1.5rem', width: '100%', padding: '1rem', borderRadius: '12px', background: 'var(--accent)', color: '#000', 
                     border: 'none', fontWeight: 700, cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.75rem' 
                   }}
                 >
                   <Play size={18} fill="currentColor" /> {loading ? "ACTIVANDO NÚCLEO NATIVO..." : "ACTIVAR ORQUESTADOR v3.0"}
                 </button>
               </div>
             </section>
           ) : (
             <ReactiveChat sessionId={sessionId} />
           )}
        </div>

        {/* Audit Tier Sidebar */}
        <AuditSidebar sessionId={sessionId} />

      </div>

      {/* Footer Industrial Info */}
      <footer style={{ display: 'flex', justifyContent: 'space-between', padding: '0 1rem', fontSize: '0.65rem', color: '#444' }}>
        <div style={{ display: 'flex', gap: '2rem' }}>
          <span>ENGINE: ZC-ADAPTIVE-2026-X</span>
          <span>COMPLIANCE: CBIT-01 / UNISON</span>
        </div>
        <div>
          <span>PROTECTED BY SHA256 INTEGRITY GUARD</span>
        </div>
      </footer>
    </main>
  );
}
