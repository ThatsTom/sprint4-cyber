"""Empacotamento e integridade da entrega a partir do manifesto verificado.

O ZIP e seu relatório de integridade são gravados ao lado da pasta da entrega.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "sprint_4_CYBER/"
PROIBIDOS = {".git", ".venv", "venv", ".venv_documentos", "node_modules",
             "__pycache__", ".pytest_cache", ".mypy_cache", ".cache", "dist", "build"}
SAIDAS = {"MANIFESTO_SHA256.csv", "VERIFICACAO_PACOTE.json"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    report_path = ROOT / "VERIFICACAO_PACOTE.json"
    report = json.loads(report_path.read_text(encoding="utf-8-sig"))
    if report.get("status") != "ok":
        raise SystemExit("Verificação documental ainda contém erros; pacote não gerado.")
    manifest_bytes = (ROOT / "MANIFESTO_SHA256.csv").read_bytes()
    rows = list(csv.DictReader(io.StringIO(manifest_bytes.decode("utf-8-sig"))))
    expected = {row["arquivo"]: row for row in rows}
    if set(expected) & SAIDAS:
        raise SystemExit("Manifesto com autorreferência.")

    files = sorted(p for p in ROOT.rglob("*") if p.is_file())
    relative = {p.relative_to(ROOT).as_posix(): p for p in files}
    if set(relative) != set(expected) | SAIDAS:
        raise SystemExit("Arquivos da pasta mudaram após a verificação; gere-a novamente.")
    for name, path in relative.items():
        parts = PurePosixPath(name).parts
        base = path.name.lower()
        example = base.endswith((".example", ".sample", ".template"))
        if set(parts) & PROIBIDOS or base.endswith((".pyc", ".pyo", ".tmp")):
            raise SystemExit("Temporário, cache ou dependência detectada: " + name)
        if (base == ".env" or base.startswith(".env.")) and not example:
            raise SystemExit("Arquivo de ambiente real detectado: " + name)
        if name in expected:
            raw = path.read_bytes()
            row = expected[name]
            if digest(raw) != row["sha256"] or len(raw) != int(row["bytes"]):
                raise SystemExit("Arquivo mudou após o manifesto: " + name)

    output = ROOT.parent / "sprint_4_CYBER_FINAL.zip"
    with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=9) as archive:
        for name, path in relative.items():
            archive.write(path, PREFIX + name)

    with ZipFile(output) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit("CRC inválido no ZIP final: " + bad)
        names = archive.namelist()
        if set(names) != {PREFIX + name for name in relative} or len(names) != len(relative):
            raise SystemExit("Inventário ou duplicidade de membros no ZIP final.")
        for name, row in expected.items():
            raw = archive.read(PREFIX + name)
            if digest(raw) != row["sha256"] or len(raw) != int(row["bytes"]):
                raise SystemExit("Integridade divergente no ZIP: " + name)
        nested = []
        for name in names:
            if name.lower().endswith((".zip", ".docx")):
                with ZipFile(io.BytesIO(archive.read(name))) as inner:
                    bad = inner.testzip()
                    if bad:
                        raise SystemExit("CRC inválido em arquivo interno: " + name)
                    nested.append({"arquivo": name, "membros": len(inner.namelist()), "crc": "ok"})
        if archive.read(PREFIX + "MANIFESTO_SHA256.csv") != manifest_bytes:
            raise SystemExit("Manifesto no ZIP diverge da origem.")
        if archive.read(PREFIX + "VERIFICACAO_PACOTE.json") != report_path.read_bytes():
            raise SystemExit("Relatório no ZIP diverge da origem.")

    final = {
        "status": "ok",
        "natureza": "Verificação documental e estrutural; nenhuma execução funcional",
        "data_documental": "2026-11-26",
        "verificado_em_utc": datetime.now(timezone.utc).isoformat(),
        "arquivo": output.name,
        "bytes": output.stat().st_size,
        "sha256": digest(output.read_bytes()),
        "prefixo": PREFIX,
        "arquivos": len(relative),
        "arquivos_manifestados": len(expected),
        "sha256_manifesto": digest(manifest_bytes),
        "sha256_verificacao_pacote": digest(report_path.read_bytes()),
        "crc_zip_final": "ok",
        "inventario_exato_sem_duplicatas": True,
        "hashes_e_tamanhos_manifesto": "ok",
        "zip_e_docx_internos": nested,
        "relatorio_externo_para_evitar_autorreferencia": True,
        "pendencia_historica": "Vínculo da versão final com a apresentação à SOMPO não comprovado; ver anexo HISTORICO_APRESENTACAO",
    }
    sidecar = output.with_name("sprint_4_CYBER_FINAL_VERIFICACAO.json")
    sidecar.write_text(json.dumps(final, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"zip": str(output), "relatorio_externo": str(sidecar),
                      "bytes": final["bytes"], "sha256": final["sha256"],
                      "arquivos": final["arquivos"], "status": "ok"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
