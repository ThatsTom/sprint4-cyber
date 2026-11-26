"""Gera apenas artefatos documentais locais, sem executar a aplicação ou acessar rede."""
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZIP_DEFLATED
import base64
import html
import json
import re
import textwrap
import os
from urllib.parse import quote

from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                              TableStyle, Image, PageBreak, KeepTogether)

ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS = ROOT / 'evidencias' / 'diagramas'
DIAGRAMS.mkdir(exist_ok=True)
FONT_DIR = Path(os.environ.get('AGRISHIELD_DOCUMENT_FONT_DIR', 'C:/Windows/Fonts'))
FONT_FILES = ('arial.ttf', 'arialbd.ttf', 'ariali.ttf', 'arialbi.ttf')
if not (FONT_DIR / FONT_FILES[0]).is_file():
    # A geração não depende de uma pasta de venv externa ou da instalação da aplicação.
    for candidate in (Path('/usr/share/fonts/truetype/dejavu'), Path('/Library/Fonts')):
        names = ('DejaVuSans.ttf','DejaVuSans-Bold.ttf','DejaVuSans-Oblique.ttf','DejaVuSans-BoldOblique.ttf')
        if (candidate / names[0]).is_file():
            FONT_DIR, FONT_FILES = candidate, names
            break
if not (FONT_DIR / FONT_FILES[0]).is_file():
    raise FileNotFoundError('Defina AGRISHIELD_DOCUMENT_FONT_DIR com fontes Arial ou DejaVu Sans.')
GREEN = '#075743'
INK = '#163c34'
MUTED = '#4e625c'
PALE = '#edf5f1'


def font(size=25, bold=False):
    return ImageFont.truetype(str(FONT_DIR / FONT_FILES[1 if bold else 0]), size)


def centered(draw, box, label, size=27, fill=INK):
    x0, y0, x1, y1 = box
    lines = label.split('\n')
    y = (y0 + y1) / 2 - len(lines) * (size + 8) / 2
    for line in lines:
        draw.text(((x0 + x1) / 2, y), line, font=font(size, True), fill=fill, anchor='mt')
        y += size + 8


def box(draw, xy, label, fill=PALE, size=26):
    draw.rounded_rectangle(xy, radius=18, fill=fill, outline='#97b5a7', width=2)
    centered(draw, xy, label, size)


def arrow(draw, start, end, color=GREEN):
    import math
    draw.line([start, end], fill=color, width=5)
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    p1 = (end[0]-17*math.cos(ang-0.5), end[1]-17*math.sin(ang-0.5))
    p2 = (end[0]-17*math.cos(ang+0.5), end[1]-17*math.sin(ang+0.5))
    draw.polygon([end, p1, p2], fill=color)


