export interface HardwareProfile {
  name: string;
  models: {
    structured: string;
    prose: string;
  };
  max_workers: number;
  rag_mode: string;
}

export interface SystemStatus {
  status: "healthy" | "degraded";
  profile: string;
  health: {
    passed: boolean;
    warnings: string[];
    errors: string[];
    recommendations: string[];
  };
}

class ZeroClawClientV3 {
  private baseUrl = "http://localhost:3002";
  private wsUrl = "ws://localhost:3002/ws/chat";

  async getHealth(): Promise<SystemStatus> {
    const res = await fetch(`${this.baseUrl}/`);
    return res.json();
  }

  async startPlan(idea: string): Promise<{ session_id: string }> {
    const res = await fetch(`${this.baseUrl}/api/plans/start`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: "industrial_default",
        idea,
        industry: "general",
        region: "México",
        locked_fields: {}
      })
    });
    return res.json();
  }

  connectChat(sessionId: string, onMessage: (data: any) => void): WebSocket {
    const ws = new WebSocket(`${this.wsUrl}/${sessionId}`);
    ws.onmessage = (ev) => onMessage(JSON.parse(ev.data));
    return ws;
  }
}

export const zeroclaw = new ZeroClawClientV3();
