/**
 * ZeroClaw Client - Open Zero Plan
 * Manejador de comunicación con el Gateway ZeroClaw Core
 */

export interface HardwareProfile {
  name: string;
  runtime: string;
  models: {
    structured: string;
    prose: string;
  };
  max_workers: number;
  rag_mode: string;
}

export interface SessionStatus {
  session_id: string;
  status: string;
  progress: Record<string, number>;
  locked_fields: Record<string, any>;
}

class ZeroClawClient {
  private baseUrl: string;

  constructor(baseUrl: string = "http://localhost:3002") {
    this.baseUrl = baseUrl;
  }

  /**
   * Obtiene el perfil de hardware activo
   */
  async getProfile(): Promise<any> {
    const res = await fetch(`${this.baseUrl}/api/profile`);
    if (!res.ok) throw new Error("Error conectando con ZeroClaw Gateway");
    return res.json();
  }

  /**
   * Inicia un nuevo plan de negocio
   */
  async startPlan(data: {
    user_id: string;
    idea: string;
    industry: string;
    region: string;
  }): Promise<{ session_id: string }> {
    const res = await fetch(`${this.baseUrl}/api/plans/start`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error("No se pudo iniciar el plan");
    return res.json();
  }

  /**
   * Se conecta al flujo de eventos SSE
   */
  subscribeToUpdates(sessionId: string, onMessage: (event: any) => void) {
    const eventSource = new EventSource(`${this.baseUrl}/api/sse/${sessionId}`);
    
    eventSource.onmessage = (event) => {
      const data = JSON.parse(event.data);
      onMessage(data);
    };

    eventSource.onerror = (err) => {
      console.error("SSE Error:", err);
      eventSource.close();
    };

    return eventSource;
  }

  /**
   * Conexión WebSocket para el Chat Conversacional
   */
  connectChat(sessionId: string, onMessage: (msg: any) => void): WebSocket {
    const ws = new WebSocket(`ws://localhost:3002/ws/chat/${sessionId}`);
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      onMessage(data);
    };

    ws.onclose = () => {
      console.log("🔌 Chat WebSocket cerrado.");
    };

    ws.onerror = (err) => {
      console.error("❌ Chat WS Error:", err);
    };

    return ws;
  }
}

export const zeroclaw = new ZeroClawClient();
