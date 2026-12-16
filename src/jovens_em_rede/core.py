"""Núcleo do ARA 269 — Jovens em Rede.

Organiza projetos, estudo e protagonismo juvenil 100% local: progresso de
cada projeto, trilhas de aprendizagem, índice de protagonismo e alertas de
projetos parados. Nenhum dado sai da máquina; segredos colados por engano
na entrada são mascarados na saída.
"""
from __future__ import annotations

import re
from collections import defaultdict

VERSAO = "1.0.0"
PORTA = 2690
DATA_REFERENCIA = "2026-12-16"

_SEGREDO = re.compile(
    r"(?i)(token|senha|password|secret|api[_-]?key|bearer)\s*[:=]?\s*\S+")


def mascarar(texto: str) -> str:
    """Mascara segredos que aparecerem em campos livres da entrada."""
    return _SEGREDO.sub(lambda m: m.group(1) + " ••••", str(texto))


class ErroEntrada(ValueError):
    pass


def _num(projeto: dict, campo: str, padrao: float = 0.0) -> float:
    valor = projeto.get(campo, padrao)
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ErroEntrada(f"campo '{campo}' precisa ser número")
    if valor < 0:
        raise ErroEntrada(f"campo '{campo}' não pode ser negativo")
    return float(valor)


def analisar_projeto(p: dict) -> dict:
    if not isinstance(p, dict):
        raise ErroEntrada("cada projeto precisa ser um objeto JSON")
    nome = mascarar(str(p.get("nome", "")).strip())
    if not nome:
        raise ErroEntrada("projeto sem nome")
    meta = _num(p, "meta")
    alcancado = _num(p, "alcancado")
    etapas_total = int(_num(p, "etapas_total"))
    etapas_feitas = min(int(_num(p, "etapas_feitas")), etapas_total)
    participantes = int(_num(p, "participantes"))
    horas = _num(p, "horas_estudo")
    dias_parado = int(_num(p, "dias_sem_movimento"))
    progresso_meta = round(100 * alcancado / meta, 1) if meta else 0.0
    progresso_etapas = (round(100 * etapas_feitas / etapas_total, 1)
                        if etapas_total else 0.0)
    # Protagonismo: etapas conduzidas pesam mais que a meta bruta; estudo e
    # gente envolvida completam. Teto de 100, determinístico.
    protagonismo = round(min(100.0,
                             0.45 * progresso_etapas
                             + 0.30 * min(progresso_meta, 100.0)
                             + 0.15 * min(horas * 2, 100.0)
                             + 0.10 * min(participantes * 5, 100.0)), 1)
    if progresso_etapas >= 100:
        estado = "concluído"
    elif dias_parado >= 21:
        estado = "parado"
    elif dias_parado >= 10:
        estado = "esfriando"
    else:
        estado = "em movimento"
    return {
        "nome": nome,
        "area": mascarar(str(p.get("area", "geral")).strip()) or "geral",
        "trilha": mascarar(str(p.get("trilha", "livre")).strip()) or "livre",
        "participantes": participantes,
        "horas_estudo": horas,
        "meta": meta, "alcancado": alcancado,
        "progresso_meta_pct": progresso_meta,
        "etapas": f"{etapas_feitas}/{etapas_total}",
        "progresso_etapas_pct": progresso_etapas,
        "protagonismo": protagonismo,
        "dias_sem_movimento": dias_parado,
        "estado": estado,
        "proxima_etapa": mascarar(str(p.get("proxima_etapa", "")).strip()),
    }


def analisar(entrada: dict) -> dict:
    if not isinstance(entrada, dict) or not isinstance(
            entrada.get("projetos"), list) or not entrada["projetos"]:
        raise ErroEntrada("entrada precisa de 'projetos': lista não vazia")
    projetos = [analisar_projeto(p) for p in entrada["projetos"]]
    projetos.sort(key=lambda p: (-p["protagonismo"], p["nome"]))
    trilhas: dict[str, list[dict]] = defaultdict(list)
    for p in projetos:
        trilhas[p["trilha"]].append(p)
    resumo_trilhas = [{
        "trilha": nome,
        "projetos": len(itens),
        "participantes": sum(i["participantes"] for i in itens),
        "horas_estudo": round(sum(i["horas_estudo"] for i in itens), 1),
        "protagonismo_medio": round(
            sum(i["protagonismo"] for i in itens) / len(itens), 1),
    } for nome, itens in sorted(trilhas.items())]
    alertas = [f"{p['nome']}: {p['dias_sem_movimento']} dias sem movimento"
               + (f" — próxima etapa: {p['proxima_etapa']}"
                  if p["proxima_etapa"] else "")
               for p in projetos if p["estado"] in ("parado", "esfriando")]
    return {
        "agente": "ara269",
        "data_referencia": DATA_REFERENCIA,
        "total_projetos": len(projetos),
        "total_participantes": sum(p["participantes"] for p in projetos),
        "total_horas_estudo": round(
            sum(p["horas_estudo"] for p in projetos), 1),
        "protagonismo_medio": round(
            sum(p["protagonismo"] for p in projetos) / len(projetos), 1),
        "em_movimento": sum(1 for p in projetos
                            if p["estado"] == "em movimento"),
        "concluidos": sum(1 for p in projetos if p["estado"] == "concluído"),
        "projetos": projetos,
        "trilhas": resumo_trilhas,
        "alertas": alertas,
    }