def make_diagrams(only_architecture=False):
    im = PILImage.new('RGB', (1600, 790), 'white')
    d = ImageDraw.Draw(im)
    d.text((50, 30), 'Arquitetura final do AgriShield', font=font(42, True), fill=GREEN)
    d.text((50, 88), 'Interface, processamento e persistência', font=font(25), fill=MUTED)
    box(d, (50, 175, 470, 310), 'Usuário / React + Vite\nCadastro e inventário')
    box(d, (590, 175, 1010, 310), 'API FastAPI\nAutenticação e serviços')
    box(d, (1130, 175, 1550, 310), 'Supabase\n12 tabelas de negócio')
    arrow(d, (472, 242), (580, 242))
    arrow(d, (1012, 242), (1120, 242))
    box(d, (50, 420, 470, 555), 'Supabase Auth\nOTP / aprovação')
    box(d, (590, 420, 1010, 555), 'Fontes / ETL\nClima e território')
    box(d, (1130, 420, 1550, 555), 'Regras determinísticas\nScores / alertas / PDF')
    arrow(d, (260, 417), (260, 319))
    arrow(d, (800, 417), (800, 319))
    arrow(d, (1012, 487), (1120, 487))
    arrow(d, (1340, 318), (1340, 410))
    box(d, (590, 635, 1550, 745), 'Contexto selecionado → LLM → briefing validado', size=29)
    arrow(d, (1340, 558), (1340, 625))
    d.text((50, 660), 'A LLM interpreta dados.\nO backend calcula os scores.\nSem ingestão IoT identificada.', font=font(24), fill=MUTED, spacing=10)
    im.save(DIAGRAMS / 'arquitetura.png')
    if only_architecture:
        return

    im = PILImage.new('RGB', (1600, 1010), 'white')
    d = ImageDraw.Draw(im)
    d.text((50, 25), 'Relacionamentos confirmados no Supabase', font=font(39, True), fill=GREEN)
    d.text((50, 80), 'Nomes abreviados abaixo; todas as tabelas têm prefixo agrishield_', font=font(24), fill=MUTED)
    box(d, (40, 340, 440, 500), 'fazendas\nPK id_fazenda', size=30)
    items = [('maquinarios', '1:N · id_maquinario'), ('clima_observacoes', '1:N · fazenda + data'),
             ('geoespacial', '1:0..1 · id_fazenda'), ('dashboard', '1:0..1 · id_fazenda'),
             ('jobs_climaticos', '1:0..1 · id_fazenda'), ('insights_ia', '1:0..1 · id_fazenda'),
             ('inmet', '1:0..1 · id_fazenda'), ('mapbiomas', '1:0..1 · id_fazenda')]
    # Conectores no corredor entre pai e filhos, sem atravessar os rótulos.
    d.line([(440, 420), (550, 420)], fill=GREEN, width=4)
    d.line([(550, 167), (550, 167+7*73)], fill=GREEN, width=4)
    for i, (name, key) in enumerate(items):
        y = 135 + i*73
        arrow(d, (550, y+32), (645, y+32))
        box(d, (655, y, 1550, y+64), name+'   |   '+key, size=25)
    d.text((50, 735), 'Oito FKs para fazendas · ON DELETE CASCADE · sem FK de dono/organização', font=font(24, True), fill=GREEN)
    box(d, (45, 805, 500, 925), 'coordenadas_cep / parametros_score\nBases auxiliares sem FK para fazendas', size=21)
    box(d, (595, 805, 1005, 925), 'login\nusuario_id / aprovado_por', size=24)
    box(d, (1130, 805, 1550, 925), 'auth.users\nIdentidades de usuário', size=24)
    arrow(d, (1008, 865), (1120, 865))
    im.save(DIAGRAMS / 'relacionamentos.png')

    metrics = json.loads((ROOT/'evidencias/supabase/indicadores_agregados.json').read_text(encoding='utf-8'))
    dist = {x['condicao_atual']: x['quantidade'] for x in metrics['dashboard_classes']}
    im = PILImage.new('RGB', (1500, 670), 'white')
    d = ImageDraw.Draw(im)
    d.text((50, 25), 'Condições dos 14 dashboards persistidos', font=font(39, True), fill=GREEN)
    d.text((50, 87), 'Últimos estados com referências entre 30/08 e 21/10/2026; leitura em 25/11/2026', font=font(23), fill=MUTED)
    for i, (label, key, color) in enumerate([('Ideais','IDEAIS','#29846b'), ('Atenção','ATENÇÃO','#d89625'), ('Restrição','RESTRIÇÃO','#b64b45')]):
        y=180+i*120
        n=dist[key]
        d.text((60,y+12),label,font=font(31,True),fill=INK)
        d.rounded_rectangle((300,y,1320,y+65),radius=8,fill='#eff2f0')
        d.rounded_rectangle((300,y,300+1020*n/7,y+65),radius=8,fill=color)
        pct=f'{100*n/14:.2f}'.replace('.',',')
        d.text((1345,y+17),str(n),font=font(30,True),fill=INK)
        d.text((300,y+75),pct+'% dos 14 registros',font=font(22),fill=MUTED)
    d.text((50,605),'Unidade: resumo por fazenda. Não representa uma medição simultânea do portfólio.',font=font(24),fill=MUTED)
    im.save(DIAGRAMS / 'distribuicao_dashboard.png')

    (DIAGRAMS/'arquitetura.mmd').write_text('''flowchart TD
 U[Usuário e frontend React] --> A[API FastAPI]
 U <--> I[Supabase Auth]
 A --> V[Validação de sessão e aprovação]
 A <--> P[Supabase: 12 tabelas]
 A <--> F[Fontes climáticas e territoriais]
 F --> E[ETL e regras determinísticas]
 E --> R[Scores, alertas e PDF]
 R --> U
 A --> C[Contexto selecionado]
 C --> L[LLM: briefing estruturado]
 L --> Q[Validação e cache]
 Q --> U
''', encoding='utf-8')
    (DIAGRAMS/'relacionamentos.mmd').write_text('''erDiagram
 FAZENDAS ||--o{ MAQUINARIOS : id_fazenda
 FAZENDAS ||--o{ CLIMA_OBSERVACOES : id_fazenda
 FAZENDAS ||--o| GEOESPACIAL : id_fazenda
 FAZENDAS ||--o| DASHBOARD : id_fazenda
 FAZENDAS ||--o| JOBS_CLIMATICOS : id_fazenda
 FAZENDAS ||--o| INSIGHTS_IA : id_fazenda
 FAZENDAS ||--o| INMET : id_fazenda
 FAZENDAS ||--o| MAPBIOMAS : id_fazenda
 AUTH_USERS ||--o| LOGIN : usuario_id
 AUTH_USERS o|--o{ LOGIN : aprovado_por
''', encoding='utf-8')


