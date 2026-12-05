"""Genera docs/informe.pdf. Inserta las capturas de docs/evidencias/*.png si existen.
Requiere: pip install reportlab"""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

CODIGO = "PENDIENTE"  # <- tu código de estudiante
PROBLEMAS = []        # <- agrega ("problema", "solución") con lo que TE pase al desplegar

D = os.path.dirname(os.path.abspath(__file__))
E = getSampleStyleSheet()
ANCHO = A4[0] - 4 * cm
H = lambda t: Paragraph(t, E["Heading2"])
P = lambda t: Paragraph(t, E["BodyText"])

def tabla(filas, anchos):
    t = Table([[P(c) for c in f] for f in filas], colWidths=[ANCHO * a for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde8f5")), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t

def imagen(ruta, ancho=ANCHO, alto=8 * cm):
    i = Image(ruta); r = min(ancho / i.imageWidth, alto / i.imageHeight)
    i.drawWidth, i.drawHeight = i.imageWidth * r, i.imageHeight * r
    return i

def md_tablas(ruta):
    """Convierte las tablas de un .md en tablas del PDF."""
    grupos, actual = [], []
    for l in open(ruta, encoding="utf-8").read().splitlines() + [""]:
        if l.startswith("|"):
            celdas = [c.strip().replace("**", "") for c in l.strip("|").split("|")]
            if not set("".join(celdas)) <= set("-: "):
                actual.append(celdas)
        elif actual:
            grupos.append(actual); actual = []
    return grupos

s = [Spacer(1, 5 * cm), Paragraph("S13 | AP10 · Despliegue de Arquitectura Cloud en AWS", E["Title"]),
     Paragraph("FixCel, taller de reparación de celulares", E["Heading1"]),
     P("Estudiante: Axel Victor Huapaya Huari"), P(f"Código: {CODIGO}"),
     P("Curso: Orquestadores y Automatización de Software · Docente: Jean Carlos Simón Rojas"), P("Diciembre 2026"), PageBreak()]

casos = md_tablas(os.path.join(D, "caso.md"))
s += [H("1. El caso"), P("Taller (ficticio) que anota equipos en un cuaderno y cuenta repuestos a mano: ofrece piezas agotadas, calcula mal los totales y los clientes llaman para saber el estado. Usuarios: recepcionista, técnico y cliente."),
      tabla(casos[0], [.1, .55, .35]), Spacer(1, 8), tabla(casos[1], [.17, .2, .45, .18]), PageBreak()]

s += [H("2. Diagrama de arquitectura"), imagen(os.path.join(D, "arquitectura.png"), alto=12 * cm), Spacer(1, 8),
      tabla([["Componente", "Servicio AWS", "Por qué"],
             ["Entrada única", "CloudFront", "HTTPS y un solo dominio para web y API"], ["Frontend", "S3 con OAC", "Estático, barato y privado"],
             ["Enrutamiento", "ALB (Ingress)", "Una ruta por microservicio"], ["Red", "VPC, 2 AZ, 1 NAT", "Nodos y base privados con costo controlado"],
             ["repuestos, ordenes, notificaciones", "EKS", "Orquestación, probes, HPA y PDB"], ["Base de datos", "RDS PostgreSQL", "Relacional y privada"],
             ["Cola y DLQ", "SQS", "Avisos desacoplados con reintentos"], ["Imágenes", "ECR", "Etiquetas inmutables"],
             ["Credenciales", "Secrets Manager + ESO", "Sin claves en Git"], ["CI/CD", "GitHub Actions + OIDC", "Sin llaves de acceso"],
             ["Monitoreo", "CloudWatch + SNS", "Alarmas por correo"]], [.3, .27, .43]), PageBreak()]

fases = [("Fase 1 · Caso y diseño", [("f1-classroom", "Comentario en Classroom")]),
         ("Fase 2 · Microservicios y Docker", [("f2-compose", "docker compose ps"), ("f2-casos", "Casos de uso en local")]),
         ("Fase 3 · Terraform", [("f3-apply", "terraform apply"), ("f3-consola", "Recursos en la consola"), ("f3-rds-privado", "RDS Publicly accessible: No")]),
         ("Fase 4 · EKS", [("f4-getall", "kubectl get all"), ("f4-ingress", "Descripción del Ingress"), ("f4-cloudfront", "Casos de uso en CloudFront")]),
         ("Fase 5 · CI/CD", [("f5-pipeline", "Pipeline exitoso"), ("f5-antes", "Antes del cambio"), ("f5-despues", "Después del cambio")]),
         ("Fase 6 · Monitoreo, carga, costo y limpieza", [("f6-alarma", "Correo de alarma"), ("f6-hpa", "kubectl get hpa -w"), ("f6-calculadora", "Pricing Calculator"), ("f6-destroy", "Consola vacía")])]
s.append(H("3. Evidencias"))
faltan = []
for titulo, items in fases:
    s.append(Paragraph(titulo, E["Heading3"]))
    for nombre, desc in items:
        ruta = os.path.join(D, "evidencias", nombre + ".png")
        s.append(P(f"<b>{desc}</b>"))
        if os.path.exists(ruta):
            s += [imagen(ruta, alto=7 * cm), Spacer(1, 6)]
        else:
            s.append(P(f"<font color='red'>PENDIENTE: evidencias/{nombre}.png</font>")); faltan.append(nombre)

s.append(H("4. Decisiones de arquitectura (ADR)"))
s.append(tabla([["ADR", "Decisión", "Consecuencia principal"],
                ["001 Fronteras", "repuestos, ordenes y notificaciones", "Independencia, sin transacción única"],
                ["002 Datos", "Una instancia RDS, esquema y usuario por servicio", "Aislamiento a bajo costo, punto único de falla"],
                ["003 Avisos", "SQS con DLQ; REST para stock", "Desacople; exige evitar duplicados"]], [.2, .4, .4]))
costos = md_tablas(os.path.join(D, "costos.md"))
s += [H("5. Costos y registro de créditos"), P("Estimación mensual aproximada, 24/7:"), tabla(costos[0], [.7, .3]), Spacer(1, 8), tabla(costos[1], [.2, .2, .2, .2, .2])]
s.append(H("6. Problemas encontrados y solución"))
s.append(tabla([["Problema", "Solución"]] + (PROBLEMAS or [("PENDIENTE: lo que ocurra en tu despliegue", "PENDIENTE")]), [.5, .5]))

doc = SimpleDocTemplate(os.path.join(D, "informe.pdf"), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm)
doc.build(s)
print("informe.pdf:", doc.page, "páginas (máximo 15). Capturas pendientes:", ", ".join(faltan) or "ninguna")
