"""Núcleo de mediação: terreno comum, tensão por tema e acordo em cláusulas.

Tudo local e determinístico. Não é aconselhamento jurídico: é uma mesa de
organização da conversa — quem decide e assina são as partes (e, quando
preciso, um mediador humano ou profissional do Direito).
"""
from __future__ import annotations

import re
import unicodedata

_SEGREDO = re.compile(
    r"(?i)\b(token|senha|password|api[_-]?key|segredo|bearer)\b\s*[:=]?\s*\S+"
)


def mascarar(texto: str) -> str:
    """Mascara segredos que apareçam em qualquer texto de entrada."""
    return _SEGREDO.sub(lambda m: f"{m.group(1)}=***", str(texto))


def _norm(texto: str) -> str:
    base = unicodedata.normalize("NFKD", str(texto).strip().lower())
    return "".join(c for c in base if not unicodedata.combining(c))


def _num(valor, campo: str) -> int:
    try:
        n = int(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{campo} precisa ser um número de 1 a 5") from None
    if not 1 <= n <= 5:
        raise ValueError(f"{campo} precisa estar entre 1 e 5 (veio {n})")
    return n


def validar(caso: dict) -> dict:
    if not isinstance(caso, dict):
        raise ValueError("o caso precisa ser um objeto JSON")
    partes = caso.get("partes")
    if not isinstance(partes, list) or len(partes) < 2:
        raise ValueError("informe ao menos duas partes em 'partes'")
    nomes = []
    for parte in partes:
        if not isinstance(parte, dict) or not str(parte.get("nome", "")).strip():
            raise ValueError("cada parte precisa de um 'nome'")
        nome = str(parte["nome"]).strip()
        if _norm(nome) in [_norm(n) for n in nomes]:
            raise ValueError(f"parte repetida: {nome}")
        nomes.append(nome)
        pedidos = parte.get("pedidos", [])
        if not isinstance(pedidos, list) or not pedidos:
            raise ValueError(f"{nome} precisa de ao menos um pedido")
        for pedido in pedidos:
            if not str(pedido.get("tema", "")).strip():
                raise ValueError(f"pedido de {nome} sem 'tema'")
            if not str(pedido.get("posicao", "")).strip():
                raise ValueError(f"pedido de {nome} sem 'posicao'")
            _num(pedido.get("intensidade"), f"intensidade de {nome}")
            _num(pedido.get("flexibilidade"), f"flexibilidade de {nome}")
    return caso


def analisar_temas(caso: dict) -> list[dict]:
    """Agrupa pedidos por tema e mede tensão × terreno comum de cada um."""
    por_tema: dict[str, dict] = {}
    for parte in caso["partes"]:
        for pedido in parte["pedidos"]:
            chave = _norm(pedido["tema"])
            item = por_tema.setdefault(
                chave,
                {"tema": str(pedido["tema"]).strip(), "posicoes": []},
            )
            item["posicoes"].append(
                {
                    "parte": str(parte["nome"]).strip(),
                    "posicao": mascarar(str(pedido["posicao"]).strip()),
                    "intensidade": _num(pedido["intensidade"], "intensidade"),
                    "flexibilidade": _num(pedido["flexibilidade"], "flexibilidade"),
                }
            )
    temas = []
    for item in por_tema.values():
        pos = item["posicoes"]
        inten = sum(p["intensidade"] for p in pos) / len(pos)
        flex = sum(p["flexibilidade"] for p in pos) / len(pos)
        # Tensão: importa muito e cede pouco. 0 (leve) a 25 (impasse).
        tensao = round(inten * (6 - flex), 1)
        impasse = any(p["intensidade"] == 5 and p["flexibilidade"] == 1 for p in pos)
        compartilhado = len({p["parte"] for p in pos}) > 1
        if impasse:
            leitura = "impasse: alguém trata o tema como inegociável"
        elif not compartilhado:
            leitura = "pedido de uma parte só: ouvir e registrar"
        elif flex >= 3.5:
            leitura = "terreno comum: há margem dos dois lados"
        else:
            leitura = "negociável com mediação e prazo de teste"
        temas.append(
            {
                "tema": item["tema"],
                "posicoes": pos,
                "compartilhado": compartilhado,
                "intensidade_media": round(inten, 2),
                "flexibilidade_media": round(flex, 2),
                "tensao": tensao,
                "impasse": impasse,
                "leitura": leitura,
            }
        )
    temas.sort(key=lambda t: (-t["tensao"], _norm(t["tema"])))
    return temas


def viabilidade(temas: list[dict], caso: dict) -> int:
    """0–100: sobe com flexibilidade e temas compartilhados, cai com impasse."""
    if not temas:
        return 0
    flex = sum(t["flexibilidade_media"] for t in temas) / len(temas)
    compartilhados = sum(1 for t in temas if t["compartilhado"]) / len(temas)
    impasses = sum(1 for t in temas if t["impasse"])
    limites = sum(len(p.get("limites", []) or []) for p in caso["partes"])
    pontos = 30 + flex * 10 + compartilhados * 15 - impasses * 18 - min(limites, 6) * 2
    return max(0, min(100, round(pontos)))


def _clausula_do_tema(tema: dict) -> str:
    posicoes = "; ".join(f"{p['parte']}: {p['posicao']}" for p in tema["posicoes"])
    if tema["impasse"]:
        return (
            f"Sobre {tema['tema']} ({posicoes}), as partes reconhecem o impasse "
            "e adiam a decisão por 14 dias, sem medidas unilaterais nesse período."
        )
    if tema["compartilhado"]:
        return (
            f"Sobre {tema['tema']} ({posicoes}), vale o meio-termo testável por "
            "30 dias: cada parte cede na parte flexível do seu pedido e o "
            "resultado é revisto na data de revisão."
        )
    unica = tema["posicoes"][0]
    return (
        f"Sobre {tema['tema']}, fica registrado o pedido de {unica['parte']} "
        f"({unica['posicao']}); as demais partes respondem por escrito em até 7 dias."
    )


def mediar(caso: dict) -> dict:
    """Monta a mesa: temas, viabilidade, riscos e o acordo em cláusulas."""
    validar(caso)
    disputa = mascarar(str(caso.get("disputa", "Disputa sem título")).strip())
    partes = [str(p["nome"]).strip() for p in caso["partes"]]
    temas = analisar_temas(caso)
    score = viabilidade(temas, caso)
    fatos = [mascarar(str(f).strip()) for f in caso.get("fatos", []) or [] if str(f).strip()]
    limites = [
        {"parte": str(p["nome"]).strip(), "limite": mascarar(str(l).strip())}
        for p in caso["partes"]
        for l in (p.get("limites", []) or [])
        if str(l).strip()
    ]
    reparacao = [
        t for t in temas
        if any(k in _norm(t["tema"]) for k in ("dano", "repar", "prejuizo", "conserto", "ressarc"))
    ]

    clausulas = [
        f"As partes ({', '.join(partes)}) reconhecem a disputa “{disputa}” e "
        "concordam em resolvê-la por conversa registrada, sem retaliação."
    ]
    if fatos:
        clausulas.append("Fatos aceitos por todos: " + "; ".join(fatos) + ".")
    clausulas.extend(_clausula_do_tema(t) for t in temas)
    if reparacao:
        nomes = ", ".join(t["tema"] for t in reparacao)
        clausulas.append(
            f"Reparação ({nomes}): quem causou o dano apresenta orçamento ou "
            "plano de conserto em 7 dias; o custo é dividido como combinado "
            "por escrito antes do serviço começar."
        )
    if limites:
        clausulas.append(
            "Limites respeitados: "
            + "; ".join(f"{l['parte']} — {l['limite']}" for l in limites)
            + "."
        )
    clausulas.append(
        "Canal único de comunicação: mensagens sobre a disputa vão para um "
        "único fio/grupo com todos, em horário comercial, sem áudios de madrugada."
    )
    clausulas.append(
        "Revisão em 30 dias: o que funcionou vira regra permanente; o que não "
        "funcionou volta à mesa antes de qualquer sanção ou exposição pública."
    )

    riscos = []
    for t in temas:
        if t["impasse"]:
            riscos.append(f"Impasse em “{t['tema']}”: considere mediador humano neutro.")
        elif t["tensao"] >= 15:
            riscos.append(f"Tensão alta em “{t['tema']}” ({t['tensao']}): trate primeiro, com prazo curto.")
    if score < 40:
        riscos.append("Viabilidade baixa: acordo parcial (só os temas leves) já é progresso.")
    if not riscos:
        riscos.append("Sem impasse detectado: o risco maior é não registrar o combinado.")

    if score >= 70:
        veredito = "acordo provável"
    elif score >= 45:
        veredito = "acordo possível com mediação"
    else:
        veredito = "comece pelo acordo parcial"

    return {
        "disputa": disputa,
        "partes": partes,
        "viabilidade": score,
        "veredito": veredito,
        "temas": temas,
        "clausulas": clausulas,
        "riscos": riscos,
        "observacoes": mascarar(str(caso.get("observacoes", "")).strip()),
        "ressalva": (
            "Organização da conversa, não aconselhamento jurídico. Disputas com "
            "violência, ameaça ou direitos indisponíveis pedem profissionais e "
            "órgãos competentes."
        ),
    }


def caso_demo() -> dict:
    return {
        "disputa": "Barulho e uso da área comum do prédio",
        "fatos": [
            "Festa no salão terminou às 1h40 no sábado",
            "Cadeira do salão quebrou durante a festa",
        ],
        "partes": [
            {
                "nome": "Moradora do 302",
                "pedidos": [
                    {"tema": "horário de silêncio", "posicao": "silêncio após as 22h", "intensidade": 5, "flexibilidade": 2},
                    {"tema": "reparação do dano", "posicao": "conserto da cadeira em uma semana", "intensidade": 4, "flexibilidade": 3},
                ],
                "limites": ["sem exposição no grupo do prédio"],
            },
            {
                "nome": "Morador do 401",
                "pedidos": [
                    {"tema": "horário de silêncio", "posicao": "festas até meia-noite aos sábados", "intensidade": 3, "flexibilidade": 4},
                    {"tema": "reparação do dano", "posicao": "divide o conserto com os convidados", "intensidade": 3, "flexibilidade": 4},
                    {"tema": "reserva do salão", "posicao": "reserva com 7 dias de antecedência", "intensidade": 2, "flexibilidade": 5},
                ],
                "limites": ["sem multa sem aviso prévio"],
            },
        ],
        "observacoes": "síndica acompanha; token=exemplo-secreto não deve vazar",
    }


def grafico_svg(resultado: dict | None = None) -> str:
    """Barras de tensão por tema — determinístico byte a byte."""
    r = resultado or mediar(caso_demo())
    temas = r["temas"]
    largura, altura = 880, 120 + 64 * len(temas)
    linhas = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#0b1220"/>',
        '<text x="36" y="48" font-family="sans-serif" font-size="26" font-weight="700" fill="#e8eefc">Tensão por tema — mesa de mediação</text>',
        f'<text x="36" y="78" font-family="sans-serif" font-size="16" fill="#8fb4ff">{r["disputa"]} · viabilidade {r["viabilidade"]}/100</text>',
    ]
    for i, t in enumerate(temas):
        y = 112 + i * 64
        w = int(t["tensao"] / 25 * 460)
        cor = "#ff5d73" if t["impasse"] else "#4da3ff" if t["tensao"] >= 12 else "#37d99a"
        linhas.append(f'<text x="36" y="{y + 18}" font-family="sans-serif" font-size="17" fill="#e8eefc">{t["tema"]}</text>')
        linhas.append(f'<rect x="36" y="{y + 26}" width="460" height="16" rx="8" fill="#1b2947"/>')
        linhas.append(f'<rect x="36" y="{y + 26}" width="{w}" height="16" rx="8" fill="{cor}"/>')
        linhas.append(f'<text x="512" y="{y + 40}" font-family="sans-serif" font-size="16" fill="#c9d8ff">{t["tensao"]} · {t["leitura"]}</text>')
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"
