"""CLI: demo | mediar <caso.json> | grafico <saida.svg> | serve | --version."""
from __future__ import annotations

import json
import sys

from . import PORTA, __version__
from .core import caso_demo, grafico_svg, mediar
from .server import servir

USO = """ARA 229 · Mediação de Conflitos
Uso:
  ara229 demo                     caso fictício determinístico (offline)
  ara229 mediar <caso.json>       monta a mesa e o acordo em cláusulas
  ara229 grafico <saida.svg>      barras de tensão por tema
  ara229 serve                    interface em http://127.0.0.1:2290
  ara229 --version
"""


def _imprimir(r: dict) -> None:
    print(f"Disputa: {r['disputa']}")
    print(f"Partes à mesa: {', '.join(r['partes'])}")
    print(f"Viabilidade do acordo: {r['viabilidade']}/100 — {r['veredito']}")
    print("\nTemas (tensão 0–25):")
    for t in r["temas"]:
        print(f"  - {t['tema']}: tensão {t['tensao']} · {t['leitura']}")
    print("\nAcordo em cláusulas:")
    for i, c in enumerate(r["clausulas"], 1):
        print(f"  {i}. {c}")
    print("\nRiscos:")
    for risco in r["riscos"]:
        print(f"  - {risco}")
    if r["observacoes"]:
        print(f"\nObservações: {r['observacoes']}")
    print(f"\n{r['ressalva']}")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "ajuda"):
        print(USO)
        return 0
    comando = args[0]
    try:
        if comando == "--version":
            print(f"ara229 {__version__}")
        elif comando == "demo":
            _imprimir(mediar(caso_demo()))
        elif comando == "mediar":
            if len(args) < 2:
                print("uso: ara229 mediar <caso.json>", file=sys.stderr)
                return 2
            with open(args[1], encoding="utf-8") as fh:
                _imprimir(mediar(json.load(fh)))
        elif comando == "grafico":
            destino = args[1] if len(args) > 1 else "assets/grafico.svg"
            with open(destino, "w", encoding="utf-8") as fh:
                fh.write(grafico_svg())
            print(f"gráfico escrito em {destino}")
        elif comando == "serve":
            servir(int(args[1]) if len(args) > 1 else PORTA)
        else:
            print(f"comando desconhecido: {comando}\n{USO}", file=sys.stderr)
            return 2
    except (OSError, ValueError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 0