def blocks(text):
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i+=1
            continue
        if s.startswith('```'):
            code=[]; i+=1
            while i<len(lines) and not lines[i].strip().startswith('```'):
                code.append(lines[i]); i+=1
            i+=1
            yield ('code','\n'.join(code)); continue
        if re.match(r'^#{1,6} ',s):
            lev=len(s.split(' ',1)[0])
            yield ('heading',(lev,s[lev+1:])); i+=1; continue
        m=re.match(r'^!\[([^]]*)\]\(([^)]+)\)$',s)
        if m:
            yield ('image',(m.group(1),m.group(2))); i+=1; continue
        if s.startswith('|') and i+1<len(lines) and re.match(r'^\|[ :\- |]+\|$',lines[i+1].strip()):
            rows=[[c.strip() for c in s.strip('|').split('|')]]
            i+=2
            while i<len(lines) and lines[i].strip().startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i+=1
            yield ('table',rows); continue
        para=[s]; previous_hard_break=lines[i].endswith('  '); i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','![','```')):
            para.append(('\n' if previous_hard_break else ' ')+lines[i].strip())
            previous_hard_break=lines[i].endswith('  '); i+=1
        yield ('paragraph',''.join(para))


def inline(text, for_pdf=False):
    s=html.escape(text).replace('\n','<br/>')
    def link(m):
        target=html.unescape(m.group(2))
        if for_pdf and not target.startswith(('http://','https://','#')):
            # URI relativo ao PDF: continua válido depois de extrair o pacote.
            target = quote(target, safe='/#._-')
        return '<a href="'+html.escape(target,quote=True)+'">'+m.group(1)+'</a>'
    s=re.sub(r'\[([^]]+)\]\(([^)]+)\)',link,s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`([^`]+)`',r'<font name="Arial">\1</font>' if for_pdf else r'<code>\1</code>',s)
    return s


def table_widths(headers):
    """Larguras compartilhadas pelo PDF e pelo Word, em proporções da página."""
    n = len(headers)
    header = ' '.join(headers)
    if n == 2:
        return [0.80, 0.20] if 'Integrante' in header else [0.38, 0.62]
    if n == 3:
        if 'Registros' in header: return [0.40,0.12,0.48]
        if 'Peso' in header: return [0.31,0.10,0.59]
        if 'Campos e utilidade' in header: return [0.22,0.39,0.39]
        return [0.24,0.36,0.40]
    if n == 4:
        if 'Requisito' in header: return [0.29,0.25,0.17,0.29]
        return [0.18,0.25,0.29,0.28]
    if n == 5:
        return [0.15,0.22,0.23,0.20,0.20]
    return [1/n] * n


def make_pdf(parsed):
    for name, file in zip(('Arial','Arial-Bold','Arial-Italic','Arial-BoldItalic'), FONT_FILES):
        pdfmetrics.registerFont(TTFont(name,str(FONT_DIR/file)))
    pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial-Italic',boldItalic='Arial-BoldItalic')
    style = {
        'body': ParagraphStyle('body',fontName='Arial',fontSize=10,leading=14.7,textColor=colors.HexColor(INK),spaceAfter=8),
        'title': ParagraphStyle('title',fontName='Arial-Bold',fontSize=29,leading=35,textColor=colors.black,spaceAfter=25),
        'h1': ParagraphStyle('h1',fontName='Arial-Bold',fontSize=17,leading=22,textColor=colors.black,spaceBefore=15,spaceAfter=10,keepWithNext=True),
        'h2': ParagraphStyle('h2',fontName='Arial-Bold',fontSize=12.3,leading=17,textColor=colors.black,spaceBefore=11,spaceAfter=7,keepWithNext=True),
        'cell': ParagraphStyle('cell',fontName='Arial',fontSize=8.2,leading=11,textColor=colors.HexColor(INK),splitLongWords=1),
        'headcell': ParagraphStyle('headcell',fontName='Arial-Bold',fontSize=8.3,leading=11,textColor=colors.white),
        'caption': ParagraphStyle('caption',fontName='Arial-Italic',fontSize=8.5,leading=12,textColor=colors.HexColor(MUTED),spaceBefore=5,spaceAfter=12),
    }
    story=[]
    width=A4[0]-4*cm
    cover=True
    skip_caption = False
    for block_index, (kind, data) in enumerate(parsed):
        if skip_caption:
            skip_caption = False
            continue
        if kind=='heading':
            lev,title=data
            if lev==1:
                story.extend([Spacer(1,1.5*cm),Paragraph('CHALLENGE SPRINT 4',style['h2']),Spacer(1,0.5*cm),Paragraph(inline(title,True),style['title'])])
            else:
                if cover:
                    story.append(Spacer(1,1.5*cm))
                    story.append(Paragraph('AgriShield · Sprint 4 · 26/11/2026',style['caption']))
                    story.append(PageBreak()); cover=False
                story.append(Paragraph(inline(title,True),style['h1' if lev==2 else 'h2']))
        elif kind=='paragraph':
            sty=style['caption'] if data.startswith('Figura ') else style['body']
            story.append(Paragraph(inline(data,True),sty))
        elif kind=='table':
            n=len(data[0])
            sizes=table_widths(data[0])
            # Tabelas com pesos/totais usam uma coluna numérica compacta.
            header=' '.join(data[0])
            if n==3 and 'Registros' in header:
                sizes=[0.40,0.12,0.48]
            if n==3 and 'Peso' in header:
                sizes=[0.31,0.10,0.59]
            if n==3 and 'Evidência' in header:
                sizes=[0.22,0.38,0.40]
            if n==3 and 'Campos e utilidade' in header:
                sizes=[0.22,0.39,0.39]
            cells=[]
            for ri,row in enumerate(data):
                cells.append([Paragraph(inline(c,True),style['headcell' if ri==0 else 'cell']) for c in row])
            t=Table(cells,colWidths=[width*x for x in sizes],repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor(GREEN)),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f0f6f3'),colors.white]),
                ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
                ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
                ('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#D9D9D9')),
            ]))
            story.extend([t,Spacer(1,0.25*cm)])
        elif kind=='image':
            alt,path=data
            p=ROOT/path
            with PILImage.open(p) as im: iw,ih=im.size
            h=width*ih/iw
            maxh=14.5*cm
            w=width
            if h>maxh: w*=maxh/h; h=maxh
            figure = Image(str(p),width=w,height=h,hAlign='CENTER')
            figure_group = []
            # Quando a figura abre uma subseção, o título acompanha a figura.
            # O agrupamento explícito evita o título isolado diante de KeepTogether.
            if story and isinstance(story[-1], Paragraph) and getattr(story[-1].style, 'keepWithNext', False):
                figure_group.append(story.pop())
            figure_group.append(figure)
            if block_index + 1 < len(parsed) and parsed[block_index+1][0] == 'paragraph' and parsed[block_index+1][1].startswith('Figura '):
                caption = Paragraph(inline(parsed[block_index+1][1],True),style['caption'])
                story.append(KeepTogether(figure_group + [caption]))
                skip_caption = True
            else:
                story.append(KeepTogether(figure_group))
        elif kind=='code':
            story.append(Paragraph(html.escape(data).replace('\n','<br/>'),style['cell']))

    def page(canvas,doc):
        canvas.saveState()
        canvas.setFont('Arial',8)
        canvas.setFillColor(colors.HexColor(MUTED))
        if doc.page>1:
            canvas.drawString(2*cm,A4[1]-1.2*cm,'AgriShield | Cibersegurança Cognitiva | Sprint 4')
        canvas.drawString(2*cm,1.0*cm,'AgriShield · Sprint 4 · 26/11/2026')
        canvas.drawRightString(A4[0]-2*cm,1.0*cm,str(doc.page))
        canvas.restoreState()
    doc=SimpleDocTemplate(str(ROOT/'DOCUMENTO_FINAL.pdf'),pagesize=A4,leftMargin=2*cm,rightMargin=2*cm,topMargin=1.75*cm,bottomMargin=1.7*cm,title='AgriShield Documentação Final da Solução',author='Equipe AgriShield',pageCompression=1)
    doc.build(story,onFirstPage=page,onLaterPages=page)


