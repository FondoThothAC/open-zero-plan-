"use client";

import { useState } from "react";
import { Lock, Unlock, ShieldCheck, Plus } from "lucide-react";
import { zeroclaw } from "@/lib/zeroclaw-client";

interface Constraint {
  field: string;
  value: string;
  isLocked: boolean;
}

export default function ConstraintWizard({ sessionId }: { sessionId: string }) {
  const [constraints, setConstraints] = useState<Constraint[]>([
    { field: "company_name", value: "", isLocked: false },
    { field: "initial_investment", value: "", isLocked: false },
    { field: "target_market", value: "", isLocked: false }
  ]);

  const toggleLock = async (index: number) => {
    const updated = [...constraints];
    const c = updated[index];
    
    if (!c.value) return;

    try {
      if (!c.isLocked) {
        // Enviar candado al backend
        await fetch(`http://localhost:3002/api/fields/lock`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            session_id: sessionId || "temp-session",
            field_path: c.field,
            value: c.value,
            reason: "User defined constraint"
          })
        });
        c.isLocked = true;
      } else {
        // En producción aquí iría un unlock endpoint si existiera
        c.isLocked = false;
      }
      setConstraints(updated);
    } catch (e) {
      console.error("No se pudo aplicar el candado:", e);
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.2rem', borderColor: 'rgba(0, 210, 255, 0.2)' }}>
      <h3 style={{ fontSize: '1.1rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <ShieldCheck size={18} color="var(--accent)" /> Constraint Wizard
      </h3>
      
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {constraints.map((c, i) => (
          <div key={c.field} style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: '0.7rem', color: '#666', marginBottom: '0.2rem', textTransform: 'uppercase' }}>{c.field.replace('_', ' ')}</div>
              <input 
                type="text"
                disabled={c.isLocked}
                value={c.value}
                onChange={(e) => {
                  const u = [...constraints];
                  u[i].value = e.target.value;
                  setConstraints(u);
                }}
                placeholder="Introducir valor..."
                style={{
                  width: '100%',
                  background: c.isLocked ? 'rgba(0,210,255,0.05)' : 'rgba(255,255,255,0.03)',
                  border: `1px solid ${c.isLocked ? 'var(--accent)' : 'var(--glass-border)'}`,
                  borderRadius: '8px',
                  padding: '0.6rem',
                  color: c.isLocked ? 'var(--accent)' : '#fff',
                  fontSize: '0.9rem',
                  outline: 'none'
                }}
              />
            </div>
            <button 
              onClick={() => toggleLock(i)}
              style={{
                marginTop: '1.1rem',
                background: c.isLocked ? 'var(--accent)' : 'transparent',
                border: `1px solid ${c.isLocked ? 'var(--accent)' : 'var(--glass-border)'}`,
                borderRadius: '8px',
                width: '38px',
                height: '38px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
                color: c.isLocked ? '#000' : 'var(--text-secondary)'
              }}
            >
              {c.isLocked ? <Lock size={16} /> : <Unlock size={16} />}
            </button>
          </div>
        ))}
      </div>

      <button style={{ 
        marginTop: '0.5rem', 
        background: 'transparent', 
        border: '1px dashed var(--glass-border)', 
        borderRadius: '8px', 
        padding: '0.6rem', 
        color: '#666', 
        fontSize: '0.8rem',
        cursor: 'pointer',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '0.5rem'
      }}>
        <Plus size={14} /> Añadir Candado Personalizado
      </button>
    </div>
  );
}
