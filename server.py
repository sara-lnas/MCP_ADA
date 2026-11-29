"""Caçador de Vagas - servidor MCP local para organizar a busca de emprego.

Transporte stdio: NUNCA use print() aqui (quebra o protocolo). Use logging.
"""
import logging
import os
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

from mcp.server.fastmcp import FastMCP

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
log = logging.getLogger("cacador-de-vagas")

mcp = FastMCP("cacador-de-vagas")
DB = Path(os.environ.get("VAGAS_DB", Path(__file__).parent / "vagas.db"))
STATUS_VALIDOS = ["interessada", "candidatado", "entrevista", "oferta", "recusada", "descartada"]


def conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.executescript(
        """
        CREATE TABLE IF NOT EXISTS vagas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL, empresa TEXT NOT NULL, link TEXT DEFAULT '',
            local TEXT DEFAULT '', modalidade TEXT DEFAULT '', salario TEXT DEFAULT '',
            tecnologias TEXT DEFAULT '', status TEXT DEFAULT 'interessada',
            observacoes TEXT DEFAULT '', criado_em TEXT, atualizado_em TEXT);
        CREATE TABLE IF NOT EXISTS perfil (chave TEXT PRIMARY KEY, valor TEXT);
        """
    )
    return c


def _lista(texto: str) -> list[str]:
    return [t.strip().lower() for t in texto.split(",") if t.strip()]


def _fmt(r: sqlite3.Row) -> str:
    extra = " | ".join(x for x in (r["modalidade"], r["local"], r["salario"]) if x)
    return f"#{r['id']} [{r['status']}] {r['titulo']} @ {r['empresa']}" + (f" ({extra})" if extra else "")


@mcp.tool()
def adicionar_vaga(titulo: str, empresa: str, link: str = "", local: str = "",
                   modalidade: str = "", salario: str = "", tecnologias: str = "",
                   observacoes: str = "") -> str:
    """Salva uma vaga. 'tecnologias' é uma lista separada por vírgula (ex.: python, sql, docker).
    Modalidade: remoto, híbrido ou presencial."""
    hoje = date.today().isoformat()
    with conn() as c:
        dup = c.execute(
            "SELECT id FROM vagas WHERE lower(titulo)=lower(?) AND lower(empresa)=lower(?)",
            (titulo.strip(), empresa.strip())).fetchone()
        if dup:
            return f"Essa vaga já existe como #{dup['id']}. Nada foi duplicado."
        cur = c.execute(
            "INSERT INTO vagas (titulo, empresa, link, local, modalidade, salario, tecnologias,"
            " observacoes, criado_em, atualizado_em) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (titulo, empresa, link, local, modalidade, salario, tecnologias.lower(),
             observacoes, hoje, hoje))
    return f"Vaga #{cur.lastrowid} salva: {titulo} @ {empresa} (status: interessada)."


@mcp.tool()
def buscar_vagas(termo: str = "", status: str = "", modalidade: str = "",
                 tecnologia: str = "", limite: int = 10) -> str:
    """Busca vagas salvas. 'termo' procura no título, empresa e observações.
    Todos os filtros são opcionais e combináveis."""
    sql, args = "SELECT * FROM vagas WHERE 1=1", []
    if termo:
        sql += " AND (titulo LIKE ? OR empresa LIKE ? OR observacoes LIKE ?)"
        args += [f"%{termo}%"] * 3
    if status:
        sql += " AND status = ?"
        args.append(status.lower())
    if modalidade:
        sql += " AND modalidade LIKE ?"
        args.append(f"%{modalidade}%")
    if tecnologia:
        sql += " AND tecnologias LIKE ?"
        args.append(f"%{tecnologia.lower()}%")
    sql += " ORDER BY id DESC LIMIT ?"
    args.append(limite)
    with conn() as c:
        rows = c.execute(sql, args).fetchall()
    return "\n".join(_fmt(r) for r in rows) or "Nenhuma vaga encontrada com esses filtros."


@mcp.tool()
def atualizar_status(id: int, status: str, observacao: str = "") -> str:
    """Muda o status de uma vaga. Valores: interessada, candidatado, entrevista,
    oferta, recusada, descartada. A observação (opcional) é acrescentada ao histórico."""
    status = status.lower()
    if status not in STATUS_VALIDOS:
        return f"Status inválido. Use um destes: {', '.join(STATUS_VALIDOS)}."
    hoje = date.today().isoformat()
    with conn() as c:
        r = c.execute("SELECT observacoes FROM vagas WHERE id = ?", (id,)).fetchone()
        if not r:
            return f"Vaga #{id} não encontrada."
        obs = r["observacoes"]
        if observacao:
            obs = (obs + "\n" if obs else "") + f"[{hoje}] {observacao}"
        c.execute("UPDATE vagas SET status=?, observacoes=?, atualizado_em=? WHERE id=?",
                  (status, obs, hoje, id))
    return f"Vaga #{id} agora está como '{status}'."