def make_html(parsed):
    out=[]
    skip_caption = False
    for block_index, (kind,data) in enumerate(parsed):
        if skip_caption:
            skip_caption = False
            continue
        if kind=='heading':
            lev,s=data; out.append(f'<h{lev}>'+inline(s)+f'</h{lev}>')
        elif kind=='paragraph': out.append('<p'+(' class="caption"' if data.startswith('Figura ') else '')+'>'+inline(data)+'</p>')
        elif kind=='table':
            out.append('<table>')
            for i,row in enumerate(data):
                tag='th' if i==0 else 'td'
                out.append('<tr>'+''.join(f'<{tag}>'+inline(c)+f'</{tag}>' for c in row)+'</tr>')
            out.append('</table>')
        elif kind=='image':
            alt,p=data; raw=base64.b64encode((ROOT/p).read_bytes()).decode()
            image_tag = '<img alt="'+html.escape(alt)+'" src="data:image/png;base64,'+raw+'">'
            if block_index + 1 < len(parsed) and parsed[block_index+1][0] == 'paragraph' and parsed[block_index+1][1].startswith('Figura '):
                out.append('<figure>'+image_tag+'<figcaption>'+inline(parsed[block_index+1][1])+'</figcaption></figure>')
                skip_caption = True
            else:
                out.append(image_tag)
        elif kind=='code':out.append('<pre>'+html.escape(data)+'</pre>')
    css='''body{font:16px/1.65 Arial,sans-serif;color:#163c34;max-width:1080px;margin:48px auto;padding:0 28px}h1,h2,h3{color:#000;line-height:1.25}h1{font-size:38px}h2{margin-top:38px}table{width:100%;border-collapse:collapse;font-size:14px;margin:20px 0;table-layout:fixed}th{background:#233c50;color:white;text-align:left}td,th{padding:10px;vertical-align:middle;border:1px solid #d9d9d9;overflow-wrap:anywhere}tr:nth-child(even){background:#f0f4f6}img{width:100%;height:auto}figure{margin:24px 0;break-inside:avoid}figcaption,.caption{font-size:13px;color:#4e625c;margin-top:8px}code,a{overflow-wrap:anywhere}code{font-size:.9em}a{color:#075743}@media print{body{margin:0;font-size:10pt}h2,h3{break-after:avoid}table{font-size:8pt}img{max-height:17cm;object-fit:contain}tr{break-inside:avoid}figure{break-inside:avoid-page}}'''
    text='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AgriShield Documentação Final da Solução</title><style>'+css+'</style><body>'+'\n'.join(out)+'</body></html>'
    (ROOT/'DOCUMENTO_FINAL.html').write_text(text,encoding='utf-8')