def dados_demo() -> dict:
    """Dados fictícios fixos — nenhuma pessoa real."""
    return {"projetos": [
        {"nome": "Horta da Escola", "area": "meio ambiente",
         "trilha": "território", "participantes": 18, "horas_estudo": 32,
         "meta": 120, "alcancado": 96, "etapas_total": 8, "etapas_feitas": 6,
         "dias_sem_movimento": 2, "proxima_etapa": "colheita e feira"},
        {"nome": "Clube de Robótica", "area": "tecnologia",
         "trilha": "criação digital", "participantes": 12, "horas_estudo": 45,
         "meta": 4, "alcancado": 3, "etapas_total": 10, "etapas_feitas": 8,
         "dias_sem_movimento": 1, "proxima_etapa": "testar o robô seguidor"},
        {"nome": "Rádio do Bairro", "area": "comunicação",
         "trilha": "criação digital", "participantes": 9, "horas_estudo": 20,
         "meta": 24, "alcancado": 9, "etapas_total": 12, "etapas_feitas": 4,
         "dias_sem_movimento": 14, "proxima_etapa": "gravar episódio 10"},
        {"nome": "Mutirão da Praça", "area": "cidadania",
         "trilha": "território", "participantes": 26, "horas_estudo": 8,
         "meta": 6, "alcancado": 6, "etapas_total": 6, "etapas_feitas": 6,
         "dias_sem_movimento": 30, "proxima_etapa": ""},
        {"nome": "Círculo de Leitura", "area": "cultura",
         "trilha": "estudo", "participantes": 14, "horas_estudo": 28,
         "meta": 10, "alcancado": 4, "etapas_total": 10, "etapas_feitas": 4,
         "dias_sem_movimento": 25, "proxima_etapa": "escolher o próximo livro"},
        {"nome": "Time de Futsal Misto", "area": "esporte",
         "trilha": "estudo", "participantes": 20, "horas_estudo": 12,
         "meta": 15, "alcancado": 11, "etapas_total": 9, "etapas_feitas": 7,
         "dias_sem_movimento": 3, "proxima_etapa": "amistoso de sábado"},
    ]}


def demo() -> dict:
    return analisar(dados_demo())


def texto_relatorio(r: dict) -> str:
    linhas = [
        "ARA 269 · Jovens em Rede — projetos, estudo e protagonismo juvenil",
        f"Referência: {r['data_referencia']} (demo offline, dados fictícios)",
        f"Projetos: {r['total_projetos']} · participantes: "
        f"{r['total_participantes']} · horas de estudo: "
        f"{r['total_horas_estudo']:.0f} · protagonismo médio: "
        f"{r['protagonismo_medio']:.1f}/100",
        f"Em movimento: {r['em_movimento']} · concluídos: {r['concluidos']}",
        "",
        "Projetos (por protagonismo):",
    ]
    for p in r["projetos"]:
        linhas.append(
            f"  {p['protagonismo']:5.1f}  {p['nome']} [{p['trilha']}] — "
            f"etapas {p['etapas']} ({p['progresso_etapas_pct']:.0f}%), "
            f"meta {p['progresso_meta_pct']:.0f}%, {p['participantes']} "
            f"jovens, {p['estado']}")
    linhas += ["", "Trilhas:"]
    for t in r["trilhas"]:
        linhas.append(
            f"  {t['trilha']}: {t['projetos']} projetos, "
            f"{t['participantes']} jovens, {t['horas_estudo']:.0f}h de estudo, "
            f"protagonismo médio {t['protagonismo_medio']:.1f}")
    if r["alertas"]:
        linhas += ["", "Alertas (projetos esfriando ou parados):"]
        linhas += [f"  ! {a}" for a in r["alertas"]]
    return "\n".join(linhas) + "\n"


def grafico_svg(r: dict | None = None) -> str:
    r = r or demo()
    projetos = r["projetos"]
    largura, altura = 880, 120 + 44 * len(projetos)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#150a2e"/>',
        '<text x="36" y="48" font-family="sans-serif" font-size="26" '
        'font-weight="bold" fill="#f4f0ff">Jovens em Rede — protagonismo '
        'por projeto</text>',
        '<text x="36" y="76" font-family="sans-serif" font-size="14" '
        'fill="#b9a8e8">índice 0–100: etapas, meta, estudo e participantes '
        '(demo offline)</text>',
    ]
    for i, p in enumerate(projetos):
        y = 108 + 44 * i
        w = int(430 * p["protagonismo"] / 100)
        cor = "#b6f09c" if p["estado"] == "em movimento" else (
            "#8b5cf6" if p["estado"] == "concluído" else "#f472b6")
        nome = (p["nome"].replace("&", "&amp;").replace("<", "&lt;"))
        partes += [
            f'<text x="36" y="{y + 16}" font-family="sans-serif" '
            f'font-size="15" fill="#e9e2ff">{nome}</text>',
            f'<rect x="300" y="{y}" width="430" height="20" rx="10" '
            'fill="#2a1a52"/>',
            f'<rect x="300" y="{y}" width="{w}" height="20" rx="10" '
            f'fill="{cor}"/>',
            f'<text x="744" y="{y + 16}" font-family="sans-serif" '
            f'font-size="15" font-weight="bold" fill="#d9f99d">'
            f'{p["protagonismo"]:.1f}</text>',
        ]
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
