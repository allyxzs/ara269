import json
import sys

from . import core
from .server import servir

USO = """ARA 269 · Jovens em Rede — projetos, estudo e protagonismo juvenil

Uso:
  ara269 demo                      relatório da demo offline (dados fictícios)
  ara269 analisar <projetos.json>  analisa seus projetos (JSON local)
  ara269 grafico [saida.svg]       gera o gráfico SVG de protagonismo
  ara269 serve                     página local em http://127.0.0.1:2690
  ara269 --version                 versão
"""


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "ajuda"):
        print(USO)
        return 0
    comando, resto = args[0], args[1:]
    try:
        if comando == "--version":
            print(f"ara269 {core.VERSAO}")
        elif comando == "demo":
            print(core.texto_relatorio(core.demo()), end="")
        elif comando == "analisar":
            if not resto:
                print("uso: ara269 analisar <projetos.json>", file=sys.stderr)
                return 2
            with open(resto[0], encoding="utf-8") as f:
                entrada = json.load(f)
            print(core.texto_relatorio(core.analisar(entrada)), end="")
        elif comando == "grafico":
            destino = resto[0] if resto else "assets/grafico.svg"
            with open(destino, "w", encoding="utf-8", newline="\n") as f:
                f.write(core.grafico_svg())
            print(f"gráfico escrito em {destino}")
        elif comando == "serve":
            servir()
        else:
            print(f"comando desconhecido: {comando}\n\n{USO}", file=sys.stderr)
            return 2
    except (OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