def make_docx(parsed):
    ns='xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"'
    body=[]; media=[]; links=[]; cover=True
    def run(s,bold=False):
        props='<w:rPr>'+('<w:b/>' if bold else '')+'</w:rPr>'
        chunks=s.split('\n')
        return '<w:r>'+props+'<w:br/>'.join('<w:t xml:space="preserve">'+escape(c)+'</w:t>' for c in chunks)+'</w:r>'
    def runs(s):
        # Preserva ênfase e torna links clicáveis em vez de expor marcação Markdown.
        parts=re.split(r'(\*\*.*?\*\*|`[^`]+`|\[[^]]+\]\([^)]+\))',s)
        out=[]
        for p in parts:
            if not p:continue
            m=re.fullmatch(r'\[([^]]+)\]\(([^)]+)\)',p)
            if m:
                rid='rIdLink'+str(len(links)+1);links.append((rid,m.group(2)))
                out.append('<w:hyperlink r:id="'+rid+'">'+run(m.group(1))+'</w:hyperlink>')
            elif p.startswith('**'):out.append(run(p[2:-2],True))
            elif p.startswith('`'):out.append(run(p[1:-1]))
            else:out.append(run(p))
        return ''.join(out)
    def para(s,style=None,center=False):
        pr=('<w:pStyle w:val="'+style+'"/>' if style else '')+('<w:jc w:val="center"/>' if center else '')
        return '<w:p><w:pPr>'+pr+'</w:pPr>'+runs(s)+'</w:p>'
    for kind,data in parsed:
        if kind=='heading':
            lev,s=data
            if lev==1:
                body.append(para('CHALLENGE SPRINT 4','Subtitle'))
                body.append(para(s,'Title'))
            else:
                if cover:
                    body.append(para('AgriShield · Sprint 4 · 26/11/2026','Caption'))
                    body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>');cover=False
                body.append(para(s,'Heading1' if lev==2 else 'Heading2'))
        elif kind=='paragraph':body.append(para(data,'Caption' if data.startswith('Figura ') else None))
        elif kind=='table':
            n=len(data[0]); widths=[int(9638*p) for p in table_widths(data[0])]
            borders=''.join('<w:'+edge+' w:val="single" w:sz="4" w:color="D9D9D9"/>' for edge in ('top','left','bottom','right','insideH','insideV'))
            t=['<w:tbl><w:tblPr><w:tblW w:w="9638" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblBorders>'+borders+'</w:tblBorders><w:tblCellMar><w:top w:w="90" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="90" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'+''.join('<w:gridCol w:w="'+str(cw)+'"/>' for cw in widths)+'</w:tblGrid>']
            for i,row in enumerate(data):
                t.append('<w:tr>'+('<w:trPr><w:tblHeader/></w:trPr>' if i==0 else '<w:trPr><w:cantSplit/></w:trPr>'))
                for column_index, c in enumerate(row):
                    shade='233C50' if i==0 else ('F0F4F6' if i%2 else 'FFFFFF')
                    t.append('<w:tc><w:tcPr><w:tcW w:w="'+str(widths[column_index])+'" w:type="dxa"/><w:vAlign w:val="center"/><w:shd w:fill="'+shade+'"/></w:tcPr>'+para(c,'TableHeader' if i==0 else 'TableText')+'</w:tc>')
                t.append('</w:tr>')
            t.append('</w:tbl>');body.append(''.join(t));body.append(para(''))
        elif kind=='image':
            alt,p=data;path=ROOT/p;idx=len(media)+1;rid='rIdImage'+str(idx)
            with PILImage.open(path) as im:iw,ih=im.size
            cx=6120000;cy=int(cx*ih/iw)
            if cy>5300000:cx=int(cx*5300000/cy);cy=5300000
            media.append((rid,path))
            drawing=f'''<w:p><w:pPr><w:jc w:val="center"/><w:keepNext/><w:keepLines/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{idx}" name="Figura {idx}" descr="{escape(alt)}"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="{idx}" name="image{idx}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'''
            body.append(drawing)
        elif kind=='code':body.extend(para(s) for s in data.splitlines())
    body.append('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1000" w:right="1134" w:bottom="1000" w:left="1134" w:header="500" w:footer="500"/></w:sectPr>')
    document='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document '+ns+'><w:body>'+''.join(body)+'</w:body></w:document>'
    styles='''<?xml version="1.0" encoding="UTF-8"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial"/><w:sz w:val="21"/><w:lang w:val="pt-BR"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="140" w:line="290" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'''
    specs=[('Normal','Normal',21,'163C34',False),('Title','Title',55,'000000',True),('Subtitle','Subtitle',25,'000000',True),('Heading1','heading 1',33,'000000',True),('Heading2','heading 2',25,'000000',True),('Caption','Caption',17,'4E625C',False),('TableText','Table Text',17,'163C34',False),('TableHeader','Table Header',17,'FFFFFF',True)]
    for sid,name,sz,color,bold in specs:
        outline='<w:outlineLvl w:val="'+('0' if sid=='Heading1' else '1')+'"/>' if sid in ('Heading1','Heading2') else ''
        keep=('<w:keepNext/>' if sid in ('Title','Heading1','Heading2') else '') + ('<w:keepLines/>' if sid=='Caption' else '')
        styles+=f'<w:style w:type="paragraph" w:styleId="{sid}"'+(' w:default="1"' if sid=='Normal' else '')+f'><w:name w:val="{name}"/><w:pPr>{keep}{outline}<w:spacing w:after="120" w:before="'+('240' if sid.startswith('Heading') else '0')+'"/></w:pPr><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial"/><w:sz w:val="'+str(sz)+'"/><w:color w:val="'+color+'"/>'+('<w:b/>' if bold else '')+'</w:rPr></w:style>'
    styles+='</w:styles>'
    relns='http://schemas.openxmlformats.org/package/2006/relationships'
    docrels=f'<Relationships xmlns="{relns}"><Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rIdFooter" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
    for i,(rid,path) in enumerate(media,1):docrels+=f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image{i}.png"/>'
    for rid,target in links:docrels+=f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="{escape(target)}" TargetMode="External"/>'
    docrels+='</Relationships>'
    types='''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>'''
    rootrels=f'<Relationships xmlns="{relns}"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
    footer='''<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:rPr><w:sz w:val="16"/></w:rPr><w:t xml:space="preserve">AgriShield · Sprint 4 · 26/11/2026 · </w:t></w:r><w:fldSimple w:instr="PAGE"/></w:p></w:ftr>'''
    with ZipFile(ROOT/'DOCUMENTO_FINAL.docx','w',ZIP_DEFLATED) as z:
        for p,s in [('[Content_Types].xml',types),('_rels/.rels',rootrels),('word/document.xml',document),('word/styles.xml',styles),('word/footer1.xml',footer),('word/_rels/document.xml.rels',docrels)]:z.writestr(p,s.encode('utf-8'))
        for i,(_,path) in enumerate(media,1):z.write(path,f'word/media/image{i}.png')


if __name__ == '__main__':
    # Diagramas são artefatos documentais já preservados. Regeneração explícita evita
    # alterar seus hashes quando se quer somente sincronizar os formatos do relatório.
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--regenerar-diagramas', action='store_true')
    parser.add_argument('--regenerar-arquitetura', action='store_true')
    args = parser.parse_args()
    if args.regenerar_diagramas:
        make_diagrams()
    elif args.regenerar_arquitetura:
        make_diagrams(only_architecture=True)
    parsed=list(blocks((ROOT/'DOCUMENTO_FINAL.md').read_text(encoding='utf-8')))
    make_pdf(parsed)
    make_docx(parsed)
    make_html(parsed)
    print(json.dumps({'gerados':['DOCUMENTO_FINAL.pdf','DOCUMENTO_FINAL.docx','DOCUMENTO_FINAL.html'],'blocos':len(parsed),'imagens':sum(k=='image' for k,_ in parsed)},ensure_ascii=False))
