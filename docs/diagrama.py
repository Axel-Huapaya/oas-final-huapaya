"""Genera arquitectura.drawio y arquitectura.png desde la misma definicion.
Requiere: pip install diagrams playwright"""
import base64, html, os
import diagrams
from playwright.sync_api import sync_playwright

AQUI = os.path.dirname(os.path.abspath(__file__))
ICONOS = os.path.join(os.path.dirname(os.path.dirname(diagrams.__file__)), "resources", "aws")
W, H = 1500, 960

# id: (x, y, etiqueta, icono png, shape de draw.io)
N = {
 "user": (40, 150, "Clientes y técnicos", "general/users.png", "users"),
 "cf":   (300, 150, "CloudFront", "network/cloudfront.png", "cloudfront"),
 "s3":   (520, 40, "S3 (web privada, OAC)", "storage/simple-storage-service-s3.png", "s3"),
 "alb":  (300, 330, "ALB (Ingress)", "network/elb-application-load-balancer.png", "application_load_balancer"),
 "nat":  (900, 330, "NAT Gateway", "network/nat-gateway.png", "nat_gateway"),
 "ord":  (300, 520, "ordenes (HPA 2-5)", "compute/elastic-kubernetes-service.png", "eks"),
 "rep":  (100, 520, "repuestos", "compute/elastic-kubernetes-service.png", "eks"),
 "not":  (760, 520, "notificaciones", "compute/elastic-kubernetes-service.png", "eks"),
 "sqs":  (1040, 700, "SQS avisos + DLQ", "integration/simple-queue-service-sqs.png", "sqs"),
 "rds":  (300, 750, "RDS PostgreSQL (3 esquemas)", "database/rds-postgresql-instance.png", "rds"),
 "gh":   (1180, 60, "GitHub Actions (OIDC)", None, None),
 "ecr":  (1180, 230, "Amazon ECR", "compute/ec2-container-registry.png", "ecr"),
 "sm":   (1180, 400, "Secrets Manager", "security/secrets-manager.png", "secrets_manager"),
 "cw":   (1180, 590, "CloudWatch (3 alarmas)", "management/cloudwatch.png", "cloudwatch"),
 "sns":  (1180, 760, "SNS → correo", "integration/simple-notification-service-sns.png", "sns"),
}
# (origen, destino, etiqueta, puntos, posicion de la etiqueta)
E = [
 ("user","cf","HTTPS",[(104,182),(300,182)],(200,172)),
 ("cf","s3","GET estáticos",[(364,165),(440,72),(520,72)],(440,60)),
 ("cf","alb","HTTP /api/*",[(332,230),(332,330)],(380,258)),
 ("alb","ord","REST /api/ordenes",[(332,410),(332,520)],(395,440)),
 ("alb","rep","REST /api/repuestos",[(300,362),(132,362),(132,520)],(135,440)),
 ("alb","not","REST /api/notificaciones",[(364,362),(792,362),(792,520)],(680,352)),
 ("ord","rep","REST interno",[(300,552),(164,552)],(232,542)),
 ("ord","sqs","publica aviso",[(364,575),(560,575),(560,732),(1040,732)],(660,722)),
 ("sqs","not","consume",[(1072,700),(1072,552),(824,552)],(900,542)),
 ("rep","rds","SQL/TLS",[(132,600),(132,782),(300,782)],(135,690)),
 ("ord","rds","SQL/TLS",[(332,600),(332,750)],(362,680)),
 ("not","rds","SQL/TLS",[(792,600),(792,782),(364,782)],(795,690)),
 ("gh","ecr","push de imagen",[(1212,140),(1212,230)],(1270,185)),
 ("gh","ord","kubectl set image",[(1180,90),(1040,90),(1040,470),(980,470)],(1042,200)),
 ("sm","ord","claves (ESO)",[(1180,432),(1070,432),(1070,500),(980,500)],(1115,422)),
 ("cw","sns","alarma",[(1212,670),(1212,760)],(1245,715)),
]
# grupos: x, y, ancho, alto, etiqueta, color
G = [
 (20,262,970,650,"VPC 10.20.0.0/16 · us-east-2 · 2 zonas (a y b)","#8C4FFF"),
 (40,290,930,140,"Subredes públicas (AZ a y b)","#7AA116"),
 (40,450,930,440,"Subredes privadas (AZ a y b)","#00A4A6"),
 (60,478,900,180,"Clúster Amazon EKS fixcel · 3 nodos t3.small","#ED7100"),
]
TITULO = "FixCel — Taller de reparación de celulares · Arquitectura AWS"
LEYENDA = "Morado: VPC · Verde: subred pública · Turquesa: subred privada · Naranja: EKS · RDS alimenta la alarma de CPU, la DLQ la de avisos fallidos y el ALB la de 5XX"

