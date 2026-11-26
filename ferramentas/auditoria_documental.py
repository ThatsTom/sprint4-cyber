"""Verificação documental e estrutural do pacote com a biblioteca padrão."""
from __future__ import annotations
import argparse
import base64
import csv
import hashlib
import json
import posixpath
import re
import struct
import sys
import unicodedata
import zlib
from collections import Counter, defaultdict
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile

OUTPUTS = {"MANIFESTO_SHA256.csv", "VERIFICACAO_PACOTE.json"}
FINAL_SHA = "a88d79239f43a9f7acad8a089f18ae2b3066ec0d"
S3_SHA = "23744adc5487a1314ab9cc36d4915affb6a54db2"
PEOPLE = [("Matheus Guerra dos Santos", "572694"), ("Luiz Henrique de Paiva Alves Pinto", "572177"), ("Victor Hugo Mielle Bernardes da Silva", "571138"), ("Thomas Ribeiro de Holanda", "570446"), ("Matheus Rodrigue de Carvalho Pedro", "571106")]
COPIES = {"relatorio_agrishield_exemplo.pdf": "output/pdf/relatorio_agrishield_exemplo.pdf", "frontend-local.stdout.log": "output/frontend-local.stdout.log", "frontend-local.stderr.log": "output/frontend-local.stderr.log", "fazendas.csv": "backend/data/fazendas.csv", "fazendas_geoespaciais.csv": "backend/data/fazendas_geoespaciais.csv", "parametros_score.csv": "backend/data/parametros_score.csv", "maquinarios_exemplo_importacao.csv": "maquinarios_exemplo_importacao.csv", "procedencia_screenshots.md": "docs/screenshots/README.md"}
FORBIDDEN = {"node_modules", ".venv", "venv", "__pycache__", ".git", ".vercel", "dist", "build", ".aws"}
SECRETS = {
    "chave_privada": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "supabase_secret": re.compile(rb"sb_secret_[A-Za-z0-9_-]{20,}"),
    "openai_secret": re.compile(rb"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}"),
    "token_jwt_literal": re.compile(rb"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}"),
    "aws_access_key": re.compile(rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "github_token": re.compile(rb"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,})"),
}
MD_LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(<[^>\n]+>|[^\s)]+)(?:\s+[\"'][^\n]*?[\"'])?\s*\)")

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""): digest.update(block)
    return digest.hexdigest()

def read_json(path):
    def invalid(value): raise ValueError("Constante JSON não padronizada: " + value)
    return json.loads(path.read_text(encoding="utf-8-sig"), parse_constant=invalid)

def read_csv(path, delimiter=None):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        first = stream.readline(); stream.seek(0)
        delimiter = delimiter or (";" if first.count(";") > first.count(",") else ",")
        return list(csv.DictReader(stream, delimiter=delimiter, strict=True))

def path_problems(name):
    name = name.replace("\\", "/"); parts = PurePosixPath(name).parts
    base = parts[-1].lower() if parts else ""
    example = base.endswith((".example", ".sample", ".template")); issues = []
    if ".." in parts or name.startswith("/") or re.match(r"^[A-Za-z]:", name): issues.append("caminho inseguro/não portável")
    if {p.lower() for p in parts} & FORBIDDEN or base.endswith((".pyc", ".pyo", ".tmp", ".bak")): issues.append("cache/dependência/temporário/configuração local")
    if (base == ".env" or base.startswith(".env.")) and not example: issues.append("arquivo .env real")
    if not example and (base.endswith((".pem", ".key", ".p12", ".pfx")) or base in {"credentials.json", "service-account.json", "service_account.json", "id_rsa", "id_ed25519"}): issues.append("arquivo de credencial")
    return issues

def secrets(data):
    # Não retorna nem imprime valores: somente rótulos de padrões.
    return [label for label, pattern in SECRETS.items() if pattern.search(data)]

def verify_png(path):
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"): raise ValueError("Assinatura PNG inválida")
    pos, types, compressed, size = 8, [], [], None
    while pos < len(data):
        if pos + 12 > len(data): raise ValueError("Chunk PNG truncado")
        length = struct.unpack(">I", data[pos:pos+4])[0]; kind = data[pos+4:pos+8]; end = pos+length+12
        if end > len(data): raise ValueError("Conteúdo PNG truncado")
        payload = data[pos+8:pos+8+length]; crc = struct.unpack(">I", data[pos+8+length:end])[0]
        if zlib.crc32(kind+payload) & 0xffffffff != crc: raise ValueError("CRC PNG inválido")
        types.append(kind)
        if kind == b"IHDR": size = struct.unpack(">II", payload[:8])
        if kind == b"IDAT": compressed.append(payload)
        pos = end
        if kind == b"IEND": break
    if not types or types[0] != b"IHDR" or types[-1] != b"IEND" or not compressed or not size or min(size) < 1: raise ValueError("PNG incompleto")
    zlib.decompress(b"".join(compressed))
    return {"dimensoes": size, "metodo": "assinatura/chunks/CRC/descompressão; revisão visual separada"}

