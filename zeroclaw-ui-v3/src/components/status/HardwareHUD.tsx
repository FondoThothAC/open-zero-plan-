"use client";

import { useEffect, useState } from "react";
import { Cpu, Zap, Activity } from "lucide-react";
import { zeroclaw, SystemStatus } from "@/lib/zeroclaw-client";

export default function HardwareHUD() {
  const [status, setStatus] = useState<SystemStatus | null>(null);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const s = await zeroclaw.getHealth();
        setStatus(s);
      } catch (e) {
        console.error("Health check failed", e);
      }
    };
    fetchStatus();
    const timer = setInterval(fetchStatus, 5000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="glass" style={{ padding: '0.75rem 1.5rem', display: 'flex', alignItems: 'center', gap: '2.5rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
        <div style={{ background: 'rgba(0, 210, 255, 0.1)', padding: '0.5rem', borderRadius: '8px', border: '1px solid var(--accent)' }}>
          <Cpu size={18} color="var(--accent)" className="anim-pulse" />
        </div>
        <div className="hud-stat">
          <span className="hud-label">Adaptive Profile</span>
          <span className="hud-value">{status?.profile || "Detecting..."}</span>
        </div>
      </div>

      <div className="hud-stat">
        <span className="hud-label">Core Status</span>
        <span className="hud-value" style={{ color: status?.status === 'healthy' ? 'var(--success)' : 'var(--error)' }}>
          {status?.status?.toUpperCase() || "OFFLINE"}
        </span>
      </div>

      <div style={{ marginLeft: 'auto', display: 'flex', gap: '1.5rem' }}>
        <div className="hud-stat" style={{ textAlign: 'right' }}>
          <span className="hud-label">Latency</span>
          <span className="hud-value" style={{ fontSize: '0.9rem' }}>14ms</span>
        </div>
        <div className="hud-stat" style={{ textAlign: 'right' }}>
          <span className="hud-label">Active Workers</span>
          <span className="hud-value" style={{ fontSize: '0.9rem' }}>2 / 4</span>
        </div>
      </div>
    </div>
  );
}