def png():
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Arial" font-size="13">',
         f'<rect width="{W}" height="{H}" fill="white"/><defs><marker id="a" markerWidth="9" markerHeight="9" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8z" fill="#333"/></marker></defs>',
         f'<text x="20" y="26" font-size="20" font-weight="bold">{TITULO}</text><text x="20" y="{H-15}" fill="#444">{LEYENDA}</text>']
    for x,y,w,h,t,c in G:
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{c}" stroke-width="2" rx="6"/><text x="{x+w-10}" y="{y+18}" text-anchor="end" fill="{c}" font-weight="bold">{t}</text>')
    for _,_,t,p,(lx,ly) in E:
        s.append(f'<polyline points="{" ".join(f"{a},{b}" for a,b in p)}" fill="none" stroke="#333" stroke-width="1.4" marker-end="url(#a)"/>')
        s.append(f'<text x="{lx}" y="{ly}" text-anchor="middle" font-size="12" style="paint-order:stroke" stroke="white" stroke-width="4">{t}</text>')
    for x,y,t,icono,_ in N.values():
        if icono:
            b = base64.b64encode(open(os.path.join(ICONOS, icono),"rb").read()).decode()
            s.append(f'<image x="{x}" y="{y}" width="64" height="64" href="data:image/png;base64,{b}"/>')
        else:
            s.append(f'<rect x="{x}" y="{y}" width="64" height="64" rx="32" fill="#24292f"/><text x="{x+32}" y="{y+37}" fill="white" text-anchor="middle">CI/CD</text>')
        s.append(f'<text x="{x+32}" y="{y+78}" text-anchor="middle" font-weight="bold" style="paint-order:stroke" stroke="white" stroke-width="4">{t}</text>')
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width":W,"height":H}, device_scale_factor=2)
        pg.set_content(f'<body style="margin:0">{"".join(s)}</svg></body>')
        pg.screenshot(path=os.path.join(AQUI,"arquitectura.png")); b.close()

def drawio():
    c = ['<mxCell id="0"/><mxCell id="1" parent="0"/>']
    def v(i,val,st,x,y,w,h):
        c.append(f'<mxCell id="{i}" value="{html.escape(val)}" style="{st}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    v("t",TITULO,"text;fontSize=20;fontStyle=1",20,0,800,30)
    v("l",LEYENDA,"text;fontSize=12",20,H-30,1200,20)
    for k,(x,y,w,h,t,col) in enumerate(G):
        v(f"g{k}",t,f"rounded=0;fillColor=none;strokeColor={col};strokeWidth=2;verticalAlign=top;align=right;fontColor={col};fontStyle=1",x,y,w,h)
    for i,(x,y,t,_,shape) in N.items():
        st = (f"shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{shape};fillColor=#232F3E;strokeColor=#ffffff;" if shape else "ellipse;fillColor=#24292f;strokeColor=none;")
        v(i,t,st+"verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;labelBackgroundColor=#ffffff;",x,y,64,64)
    for k,(a,b,t,p,_) in enumerate(E):
        pts = "".join(f'<mxPoint x="{px}" y="{py}"/>' for px,py in p[1:-1])
        c.append(f'<mxCell id="e{k}" value="{html.escape(t)}" style="endArrow=block;html=1;rounded=0;labelBackgroundColor=#ffffff;" edge="1" parent="1">'
                 f'<mxGeometry relative="1" as="geometry"><mxPoint x="{p[0][0]}" y="{p[0][1]}" as="sourcePoint"/><mxPoint x="{p[-1][0]}" y="{p[-1][1]}" as="targetPoint"/><Array as="points">{pts}</Array></mxGeometry></mxCell>')
    open(os.path.join(AQUI,"arquitectura.drawio"),"w").write(
        f'<mxfile><diagram name="FixCel"><mxGraphModel pageWidth="{W}" pageHeight="{H}"><root>{"".join(c)}</root></mxGraphModel></diagram></mxfile>')

png(); drawio()
