# ZeroClaw Adaptive Core v1.0
## Open Zero Plan - Business Agent Intelligent Suite

**Status**: 🟡 Production Early Access (v1.0)  
**Author**: Roberto Eduardo Celis Robles for **FondoThothAC**  
**Architecture**: ZeroClaw Adaptive v2.0

---

### 🎯 Visión General
ZeroClaw es un ecosistema de agentes de negocios autónomos diseñado para ejecutarse localmente, optimizando el uso de modelos de lenguaje pequeños (SLM) mediante una arquitectura **Hardware-Aware**. Permite la investigación, análisis y generación de planes de negocio de alta calidad (25-50 páginas) respetando estrictamente los **"Candados" (Field Locking)** definidos por el usuario.

### 🚀 Características Principales
- **Perfiles Adaptativos**: Detección automática de hardware para ajustar modelos (Tier 0 al Tier 4).
- **Enrutamiento por Tarea**: Qwen 2.5 para lógica estructurada (JSON) y Gemma 2 para prosa persuasiva.
- **Gestión de Memoria Agresiva**: Uso de `keep_alive=0s` para maximizar la disponibilidad de RAM/VRAM en equipos limitados.
- **Filtro de Candados (validate_locks)**: Garantía técnica de que la IA nunca sobrescribirá los datos maestros del usuario.
- **Streaming SSE**: Actualizaciones en tiempo real del progreso del agente directamente a VisionIA (Frontend).

### 🛠️ Estructura del Proyecto
- `/gateway`: API centralizada con FastAPI y Colas Redis.
- `/src/hardware`: Motor de detección y selección de perfiles.
- `/src/pipeline`: Orquestación de generación por secciones.
- `/skills`: Habilidades nativas y lógica de negocio.
- `/profiles`: Configuraciones de hardware en formato JSON.

### 📦 Instalación
1. Clonar el repositorio.
2. Asegurar que Docker y Ollama estén instalados.
3. Ejecutar el instalador adaptativo:
   ```bash
   chmod +x install.sh
   ./install.sh
   ```

### ⚖️ Licencia y Propiedad Intelectual
**Copyright (c) 2026 FondoThothAC / Roberto Eduardo Celis Robles. Todos los derechos reservados.**

Este código es propiedad privada y confidencial. Se publica exclusivamente para fines de **auditoría y transparencia**. 
- **PROHIBIDA** la distribución, modificación o reproducción con fines comerciales.
- **PROHIBIDO** el uso de este software para crear derivados sin autorización expresa del propietario.
- El derecho de **monetización** y explotación comercial pertenece exclusivamente a FondoThothAC.
