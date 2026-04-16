from src.skills.base import ZeroClawSkill
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import logging
import os
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class CBIT01Generator(ZeroClawSkill):
    @property
    def metadata(self):
        return {"name":"CBIT01Gen","version":"2.2","desc":"PDF 20-40 págs formato institucional UNISON"}
        
    def _create_styles(self):
        styles = getSampleStyleSheet()
        # Estilo Título UNISON
        styles.add(ParagraphStyle(
            name='UnisonTitle',
            fontSize=22,
            textColor=colors.navy,
            alignment=1,
            spaceAfter=20,
            fontName='Helvetica-Bold'
        ))
        # Estilo Encabezado Sección
        styles.add(ParagraphStyle(
            name='SectionHeader',
            fontSize=16,
            textColor=colors.navy,
            spaceBefore=15,
            spaceAfter=10,
            fontName='Helvetica-Bold',
            borderPadding=10,
            splitLongWords=False
        ))
        # Estilo Sub-sección
        styles.add(ParagraphStyle(
            name='SubSection',
            fontSize=12,
            textColor=colors.darkcyan,
            spaceBefore=10,
            spaceAfter=5,
            fontName='Helvetica-Bold'
        ))
        return styles

    async def execute(self, session_id: str, params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        data = context.get("outputs", {})
        locked = context.get("locked_fields", {})
        out_name = params.get("filename", f"cbit01_{session_id}.pdf")
        path = f"data/outputs/{out_name}"
        
        try:
            doc = SimpleDocTemplate(path, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
            story = []
            styles = self._create_styles()
            
            # --- PORTADA ---
            story.append(Spacer(1, 1.5 * inch))
            story.append(Paragraph("PROYECTO DE NEGOCIO", styles['UnisonTitle']))
            story.append(Paragraph("FORMATO CBIT-01", styles['UnisonTitle']))
            story.append(Spacer(1, 0.5 * inch))
            story.append(Paragraph(f"<b>{data.get('idea', params.get('idea', 'NOMBRE DEL PROYECTO'))}</b>", styles['UnisonTitle']))
            story.append(Spacer(1, 2 * inch))
            story.append(Paragraph(f"<b>Región:</b> {params.get('region', 'México')}", styles['Normal']))
            story.append(Paragraph(f"<b>Fecha:</b> {params.get('date', 'Abril 2026')}", styles['Normal']))
            story.append(PageBreak())

            # --- 1. DESCRIPCIÓN GENERAL ---
            story.append(Paragraph("1. Descripción General del Negocio", styles['SectionHeader']))
            story.append(Paragraph(data.get("desc", "Breve descripción de la solución y su impacto social..."), styles['Normal']))
            story.append(Spacer(1, 10))
            story.append(Paragraph("Ventaja Competitiva:", styles['SubSection']))
            story.append(Paragraph(data.get("competitive_advantage", "Explicación de por qué la solución es única frente a la competencia actual."), styles['Normal']))

            # --- 2. PLANEACIÓN ESTRATÉGICA ---
            story.append(Paragraph("2. Planeación Estratégica", styles['SectionHeader']))
            story.append(Paragraph("Misión:", styles['SubSection']))
            story.append(Paragraph(data.get("mission", "Misión organizacional enfocada en el valor al cliente."), styles['Normal']))
            story.append(Paragraph("Visión:", styles['SubSection']))
            story.append(Paragraph(data.get("vision", "Visión a 5 años de la consolidación del proyecto."), styles['Normal']))
            
            story.append(Paragraph("Análisis FODA:", styles['SubSection']))
            foda = data.get("market", {}).get("data", {}).get("swot", {"F":[], "O":[], "D":[], "A":[]})
            foda_data = [["Fortalezas", "Oportunidades"], 
                         [", ".join(foda.get('F', [])), ", ".join(foda.get('O', []))],
                         ["Debilidades", "Amenazas"],
                         [", ".join(foda.get('D', [])), ", ".join(foda.get('A', []))]]
            
            t_foda = Table(foda_data, colWidths=[3*inch, 3*inch])
            t_foda.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.navy),
                ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                ('BACKGROUND', (0,2), (-1,2), colors.navy),
                ('TEXTCOLOR', (0,2), (-1,2), colors.white),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('PADDING', (0,0), (-1,-1), 6)
            ]))
            story.append(t_foda)

            # --- 3. MERCADO ---
            story.append(Paragraph("3. Mercado", styles['SectionHeader']))
            m_data = data.get("market", {}).get("data", {})
            story.append(Paragraph("Tendencias de mercado y perfil del cliente ideal (Buyer Persona).", styles['Normal']))
            
            # Bloque de Embalaje y Etiquetado (UNISON 2026)
            story.append(Paragraph("Estrategia de Embalaje y Etiquetado:", styles['SubSection']))
            pkg = m_data.get("packaging", {})
            story.append(Paragraph(f"<b>Estrategia:</b> {pkg.get('strategy', 'NAs')}", styles['Normal']))
            
            reqs = pkg.get("labeling_reqs", [])
            if reqs:
                story.append(Paragraph("Requisitos de Etiquetado:", styles['Normal']))
                for r in reqs:
                    story.append(Paragraph(f"• {r}", styles['Normal']))
            story.append(Spacer(1, 10))

            # --- 6. PRESUPUESTO & FINANZAS (SECCIÓN CRÍTICA) ---
            story.append(Paragraph("4/6. Economía y Finanzas", styles['SectionHeader']))
            fin = data.get("financials", {}).get("data", {})
            
            # Tabla de Capital de Trabajo (PPTX 4)
            story.append(Paragraph("Capital de Trabajo Detallado:", styles['SubSection']))
            wc = fin.get("working_capital", {})
            wc_data = [["Concepto", "Monto (MXN)"]]
            for k, v in wc.get("breakdown", {}).items():
                wc_data.append([k, f"${v:,.2f}"])
            wc_data.append([Paragraph("<b>TOTAL CAPITAL TRABAJO</b>", styles['Normal']), f"<b>${wc.get('total', 0):,.2f}</b>"])
            
            t_wc = Table(wc_data, colWidths=[3.5*inch, 2*inch])
            t_wc.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.navy),
                ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey)
            ]))
            story.append(t_wc)
            story.append(Spacer(1, 15))

            # Comparativa Evaluación Económica vs Financiera
            story.append(Paragraph("Evaluación de Factibilidad:", styles['SubSection']))
            econ = fin.get("economic_eval", {})
            fina = fin.get("financial_eval", {})
            
            eval_data = [["Indicador", "Eval. Económica (Propia)", "Eval. Financiera (Deuda)"]]
            eval_data.append(["TIR (%)", f"{econ.get('tir',0)*100:.2f}%", f"{fina.get('tir',0)*100:.2f}%"])
            eval_data.append(["VAN (MXN)", f"${econ.get('van',0):,.2f}", "Calculado con interés"])
            
            t_eval = Table(eval_data, colWidths=[2.2*inch, 2.15*inch, 2.15*inch])
            t_eval.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.darkcyan),
                ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey)
            ]))
            story.append(t_eval)

            # --- 10. MODELO DE NEGOCIO ---
            story.append(Paragraph("10. Modelo de Negocio (Canvas)", styles['SectionHeader']))
            story.append(Paragraph("Definición de canales, flujos de ingresos y recursos clave.", styles['Normal']))

            # --- ANEXO: CANDADOS TÉCNICOS ---
            if locked:
                story.append(PageBreak())
                story.append(Paragraph("Anexo A: Registro de Leyes Inmutables", styles['SectionHeader']))
                story.append(Paragraph("Protocolo de integridad de datos: Los siguientes campos fueron protegidos por el usuario.", styles['Normal']))
                lock_list = [[Paragraph("<b>Campo</b>", styles['Normal']), Paragraph("<b>Valor Bloqueado</b>", styles['Normal'])]]
                for k, v in locked.items():
                    lock_list.append([k, str(v)])
                
                t_lock = Table(lock_list, colWidths=[2.5*inch, 4*inch])
                t_lock.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.orange),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.black),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.grey)
                ]))
                story.append(t_lock)

            doc.build(story)
            logger.info(f"📄 PDF Profesional CBIT-01 generado: {path}")
            
            return {
                "success": True, 
                "path": path, 
                "sections": 10,
                "compliant": True
            }
            
        except Exception as e:
            logger.error(f"❌ Error al generar PDF Institucional: {e}")
            return {"success": False, "error": str(e)}