class HTMLLinks(HTMLParser):
    def __init__(self): super().__init__(); self.links, self.anchors = [], set()
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("id", "name"):
            if attrs.get(key): self.anchors.add(attrs[key])
        if tag == "a" and attrs.get("href"): self.links.append(attrs["href"])
        if tag in {"img", "script", "iframe"} and attrs.get("src"): self.links.append(attrs["src"])
        if tag == "link" and attrs.get("href"): self.links.append(attrs["href"])

def strip_fences(text): return re.sub(r"(?ms)^\s*(`{3,}|~{3,})[^\n]*\n.*?^\s*\1\s*$", "", text)

def markdown_anchors(text):
    anchors, counts = set(), Counter()
    for match in re.finditer(r"(?m)^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", strip_fences(text)):
        title = unescape(re.sub(r"<[^>]*>", "", match.group(1)))
        title = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", title)
        slug = "".join(c for c in title.lower() if c.isalnum() or c in "_- ").replace(" ", "-")
        suffix = counts[slug]; counts[slug] += 1; anchors.add(slug+(f"-{suffix}" if suffix else ""))
    anchors.update(re.findall(r"\b(?:id|name)=[\"']([^\"']+)[\"']", text))
    return anchors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pasta", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--origem", type=Path, help="Padrão interno: codigo_fonte/agrishield")
    parser.add_argument("--preliminar", action="store_true", help="Grava prévia fora do pacote; não altera manifesto/relatório finais")
    parser.add_argument("--qa", type=Path, help="Padrão: evidencias/REVISAO_VISUAL.json")
    args = parser.parse_args(); root = args.pasta.resolve(); origin = (args.origem or root/"codigo_fonte/agrishield").resolve()
    history = root/"evidencias/sprint3/sprint3"; qa_path = (args.qa or root/"evidencias/REVISAO_VISUAL.json").resolve()
    checks, historical_issues, immutable_links, dynamic_refs, anchor_cache = [], [], [], [], {}
    def rel(path):
        try: return path.relative_to(root).as_posix()
        except ValueError: return str(path)
    def register(name, ok, detail="", status=None): checks.append({"verificacao": name, "status": status or ("ok" if ok else "erro"), "detalhe": detail})
    def run(name, operation):
        try: register(name, True, operation())
        except Exception as error: register(name, False, f"{type(error).__name__}: {error}")
    def frozen(path): return path.is_relative_to(origin) or path.is_relative_to(history) or rel(path)=="evidencias/arquivos_originais/procedencia_screenshots.md"
    def source_url(path):
        if path.is_relative_to(history): return f"https://github.com/ThatsTom/sprint3-cyber/blob/{S3_SHA}/{path.relative_to(history).as_posix()}"
        name = path.relative_to(origin).as_posix() if path.is_relative_to(origin) else "docs/screenshots/README.md"
        return f"https://github.com/ThatsTom/agrishield/blob/{FINAL_SHA}/{name}"
    def anchors(path):
        if path not in anchor_cache:
            text = path.read_text(encoding="utf-8-sig")
            if path.suffix.lower()==".md": anchor_cache[path]=markdown_anchors(text)
            else:
                parsed=HTMLLinks(); parsed.feed(text); anchor_cache[path]=parsed.anchors
        return anchor_cache[path]
    def github_link(destination):
        parsed=urlsplit(destination); parts=unquote(parsed.path).strip("/").split("/")
        if parsed.netloc.lower()!="github.com" or len(parts)<4: return None
        repo="/".join(parts[:2]).lower(); snapshots={"thatstom/agrishield":(FINAL_SHA,origin), "thatstom/sprint3-cyber":(S3_SHA,history)}
        if repo not in snapshots or parts[2] not in {"blob","tree"}: return None
        sha,base=snapshots[repo]
        if parts[3]!=sha: return None  # Outras referências externas são apenas inventariadas.
        target=base.joinpath(*parts[4:]); fragment=unquote(parsed.fragment)
        if not target.exists(): return "Destino imutável ausente na árvore preservada"
        if fragment and target.is_file():
            line_match=re.fullmatch(r"L(\d+)(?:-L(\d+))?",fragment)
            if line_match:
                count=len(target.read_text(encoding="utf-8-sig").splitlines()); numbers=[int(x) for x in line_match.groups() if x]
                if min(numbers)<1 or max(numbers)>count: return "Número de linha fora do arquivo preservado"
            elif target.suffix.lower() in {".md",".html",".htm"} and fragment not in anchors(target): return "Âncora imutável ausente"
        immutable_links.append({"url":destination,"arquivo_preservado":rel(target),"sha":sha}); return "ok"
    def resolve(path,destination):
        destination=unescape(destination.strip("<>")); parsed=urlsplit(destination)
        if frozen(path) and destination == "{{ .ConfirmationURL }}":
            return "template_runtime",None,"Placeholder de URL substituído pelo Supabase ao gerar o email; não é caminho de arquivo"
        if path == origin/"frontend/index.html" and parsed.path == "/src/main.jsx":
            target=origin/"frontend/src/main.jsx"
            return ("vite_runtime",target,"URL absoluta resolvida pelo root frontend do Vite; fonte presente") if target.is_file() else ("erro",target,"Entrada Vite ausente")
        if destination.startswith("data:"):
            if ";base64," in destination: base64.b64decode(destination.split(";base64,",1)[1],validate=True)
            return "embutido",None,""
        if parsed.scheme or parsed.netloc:
            result=github_link(destination)
            return ("erro_externo",None,result) if result and result!="ok" else ("github_sha" if result else "externo",None,"")
        target=(path.parent/unquote(parsed.path)).resolve() if parsed.path else path
        if not target.is_relative_to(root): return "erro",target,"destino fora da estrutura entregue"
        if target.parent==root and target.name in OUTPUTS: return "gerado_ao_final",target,""
        if not target.exists(): return "erro",target,"arquivo ou pasta ausente"
        fragment=unquote(parsed.fragment)
        if fragment and target.is_file() and target.suffix.lower() in {".md",".html",".htm"} and fragment not in anchors(target): return "erro",target,"âncora ausente no destino"
        return "local",target,""
    def links(path):
        text=path.read_text(encoding="utf-8-sig")
        if path.suffix.lower()==".md":
            text=strip_fences(text); return [(m.group(1).strip("<>"),text.count("\n",0,m.start())+1) for m in MD_LINK.finditer(text)]
        parsed=HTMLLinks(); parsed.feed(text); return [(link,None) for link in parsed.links]
    def audit_links(path):
        counts,missing=Counter(),[]
        for destination,line in links(path):
            kind,target,reason=resolve(path,destination); counts[kind]+=1
            if kind in {"template_runtime","vite_runtime"}:
                dynamic_refs.append({"arquivo":rel(path),"referencia":destination,"contexto":reason,"fonte_local":rel(target) if target else None,"fonte_sha_do_documento":source_url(path)})
            if kind not in {"erro","erro_externo"}: continue
            issue={"arquivo":rel(path),"linha":line,"referencia_original":destination,"motivo":reason,"destino_resolvido":rel(target) if target else None}
            if frozen(path):
                replacement=rel(target) if target and target.exists() else None
                if rel(path)=="evidencias/arquivos_originais/procedencia_screenshots.md":
                    candidate=origin/"docs/screenshots"/unquote(urlsplit(destination).path)
                    if candidate.exists(): replacement=rel(candidate)
                issue.update({"classificacao":"referência histórica preservada","localizacao_atual_disponivel":replacement,"fonte_sha_do_documento":source_url(path)}); historical_issues.append(issue)
            else: missing.append(issue)
        if missing: raise ValueError(json.dumps(missing,ensure_ascii=False))
        return {"contagens":dict(counts),"contexto":"histórico congelado; desvios no índice" if frozen(path) else "caminhos reais da entrega","github_sha":"conferido contra snapshots locais; demais externos sem reconsulta de disponibilidade"}

    files=sorted((p for p in root.rglob("*") if p.is_file()),key=rel)
    required=["DOCUMENTO_FINAL.md","DOCUMENTO_FINAL.docx","DOCUMENTO_FINAL.pdf","DOCUMENTO_FINAL.html","README.md","CHECKLIST_ENTREGA.md","codigo_fonte/README.md","evidencias/README.md","evidencias/sprint3/PROCEDENCIA.json"]
    missing=[name for name in required if not (root/name).is_file() or not (root/name).stat().st_size]
    register("arquivos:obrigatorios",not missing,{"ausentes_ou_vazios":missing})
    def verify_exclusions():
        problems=[]
        for path in files:
            if path.name in OUTPUTS: continue
            for reason in path_problems(rel(path))+secrets(path.read_bytes()): problems.append({"arquivo":rel(path),"motivo":reason})
        if problems: raise ValueError(json.dumps(problems,ensure_ascii=False))
        return {"arquivos_varridos":len(files),"sem_ocorrencias":True,"limite":"nomes e padrões não substituem auditoria exaustiva","chave_demo_sprint3":"config.py preserva exemplo público, sem credencial real fornecida"}
    run("pacote:exclusoes_e_segredos",verify_exclusions)
    jsons={}
    for path in files:
        if path.suffix.lower()==".json" and path.name not in OUTPUTS:
            def validate_json(path=path): jsons[rel(path)]=read_json(path); return "JSON válido sem constantes não padronizadas"
            run("json:"+rel(path),validate_json)
        elif path.suffix.lower()==".png": run("png:"+rel(path),lambda path=path:verify_png(path))
        elif path.suffix.lower()==".csv": run("csv:"+rel(path),lambda path=path:{"linhas_de_dados":len(read_csv(path))})
    pairs=[(p,origin/"docs/screenshots"/p.name) for p in (root/"evidencias/imagens").glob("*.png")]
    received_names={"frontend-local.stdout.log","frontend-local.stderr.log","maquinarios_exemplo_importacao.csv"}
    pairs += [(root/"evidencias/arquivos_originais"/name,origin/source) for name,source in COPIES.items() if name not in received_names]
    for destination,source in pairs:
        def verify_copy(destination=destination,source=source):
            digest=sha256(destination)
            if digest!=sha256(source): raise ValueError("Cópia difere da fonte histórica")
            return {"sha256":digest,"origem":rel(source)}
        run("copia_fiel:"+rel(destination),verify_copy)
    def verify_received():
        provenance=read_json(root/"evidencias/PROCEDENCIA_ARQUIVOS_RECEBIDOS.json")
        for record in provenance["arquivos"]:
            target=root/record["arquivo"]
            if target.stat().st_size!=record["bytes"] or sha256(target)!=record["sha256"]: raise ValueError("Evidência recebida diverge da procedência: "+record["arquivo"])
        csv_received=root/"evidencias/arquivos_originais/maquinarios_exemplo_importacao.csv"
        if read_csv(csv_received)!=read_csv(origin/"maquinarios_exemplo_importacao.csv"): raise ValueError("Conteúdo tabular recebido diverge do exemplo versionado")
        return {"procedencia":"evidencias/PROCEDENCIA_ARQUIVOS_RECEBIDOS.json","arquivos":3,"hashes_brutos":"conferidos contra registro da comparação byte a byte com o backup original recebido","csv_importacao":"conteúdo tabular igual; bytes/terminadores de linha preservados separadamente","logs":"recebidos; não integram a árvore Git exportada"}
    run("evidencias:arquivos_recebidos_preservados",verify_received)
    zips=[p for p in files if p.suffix.lower()==".zip"]
    register("codigo:dois_snapshots_presentes",(root/"codigo_fonte/agrishield_a88d792.zip") in zips and (root/"evidencias/sprint3/sprint3_23744adc.zip") in zips,{"zips":[rel(p) for p in zips]})
    for path in zips:
        def verify_zip(path=path):
            problems=[]
            with ZipFile(path) as archive:
                if archive.testzip(): raise ValueError("CRC inválido em membro ZIP")
                if len(archive.namelist())!=len(set(archive.namelist())): raise ValueError("Nomes duplicados no ZIP")
                entries=[e for e in archive.infolist() if not e.is_dir()]
                for entry in archive.infolist():
                    reasons=path_problems(entry.filename)+(secrets(archive.read(entry)) if not entry.is_dir() else [])
                    problems.extend({"arquivo":entry.filename,"motivo":reason} for reason in reasons)
            if problems: raise ValueError(json.dumps(problems,ensure_ascii=False))
            return {"arquivos":len(entries),"crc":"válido em todos os membros","sha256_zip":sha256(path),"caminhos_e_padroes_segredos":"sem ocorrências"}
        run("zip:"+rel(path),verify_zip)
    def verify_tree(archive_path,parent,prefix,expected):
        names=set()
        with ZipFile(archive_path) as archive:
            entries=[e for e in archive.infolist() if not e.is_dir()]
            for entry in entries:
                if not entry.filename.startswith(prefix+"/"): raise ValueError("Prefixo interno inesperado")
                target=parent/entry.filename; names.add(target.resolve())
                if not target.is_file() or sha256(target)!=hashlib.sha256(archive.read(entry)).hexdigest(): raise ValueError("Arquivo ausente ou hash divergente: "+rel(target))
        actual={p.resolve() for p in (parent/prefix).rglob("*") if p.is_file()}
        if names!=actual or len(entries)!=expected: raise ValueError("Árvore extraída tem extras, ausências ou quantidade divergente")
        return {"arquivos_identicos":expected,"sem_extras_ou_ausencias":True}
    run("codigo:arvore_final_vs_zip",lambda:verify_tree(root/"codigo_fonte/agrishield_a88d792.zip",root/"codigo_fonte","agrishield",283))
    run("sprint3:arvore_vs_zip",lambda:verify_tree(root/"evidencias/sprint3/sprint3_23744adc.zip",root/"evidencias/sprint3","sprint3",23))
    def verify_s3_manifest():
        rows=read_csv(root/"evidencias/sprint3/MANIFESTO_ORIGINAIS_SHA256.csv",","); seen=set()
        for row in rows:
            name=row["caminho"]; data=(history/name).read_bytes(); blob=hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
            if row["sha256"].lower()!=hashlib.sha256(data).hexdigest() or int(row["tamanho_bytes"])!=len(data) or row["git_blob_sha"]!=blob or row["revisao"]!=S3_SHA: raise ValueError("Manifesto histórico divergente: "+name)
            if unquote(row["url"])!=f"https://github.com/ThatsTom/sprint3-cyber/blob/{S3_SHA}/{name}" or name in seen: raise ValueError("URL permanente ou unicidade divergente")
            seen.add(name)
        if len(seen)!=23 or seen!={p.relative_to(history).as_posix() for p in history.rglob("*") if p.is_file()}: raise ValueError("Manifesto histórico não cobre exatamente 23 arquivos")
        return {"arquivos":23,"sha256_bytes_git_blob_sha_e_urls":"coerentes","revisao":S3_SHA}
    run("sprint3:manifesto_originais",verify_s3_manifest)
    def verify_s3_data():
        records=[json.loads(line) for line in (history/"data/dados_iot.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]; groups=defaultdict(list)
        for record in records: groups[record["equipamento"]].append(record)
        expected_counts={"bomba_04":9,"sensor_02":5,"sensor_03":7,"trator_01":9}
        if len(records)!=30 or {k:len(v) for k,v in groups.items()}!=expected_counts: raise ValueError("JSONL diverge de 30 leituras/4 equipamentos preservados")
        saved=read_json(history/"resultados/resultado_risco.json"); tabular=read_csv(history/"resultados/resultado_risco.csv",","); text=(history/"resultados/resumo.txt").read_text(encoding="utf-8").strip().splitlines()
        expected={"bomba_04":(6,"ALTO"),"sensor_02":(0,"BAIXO"),"sensor_03":(3,"MÉDIO"),"trator_01":(2,"BAIXO")}
        if {r["equipamento"]:(r["score"],r["nivel"]) for r in saved}!=expected or len(saved)!=4 or len(tabular)!=4: raise ValueError("JSON/CSV divergem dos quatro resultados históricos")
        for row in saved:
            equipment=row["equipamento"]; csv_row=next(r for r in tabular if r["equipamento"]==equipment)
            if (int(csv_row["score"]),csv_row["nivel"])!=expected[equipment] or row["score"]!=sum(r["pontos"] for r in row["regras_acionadas"]): raise ValueError("Scores/classes/pontos registrados JSON/CSV divergentes")
            for field in ("timestamp","temperatura","umidade"):
                if row[field]!=groups[equipment][-1][field]: raise ValueError("Saída não corresponde à última leitura na ordem do arquivo")
                value=csv_row[field]; comparable=(None if value=="" else float(value)) if field!="timestamp" else value
                if comparable!=row[field]: raise ValueError("Campo JSON/CSV divergente")
            if csv_row["regras"]!="; ".join(r["regra"] for r in row["regras_acionadas"]): raise ValueError("Regras JSON/CSV divergentes")
        if text != ["=== RESULTADO ==="]+[f"{r['equipamento']} -> {r['nivel']} ({r['score']})" for r in saved]: raise ValueError("TXT diverge do JSON")
        return {"leituras_simuladas":30,"equipamentos_analisados":4,"leituras_por_equipamento":expected_counts,"resultados":{k:{"score":v[0],"nivel":v[1]} for k,v in expected.items()},"demo_distinto":{"leituras":7,"equipamentos":5},"metodo":"comparação de arquivos, pontos já registrados e últimas leituras; sem importar/executar regras da aplicação"}
    run("sprint3:consistencia_dados_e_resultados",verify_s3_data)
    for path in files:
        if path.suffix.lower()==".docx":
            def verify_docx(path=path):
                with ZipFile(path) as archive:
                    if archive.testzip(): raise ValueError("CRC DOCX inválido")
                    names=set(archive.namelist())
                    for name in names:
                        if name.endswith((".xml",".rels")): ET.fromstring(archive.read(name))
                        if name.endswith(".rels"):
                            base="" if name=="_rels/.rels" else name.rsplit("/_rels/",1)[0]
                            for relationship in ET.fromstring(archive.read(name)):
                                if relationship.get("TargetMode")!="External":
                                    target=posixpath.normpath(posixpath.join(base,relationship.get("Target",""))).lstrip("/")
                                    if target not in names: raise ValueError("Relacionamento interno ausente: "+target)
                    document=ET.fromstring(archive.read("word/document.xml")); text=" ".join(unicodedata.normalize("NFC"," ".join(document.itertext())).split())
                    images=[n for n in names if n.startswith("word/media/") and not n.endswith("/")]; final=path==root/"DOCUMENTO_FINAL.docx"
                    if final:
                        if any(name not in text or rm not in text for name,rm in PEOPLE): raise ValueError("Integrante/RM ausente no Word final")
                        if not images: raise ValueError("Word final sem imagens incorporadas")
                        for name in names:
                            if name.endswith(".rels"):
                                for relationship in ET.fromstring(archive.read(name)):
                                    if relationship.get("Type","").endswith("/hyperlink") and relationship.get("TargetMode")=="External":
                                        kind,target,reason=resolve(path,relationship.get("Target",""))
                                        if kind in {"erro","erro_externo"}: raise ValueError("Link Word: "+relationship.get("Target","")+": "+reason)
                    return {"xml_crc_relacionamentos":"válidos","historico_preservado":not final,"imagens_incorporadas":len(images),"integrantes_rms_exigidos":5 if final else 0}
            run("docx:"+rel(path),verify_docx)
        elif path.suffix.lower()==".pdf":
            def verify_pdf(path=path):
                data=path.read_bytes()
                if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-4096:]: raise ValueError("Cabeçalho/EOF PDF ausente")
                pages=len(re.findall(rb"/Type\s*/Page\b",data)); counts=[int(n) for n in re.findall(rb"/Count\s+(\d+)\b",data)]
                if pages<1 and not counts: raise ValueError("Estrutura de páginas não identificada")
                return {"header_e_eof":True,"paginas_regex":pages,"page_counts_regex":counts,"limite":"estrutura; revisão visual em registro separado"}
            run("pdf:"+rel(path),verify_pdf)
    for path in files:
        if frozen(path) and path.suffix.lower() in {".md",".html",".htm"}: run("links_historicos:"+rel(path),lambda path=path:audit_links(path))
    index=root/"evidencias/REFERENCIAS_HISTORICAS.md"
    lines=["# Referências e localização dos documentos históricos","","**Data da conferência:** 26/11/2026. Os documentos históricos conservam o conteúdo e os caminhos da revisão de origem. A tabela identifica referências cuja localização na cópia entregue difere da estrutura original.","","Cada ocorrência relaciona o caminho histórico, a localização disponível no pacote e o documento no SHA de origem. A coluna de fonte identifica o documento que contém a referência.","","| Documento original | Referência original | Situação na cópia entregue | Localização atual ou limite | Fonte do documento |","|---|---|---|---|---|"]
    for issue in historical_issues:
        original=issue["referencia_original"].replace("|","&#124;"); source=issue["arquivo"]; current=issue["localizacao_atual_disponivel"]
        replacement=f"[Arquivo acessível](../{current}); conferir seção manualmente" if current else "Ausência histórica preservada; sem arquivo correspondente identificado no pacote"
        lines.append(f"| [{source}](../{source}) | `{original}` | {issue['motivo']} | {replacement} | [Documento no SHA]({issue['fonte_sha_do_documento']}) |")
    if not historical_issues: lines.append("| Nenhuma ocorrência | — | Links históricos locais conferidos | — | — |")
    lines += ["",f"Total: **{len(historical_issues)} referências com caminhos históricos**. O [índice de capturas](PROCEDENCIA_CAPTURAS.md) relaciona os destinos da localização original `docs/screenshots/` aos arquivos distribuídos.","","## Referências resolvidas em tempo de execução","","O código de interface utiliza caminhos resolvidos pelo servidor Vite, e os templates de email recebem URLs do Supabase Auth. A tabela registra esses contextos de resolução.","","| Arquivo | Referência | Contexto de resolução | Fonte disponível |","|---|---|---|---|"]
    for item in dynamic_refs:
        available=f"[Arquivo de fonte](../{item['fonte_local']})" if item["fonte_local"] else "URL produzida pelo serviço Auth; sem arquivo estático correspondente"
        lines.append(f"| [{item['arquivo']}](../{item['arquivo']}) | `{item['referencia']}` | {item['contexto']} | {available} |")
    lines += ["",f"Total de ocorrências dinâmicas classificadas: {len(dynamic_refs)}. Os originais permanecem byte a byte preservados.",""]
    index.write_text("\n".join(lines),encoding="utf-8")
    register("links_historicos:indice_procedencia",True,{"ocorrencias":historical_issues,"quantidade":len(historical_issues),"indice":rel(index),"criterio":"desvios preservados e mapeados; não tratados como links originalmente válidos"})
    register("links_historicos:referencias_runtime",True,{"ocorrencias":dynamic_refs,"quantidade":len(dynamic_refs),"criterio":"root Vite e placeholder Supabase, sem classificar como arquivos ausentes"})
    for path in sorted({*files,index},key=rel):
        if not frozen(path) and path.suffix.lower() in {".md",".html",".htm"}: run("links_atuais:"+rel(path),lambda path=path:audit_links(path))
    register("links:github_sha_vs_snapshots",True,{"referencias_conferidas":len(immutable_links),"urls_distintas":len({i["url"] for i in immutable_links}),"metodo":"path e âncora/linha comparados às árvores preservadas; sem inferir disponibilidade externa","referencias":immutable_links})
    def verify_editorial():
        pattern=re.compile(r"entrega documental revisada|nesta (?:revisão|correção|consolidação)|pedido de revisão|fornecid[oa] pel[oa] usuário",re.I)
        candidates=[p for p in sorted({*files,index},key=rel) if not frozen(p) and p.suffix.lower()==".md" and p.name!="ENUNCIADO_SPRINT4.md"]
        candidates += [p for p in (root/"evidencias/PROCEDENCIA_ARQUIVOS_RECEBIDOS.json",root/"evidencias/sprint3/PROCEDENCIA.json",qa_path) if p.is_file()]
        affected=[rel(p) for p in candidates if pattern.search(p.read_text(encoding="utf-8-sig"))]
        if affected: raise ValueError("Inconsistência de redação nos arquivos: "+", ".join(affected))
        return {"arquivos_conferidos":len(candidates),"resultado":"Consistência de redação e estrutura","escopo":"documentação autoral e índices; originais históricos e enunciado preservados"}
    run("documentos:redacao_documentos",verify_editorial)
    def verify_metrics():
        counts=jsons["evidencias/supabase/contagens_exatas.json"]; metrics=jsons["evidencias/supabase/indicadores_agregados.json"]
        tables={r["table_name"].split(".")[-1]:r["exact_rows"] for r in counts}
        expected={"agrishield_fazendas":17,"agrishield_maquinarios":10,"agrishield_clima_observacoes":504,"agrishield_dashboard":14,"agrishield_jobs_climaticos":4,"agrishield_insights_ia":12,"agrishield_login":7,"agrishield_inmet":0,"agrishield_mapbiomas":0}
        if len(counts)!=12 or len(tables)!=12 or any(tables.get(k)!=v for k,v in expected.items()): raise ValueError("Inventário de 12 tabelas/contagens divergente")
        sums={"clima_classes":504,"dashboard_classes":14,"clima_origens":504,"dashboard_origens":14,"maquinarios_tipos":10,"jobs":4,"insights":12,"login":7}
        if any(sum(r["quantidade"] for r in metrics[k])!=v for k,v in sums.items()): raise ValueError("Somas dos agregados divergentes")
        if any(metrics[k][field]!=value for k,field,value in [("fazendas","total",17),("maquinarios","total",10),("clima","registros",504),("dashboard","registros",14)]): raise ValueError("Totais divergentes")
        if metrics["maquinarios"]["com_seguro"]+metrics["maquinarios"]["sem_seguro"]!=10: raise ValueError("Total de seguros divergente")
        dashboard={r["condicao_atual"]:r["quantidade"] for r in metrics["dashboard_classes"]}
        if dashboard!={"ATENÇÃO":7,"IDEAIS":1,"RESTRIÇÃO":6}: raise ValueError("Distribuição de dashboards divergente")
        weights=[r for r in metrics["parametros"] if r["grupo"]=="SCORE" and r["parametro"]=="peso"]
        if len(weights)!=5 or any(abs(sum(r[field] for r in weights)-1)>1e-9 for field in ("valor_atual","valor_padrao")): raise ValueError("Pesos não somam 100%")
        return {"tabelas":12,"contagens":expected,"dashboard_classes":dashboard,"denominadores_distintos":"observações diárias, resumos/fazenda, cadastro, últimos jobs, perfis","snapshot":"25/11/2026; sem nova consulta remota"}
    run("metricas:snapshot_supabase",verify_metrics)
    def verify_local():
        folder=root/"evidencias/arquivos_originais"; expected={"fazendas.csv":16,"fazendas_geoespaciais.csv":18,"parametros_score.csv":22,"maquinarios_exemplo_importacao.csv":10}
        if any(len(read_csv(folder/name))!=value for name,value in expected.items()): raise ValueError("Contagem de CSV local divergente")
        statuses=Counter(r["status"] for r in read_csv(folder/"fazendas_geoespaciais.csv"))
        if dict(statuses)!={"sucesso":16,"erro":2}: raise ValueError("Estados geoespaciais locais divergentes")
        if (folder/"frontend-local.stderr.log").stat().st_size: raise ValueError("stderr histórico esperado vazio foi alterado")
        return {"linhas":expected,"geoespacial_status":dict(statuses),"stderr_vazio_preservado":True,"limite":"não somar bases locais/remotas"}
    run("metricas:csvs_locais_e_log_vazio",verify_local)
    def verify_qa():
        qa=read_json(qa_path)
        if qa.get("status")!="aprovado": raise ValueError("Registro visual não aprovado")
        hashes={name:sha256(root/name) for name in ("DOCUMENTO_FINAL.md","DOCUMENTO_FINAL.docx","DOCUMENTO_FINAL.pdf","DOCUMENTO_FINAL.html")}
        for name,record in qa["arquivos_revisados"].items():
            if sha256(root/name)!=record["sha256"] or (root/name).stat().st_size!=record["tamanho_bytes"]: raise ValueError("Artefato alterado após revisão visual: "+name)
        if any(name not in qa["arquivos_revisados"] for name in hashes): raise ValueError("Registro visual não cobre os quatro formatos")
        for name in ("pdf","word_render"):
            record=qa["formatos"][name]; pages=record["paginas"]
            if pages<1 or record["pngs_gerados"]!=pages or record["paginas_inspecionadas_visualmente"]!=list(range(1,pages+1)): raise ValueError("Revisão visual não cobre todas as páginas: "+name)
            if set(record["legendas"])!={str(n) for n in range(1,7)} or any(not r["imagem_na_mesma_pagina"] for r in record["legendas"].values()): raise ValueError("Figura separada da legenda no registro visual: "+name)
        return {"arquivo":rel(qa_path),"sha256_registro":sha256(qa_path),"hashes_finais_presentes":hashes,"registro":qa}
    if qa_path.exists(): run("documentos:revisao_visual",verify_qa)
    else: register("documentos:revisao_visual",args.preliminar,"Registro ainda não disponível",status="pendente" if args.preliminar else "erro")
    inventory=[{"arquivo":rel(p),"bytes":p.stat().st_size,"sha256":sha256(p)} for p in sorted(root.rglob("*")) if p.is_file() and p.name not in OUTPUTS]
    errors=sum(c["status"]=="erro" for c in checks); pending=sum(c["status"]=="pendente" for c in checks)
    report={"data_documental":"2026-11-26","timezone_documental":"America/Sao_Paulo","verificado_em_utc":datetime.now(timezone.utc).isoformat(),"modo":"preliminar" if args.preliminar else "final","natureza":"Verificação documental e estrutural; sem execução de testes funcionais","status":"erro" if errors else ("pendente" if pending else "ok"),"resumo":{"verificacoes":len(checks),"ok":sum(c["status"]=="ok" for c in checks),"erro":errors,"pendente":pending,"arquivos_manifestados":len(inventory),"referencias_historicas_com_desvio":len(historical_issues)},"checks":checks,"inventario_arquivos":inventory,"exclusoes_manifesto":sorted(OUTPUTS),"limites":["Links GitHub nos dois SHAs comparados aos snapshots; demais externos sem reconsulta geral de disponibilidade","Busca por padrões não substitui auditoria exaustiva de segredos","Fontes históricas preservadas; caminhos antigos mapeados no índice de referências","Conferência estrutural e inspeção visual dos documentos registradas separadamente","Vínculo versão/apresentação SOMPO não comprovado","ZIP final e relatório de integridade externos ao manifesto interno"]}
    if args.preliminar:
        destination=root.parent/"_qa_sprint4/verificacao_preliminar.json"; destination.parent.mkdir(parents=True,exist_ok=True)
    else:
        manifest=root/"MANIFESTO_SHA256.csv"
        with manifest.open("w",encoding="utf-8-sig",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=["arquivo","bytes","sha256"]); writer.writeheader(); writer.writerows(inventory)
        report["manifesto"]={"arquivo":manifest.name,"sha256":sha256(manifest),"bytes":manifest.stat().st_size,"autorreferencia":False,"regra":"manifesto exclui a si/relatório; relatório inclui hash do manifesto sem hash próprio"}; destination=root/"VERIFICACAO_PACOTE.json"
    destination.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Verificação documental: {report['resumo']['ok']} ok; {errors} erro(s); {pending} pendente(s).")
    for check in checks:
        if check["status"]=="erro": print(f"ERRO {check['verificacao']}: {check['detalhe']}")
    print("Relatório: "+str(destination)); print(f"Referências históricas com desvio: {len(historical_issues)}; ver evidencias/REFERENCIAS_HISTORICAS.md")
    return 1 if errors else 0
