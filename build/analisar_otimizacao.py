#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aplica o método de otimização 14d · 7d · 3d · 1d (ver GUIA-OTIMIZACAO.md) sobre
`build/relatorios_dados.json` e imprime, por campanha / conjunto / anúncio, o
estado de cada janela (🟢/🟡/🔴/⚪), vendas + CAC por estrutura e a AÇÃO sugerida.

É só leitura e só recomenda — nunca mexe no Meta. Usa as MESMAS métricas da
dashboard (gasto COM imposto, MQL, venda cruzada por telefone), então o CAC e o
CPMQL daqui batem 1:1 com a tela.

Uso:
    python build/analisar_otimizacao.py --meta-cpmql 55
    python build/analisar_otimizacao.py --meta-cpmql 55 --meta-cac 300 --nivel conjunto
    python build/analisar_otimizacao.py --meta-cpmql 55 --nivel anuncio --min-gasto 150
"""
from __future__ import annotations

import argparse
import json
import sys

JANELAS = [("14d", "14d"), ("7d", "7d"), ("3d", "3d"), ("1d", "ontem")]  # (rótulo, chave no JSON)
ICON = {"verde": "🟢", "amarelo": "🟡", "vermelho": "🔴", "sem": "⚪"}
ORDEM_NIVEL = {"campanha": ("por_campanha", ("campanha",)),
               "conjunto": ("por_conjunto", ("campanha", "conjunto")),
               "anuncio": ("por_anuncio", ("campanha", "conjunto", "anuncio"))}


def estado(row, meta, min_gasto, tol):
    """Estado de UMA janela. Sem amostra (gasto baixo) => 'sem' (não vota).
    Gasto >= 3x a meta sem nenhum MQL => vermelho (gastou o equivalente a 3 MQLs
    e não veio nenhum)."""
    if not row or row["spend"] < min_gasto:
        return "sem", None
    if not row["mqls"]:
        return ("vermelho", None) if row["spend"] >= 3 * meta else ("sem", None)
    r = row["cpmql"] / meta
    return ("verde" if r <= 1 else "amarelo" if r <= 1 + tol else "vermelho"), r


def acao(estados, razoes, cac_ok):
    votos = [(i, e) for i, e in enumerate(estados) if e != "sem"]
    if not votos:
        return "Mantém (sem amostra)"
    n = len(votos)
    reds = [i for i, e in votos if e == "vermelho"]
    greens = [i for i, e in votos if e == "verde"]
    recentes = [i for i, _ in votos][-2:]          # as 2 janelas votantes mais recentes
    recentes3 = [i for i, _ in votos][-3:]
    if len(reds) == n:                              # tudo que tem amostra está fora
        rz = [x for x in razoes if x]
        pior = (sum(rz) / len(rz)) if rz else 99    # sem MQL => muito fora
        if n == 4 or pior > 3:
            return "PAUSA" + (" (confira CAC: está ok)" if cac_ok else "")
        return "Reduz forte (-50%)" if pior > 2 else "Reduz leve (-20%)"
    if len(reds) >= 3:
        return "Reduz forte (-50%)"
    if len(reds) == 2 and all(i in reds for i in recentes):
        return "Reduz leve (-20%)"
    if len(greens) == n and n == 4:
        return "Escala forte (passos de ~25%)"
    if len(greens) >= 3 and all(i in greens for i in recentes3):
        return "Escala até 50%"
    if len(greens) >= 2 and all(i in greens for i in recentes):
        return "Escala até 20%"
    return "Mantém"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", default="build/relatorios_dados.json")
    ap.add_argument("--meta-cpmql", type=float, required=True, help="meta de CPMQL COM imposto (R$)")
    ap.add_argument("--meta-cac", type=float, default=None, help="meta de CAC COM imposto (R$), opcional")
    ap.add_argument("--nivel", choices=list(ORDEM_NIVEL), default="campanha")
    ap.add_argument("--min-gasto", type=float, default=100.0, help="gasto mínimo p/ a janela ter amostra")
    ap.add_argument("--tol", type=float, default=0.30, help="faixa amarela acima da meta (0,30 = +30%%)")
    a = ap.parse_args()

    d = json.load(open(a.dados, encoding="utf-8"))
    print(f"# dados gerados em {d['generated_at']} · meta CPMQL R$ {a.meta_cpmql:.0f}"
          f" · meta CAC {'R$ %.0f' % a.meta_cac if a.meta_cac else 'não definida'}", file=sys.stderr)
    campo, chaves = ORDEM_NIVEL[a.nivel]

    estruturas = {}
    for _, k in JANELAS:
        for r in d["periodos"][k][campo]:
            estruturas.setdefault(tuple(r[c] for c in chaves), {})[k] = r

    linhas = []
    for key, por_janela in estruturas.items():
        if key[0].startswith("(sem"):
            continue
        ests, rzs = [], []
        for _, k in JANELAS:
            e, r = estado(por_janela.get(k), a.meta_cpmql, a.min_gasto, a.tol)
            ests.append(e)
            rzs.append(r)
        r14 = por_janela.get("14d") or {}
        cac = r14.get("cac")
        cac_ok = bool(cac and a.meta_cac and cac <= a.meta_cac)
        linhas.append((r14.get("spend", 0), key, ests, por_janela, acao(ests, rzs, cac_ok), cac_ok))
    linhas.sort(key=lambda x: -x[0])

    print(f"{'ESTRUTURA':<64} {'14d 7d 3d 1d':<14} {'CPMQL 14d/7d':<14} {'VENDAS 14d':<10} {'CAC':<9} AÇÃO")
    for spend, key, ests, pj, ac, cac_ok in linhas:
        nome = " > ".join(x.replace("MEDNEXUS | E6-VEN | P2-FRIO | ", "")[:34] for x in key)[:62]
        c14, c7 = (pj.get("14d") or {}), (pj.get("7d") or {})
        f = lambda v: "-" if v is None else f"{v:.0f}"
        print(f"{nome:<64} {' '.join(ICON[e] for e in ests):<14} {f(c14.get('cpmql'))+'/'+f(c7.get('cpmql')):<14} "
              f"{c14.get('vendas', 0):<10} {f(c14.get('cac')):<9} {ac}")


if __name__ == "__main__":
    main()
