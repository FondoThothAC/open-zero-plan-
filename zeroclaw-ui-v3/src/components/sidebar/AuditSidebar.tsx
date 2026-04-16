"use client";

import { ShieldCheck, FileText, Lock, ChevronRight } from "lucide-react";

export default function AuditSidebar({ sessionId }: { sessionId: string | null }) {
  // En un entorno industrial real, esto se sincronizaría vía SSE o WebSocket.
  // Por ahora, mostraremos la estructura de auditoría CBIT-01 esperada.
  
  const sections = [
    { name: "1. Descripción General", status: 100 },
    { name: "2. Planeación Estratégica", status: 85 },
    { name: "3. Mercado & Embalaje", status: 40 },
    { name: "4. Finanzas & Cap. Trabajo", status: 0 },
  ];

  return (
    <aside style={{ width: 'var(--sidebar-w)', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Locked Fields Card */}
      <section className="glass" style={{ padding: '1.25rem' }}>
        <h3 style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
          <Lock size={14} /> LEYES INMUTABLES 🔒
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
           {!sessionId ? (
             <div style={{ fontSize: '0.75rem', color: '#555', fontStyle: 'italic' }}>Esperando activación de sesión...</div>
           ) : (
             <div style={{ background: 'rgba(0, 210, 255, 0.05)', padding: '0.5rem', borderRadius: '8px', border: '1px dashed var(--accent)' }}>
               <code style={{ fontSize: '0.7rem', color: 'var(--accent)' }}>finance.source: internal_only</code>
             </div>
           )}
        </div>
      </section>

      {/* Audit Progress Card */}
      <section className="glass" style={{ padding: '1.25rem', flex: 1 }}>
        <h3 style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.25rem' }}>
          <ShieldCheck size={14} /> CUMPLIMIENTO CBIT-01
        </h3>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
          {sections.map((s, i) => (
            <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem' }}>
                <span style={{ color: '#aaa' }}>{s.name}</span>
                <span style={{ color: 'var(--accent)' }}>{s.status}%</span>
              </div>
              <div style={{ width: '100%', height: '4px', background: 'rgba(255,255,255,0.03)', borderRadius: '2px' }}>
                <div style={{ width: `${s.status}%`, height: '100%', background: 'var(--accent)', borderRadius: '2px', transition: 'width 0.5s ease' }}></div>
              </div>
            </div>
          ))}
        </div>

        <div style={{ marginTop: '2rem' }}>
          <button 
            disabled={!sessionId}
            style={{ 
              width: '100%', padding: '0.75rem', borderRadius: '8px', 
              background: sessionId ? 'white' : 'rgba(255,255,255,0.05)', 
              color: '#000', border: 'none', fontWeight: 600, fontSize: '0.85rem',
              cursor: sessionId ? 'pointer' : 'not-allowed', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem'
            }}
          >
            <FileText size={16} /> EXPORTAR PDF OFICIAL
          </button>
        </div>
      </section>
    </aside>
  );
}