@mcp.tool()
def definir_perfil(habilidades: str, modalidade_preferida: str = "") -> str:
    """Guarda suas habilidades (separadas por vírgula) e a modalidade preferida.
    Usado para ranquear as vagas."""
    with conn() as c:
        c.execute("INSERT OR REPLACE INTO perfil VALUES ('habilidades', ?)", (habilidades.lower(),))
        c.execute("INSERT OR REPLACE INTO perfil VALUES ('modalidade', ?)",
                  (modalidade_preferida.lower(),))
    return f"Perfil salvo com {len(_lista(habilidades))} habilidades."


@mcp.tool()
def ranquear_vagas(limite: int = 5) -> str:
    """Ranqueia as vagas abertas (interessada/candidatado) pela compatibilidade com o perfil:
    % das tecnologias da vaga que você domina, com bônus se a modalidade bate."""
    with conn() as c:
        p = {r["chave"]: r["valor"] for r in c.execute("SELECT * FROM perfil")}
        rows = c.execute(
            "SELECT * FROM vagas WHERE status IN ('interessada','candidatado')").fetchall()
    if "habilidades" not in p:
        return "Defina seu perfil primeiro com definir_perfil."
    minhas = set(_lista(p["habilidades"]))
    resultado = []
    for r in rows:
        exigidas = set(_lista(r["tecnologias"]))
        if not exigidas:
            continue
        tenho, falta = exigidas & minhas, exigidas - minhas
        score = round(100 * len(tenho) / len(exigidas))
        if p.get("modalidade") and p["modalidade"] in r["modalidade"].lower():
            score = min(100, score + 10)
        resultado.append((score, r, sorted(falta)))
    resultado.sort(key=lambda x: -x[0])
    if not resultado:
        return "Nenhuma vaga aberta com tecnologias informadas."
    return "\n".join(
        f"{s}% - {_fmt(r)}" + (f"\n   faltam: {', '.join(f)}" if f else "")
        for s, r, f in resultado[:limite])


@mcp.tool()
def followups_pendentes(dias: int = 7) -> str:
    """Lista candidaturas sem atualização há 'dias' dias ou mais (hora de cobrar retorno)."""
    corte = (date.today() - timedelta(days=dias)).isoformat()
    with conn() as c:
        rows = c.execute(
            "SELECT * FROM vagas WHERE status='candidatado' AND atualizado_em <= ? "
            "ORDER BY atualizado_em", (corte,)).fetchall()
    if not rows:
        return f"Nenhuma candidatura parada há {dias}+ dias."
    return "\n".join(f"{_fmt(r)} - sem novidades desde {r['atualizado_em']}" for r in rows)


@mcp.tool()
def remover_vaga(id: int) -> str:
    """Apaga uma vaga pelo número (id). Não dá para desfazer."""
    with conn() as c:
        r = c.execute("SELECT titulo, empresa FROM vagas WHERE id = ?", (id,)).fetchone()
        if not r:
            return f"Vaga #{id} não encontrada."
        c.execute("DELETE FROM vagas WHERE id = ?", (id,))
    return f"Vaga #{id} removida: {r['titulo']} @ {r['empresa']}."


@mcp.tool()
def remover_duplicadas() -> str:
    """Remove vagas repetidas (mesmo título e mesma empresa, sem diferenciar maiúsculas).
    Mantém a mais antiga (menor id) de cada grupo."""
    with conn() as c:
        ids = [r["id"] for r in c.execute(
            "SELECT id FROM vagas WHERE id NOT IN ("
            "SELECT MIN(id) FROM vagas GROUP BY lower(titulo), lower(empresa))")]
        for i in ids:
            c.execute("DELETE FROM vagas WHERE id = ?", (i,))
    if not ids:
        return "Nenhuma vaga duplicada encontrada."
    return f"{len(ids)} duplicada(s) removida(s): " + ", ".join(f"#{i}" for i in ids) + "."


@mcp.tool()
def resumo_funil() -> str:
    """Mostra quantas vagas há em cada etapa do funil de candidaturas."""
    with conn() as c:
        cont = {r["status"]: r["n"] for r in c.execute(
            "SELECT status, COUNT(*) n FROM vagas GROUP BY status")}
    if not cont:
        return "Nenhuma vaga cadastrada ainda."
    linhas = [f"- {s}: {cont[s]}" for s in STATUS_VALIDOS if s in cont]
    return "Funil de vagas:\n" + "\n".join(linhas) + f"\nTotal: {sum(cont.values())}"


if __name__ == "__main__":
    mcp.run()  # stdio