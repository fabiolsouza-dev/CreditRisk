#!/usr/bin/env python3
"""
Calculadora de limite de credito B2B.

Uso:
    python3 limite_credito.py --clientes clientes.xlsx --politica politica.json --saida resultado.xlsx

Entrada (CSV ou XLSX, uma linha por cliente). Colunas reconhecidas
(todas opcionais exceto 'cliente'; campo ausente = dado ausente, nunca zero):

  Identificacao : cliente, documento, grupo_economico, moeda, cambio_para_base
  Cadastral     : meses_fundacao, situacao_cadastral (ativa/inativa)
  Bureau        : score_bureau (0-1000), protestos_valor, pendencias_financeiras_valor,
                  recuperacao_judicial (sim/nao)
  Interno       : meses_relacionamento, atraso_medio_ponderado_dias, pct_pago_em_atraso (0-1),
                  maior_atraso_dias, vencidos_atuais_valor, vencidos_atuais_dias_max,
                  maior_acumulo_12m, exposicao_atual
  Financeiro    : faturamento_anual, patrimonio_liquido, divida_liquida, ebitda, liquidez_corrente
  Pedido        : compras_mensais_previstas, prazo_solicitado_dias, limite_solicitado
  Garantias     : garantia_valor (seguro de credito, carta-fianca, aval com lastro etc.)

Valores monetarios na moeda do cliente; 'cambio_para_base' converte para a moeda base
da politica (padrao 1).

As faixas de pontuacao abaixo sao REGRAS DE EXEMPLO. Ajuste-as a politica da empresa.
"""
import argparse
import json
import math
import sys

import pandas as pd

# ---------------------------------------------------------------------------
# Regras de pontuacao (EXEMPLO - ajustar a politica). Cada sub-score vai de 0 a 100.
# ---------------------------------------------------------------------------
FAIXAS_FUNDACAO = [(60, 100), (36, 80), (12, 60), (6, 35), (0, 15)]          # meses -> pontos
FAIXAS_ALAVANCAGEM = [(1, 100), (2, 80), (3, 60), (4, 35), (math.inf, 10)]   # DL/EBITDA <= x -> pontos
FAIXAS_LIQUIDEZ = [(1.5, 100), (1.2, 80), (1.0, 60), (0.8, 35), (0, 10)]     # LC >= x -> pontos
PENALIDADE_PROTESTO = 20
PENALIDADE_PENDENCIA = 20
MESES_MIN_HISTORICO = 3


def num(v):
    """Converte para float; vazio/NaN/texto invalido -> None (dado ausente)."""
    if v is None:
        return None
    if isinstance(v, str):
        v = v.strip().replace(".", "").replace(",", ".") if "," in v else v.strip()
        if v == "":
            return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


def sim(v):
    return str(v).strip().lower() in {"sim", "s", "yes", "y", "true", "1", "x"}


def faixa_min(valor, faixas):
    for limite, pts in faixas:
        if valor >= limite:
            return pts
    return faixas[-1][1]


def faixa_max(valor, faixas):
    for limite, pts in faixas:
        if valor <= limite:
            return pts
    return faixas[-1][1]


def sub_cadastral(r):
    if str(r.get("situacao_cadastral", "")).strip().lower() == "inativa":
        return 0.0
    m = num(r.get("meses_fundacao"))
    return None if m is None else float(faixa_min(m, FAIXAS_FUNDACAO))


def sub_bureau(r):
    s = num(r.get("score_bureau"))
    if s is None:
        return None
    pts = max(0.0, min(100.0, s / 10))
    if (num(r.get("protestos_valor")) or 0) > 0:
        pts -= PENALIDADE_PROTESTO
    if (num(r.get("pendencias_financeiras_valor")) or 0) > 0:
        pts -= PENALIDADE_PENDENCIA
    return max(0.0, pts)


def sub_interno(r):
    meses = num(r.get("meses_relacionamento"))
    if meses is None or meses < MESES_MIN_HISTORICO:
        return None
    pts = 100.0
    atraso = num(r.get("atraso_medio_ponderado_dias"))
    if atraso is not None and atraso > 0:
        pts -= min(45, 3 * atraso)
    pct = num(r.get("pct_pago_em_atraso"))
    if pct is not None:
        pts -= 40 * max(0.0, min(1.0, pct))
    maior = num(r.get("maior_atraso_dias"))
    if maior is not None:
        pts -= 15 if maior > 60 else 8 if maior > 30 else 0
    return max(0.0, pts)


def sub_financeiro(r):
    partes = []
    pl = num(r.get("patrimonio_liquido"))
    if pl is not None and pl <= 0:
        return 0.0
    ebitda, dl = num(r.get("ebitda")), num(r.get("divida_liquida"))
    if ebitda is not None and dl is not None:
        partes.append(10.0 if ebitda <= 0 else float(faixa_max(dl / ebitda, FAIXAS_ALAVANCAGEM)))
    lc = num(r.get("liquidez_corrente"))
    if lc is not None:
        partes.append(float(faixa_min(lc, FAIXAS_LIQUIDEZ)))
    return sum(partes) / len(partes) if partes else None


def classe_por_score(score, classes):
    for c in sorted(classes, key=lambda c: -c["score_min"]):
        if score >= c["score_min"]:
            return c
    return classes[-1]


def alcada(valor, alcadas):
    for a in alcadas:
        if a["ate"] is None or valor <= a["ate"]:
            return a["aprovador"]
    return alcadas[-1]["aprovador"]


def analisar(r, pol):
    cambio = num(r.get("cambio_para_base")) or 1.0
    m = lambda campo: (None if num(r.get(campo)) is None else num(r.get(campo)) * cambio)  # noqa: E731
    alertas, ausentes = [], []

    # --- Score ---
    subs = {
        "cadastral": sub_cadastral(r),
        "bureau": sub_bureau(r),
        "comportamento_interno": sub_interno(r),
        "financeiro": sub_financeiro(r),
    }
    pesos = pol["pesos_score"]
    disp = {k: v for k, v in subs.items() if v is not None}
    ausentes = [k for k, v in subs.items() if v is None]
    peso_disp = sum(pesos[k] for k in disp)
    score = sum(disp[k] * pesos[k] for k in disp) / peso_disp if peso_disp else None
    cobertura = peso_disp  # fracao do peso total que teve dado
    if cobertura < 0.6:
        alertas.append(f"Score com baixa cobertura de dados ({cobertura:.0%} do peso): tratar como provisorio")

    # --- Bloqueios ---
    blq = pol["bloqueios"]
    bloqueios = []
    if blq.get("recuperacao_judicial_ou_falencia") and sim(r.get("recuperacao_judicial", "")):
        bloqueios.append("Recuperacao judicial/falencia")
    if blq.get("situacao_cadastral_inativa") and str(r.get("situacao_cadastral", "")).strip().lower() == "inativa":
        bloqueios.append("Situacao cadastral inativa")
    venc_dias = num(r.get("vencidos_atuais_dias_max"))
    if venc_dias is not None and venc_dias > blq["titulos_vencidos_internos_dias_max"]:
        bloqueios.append(f"Titulos vencidos ha {venc_dias:.0f} dias (max {blq['titulos_vencidos_internos_dias_max']})")
    prot = m("protestos_valor")
    if prot is not None and prot > blq["protestos_valor_max"]:
        bloqueios.append(f"Protestos de {prot:,.2f} acima do maximo")
    garantia = m("garantia_valor") or 0.0
    fund = num(r.get("meses_fundacao"))
    if fund is not None and fund < blq["meses_fundacao_min_sem_garantia"] and garantia <= 0:
        bloqueios.append(f"Empresa com {fund:.0f} meses de fundacao e sem garantia")

    # --- Metodos de limite ---
    mt = pol["metodos_limite"]
    compras, prazo = m("compras_mensais_previstas"), num(r.get("prazo_solicitado_dias"))
    necessidade = compras * (prazo + mt["dias_ciclo_faturamento"]) / 30 if compras is not None and prazo is not None else None
    cap = []
    fat, pl = m("faturamento_anual"), m("patrimonio_liquido")
    if fat is not None:
        cap.append(mt["pct_faturamento_mensal_cliente"] * fat / 12)
    if pl is not None:
        cap.append(max(0.0, mt["pct_pl_cliente"] * pl))
    capacidade = min(cap) if cap else None
    acumulo = m("maior_acumulo_12m")
    historico = acumulo * mt["fator_maior_acumulo_12m"] if acumulo is not None else None
    solicitado = m("limite_solicitado")

    candidatos = {k: v for k, v in {"necessidade": necessidade, "solicitado": solicitado}.items() if v is not None}
    teto_risco = capacidade if capacidade is not None else historico
    if capacidade is None:
        alertas.append("Sem demonstrativos financeiros: capacidade estimada pelo historico interno" if historico is not None
                       else "Sem base financeira nem historico: limite depende so da necessidade declarada")
    if teto_risco is not None:
        candidatos["teto_risco"] = teto_risco
    base = min(candidatos.values()) if candidatos else None
    metodo_limitante = min(candidatos, key=candidatos.get) if candidatos else None
    if base is None:
        alertas.append("Sem dados de pedido (compras mensais/prazo ou limite solicitado): limite nao calculado")

    classe = classe_por_score(score, pol["classes"]) if score is not None else None
    limite_risco = base * classe["fator_limite"] if (base is not None and classe) else None

    # Concentracao (teto individual; grupo economico verificado depois)
    conc = pol["concentracao"]
    tetos = []
    if pol.get("carteira_total_ar", 0) > 0:
        tetos.append(conc["pct_max_carteira_ar"] * pol["carteira_total_ar"])
    if pol.get("patrimonio_liquido_credora", 0) > 0:
        tetos.append(conc["pct_max_pl_credora"] * pol["patrimonio_liquido_credora"])
    teto_conc = min(tetos) if tetos else None
    if teto_conc is None:
        alertas.append("Teto de concentracao nao aplicado: informe carteira_total_ar e/ou PL da credora na politica")

    limite_sem_garantia = limite_risco
    if limite_sem_garantia is not None and teto_conc is not None and limite_sem_garantia > teto_conc:
        alertas.append(f"Limite cortado pelo teto de concentracao ({teto_conc:,.2f})")
        limite_sem_garantia = teto_conc

    if bloqueios:
        limite_final = 0.0
    elif limite_sem_garantia is None:
        limite_final = None
    else:
        teto_pedido = min(v for k, v in candidatos.items() if k in ("necessidade", "solicitado")) if any(
            k in candidatos for k in ("necessidade", "solicitado")) else limite_sem_garantia + garantia
        limite_final = min(limite_sem_garantia + garantia, teto_pedido)

    prazo_sug = None
    if bloqueios:
        prazo_sug = 0
    elif classe is not None and prazo is not None:
        prazo_sug = min(prazo, classe["prazo_max_dias"])
        if prazo_sug < prazo:
            alertas.append(f"Prazo reduzido de {prazo:.0f} para {prazo_sug:.0f} dias pela classe {classe['classe']}")

    expo = m("exposicao_atual")
    if expo is not None and limite_final is not None and expo > limite_final:
        alertas.append(f"Exposicao atual ({expo:,.2f}) acima do limite sugerido: plano de reducao necessario")

    return {
        "cliente": r.get("cliente"),
        "documento": r.get("documento", ""),
        "grupo_economico": r.get("grupo_economico", "") if not pd.isna(r.get("grupo_economico", "")) else "",
        "score": None if score is None else round(score, 1),
        "cobertura_dados": round(cobertura, 2),
        "sub_cadastral": subs["cadastral"], "sub_bureau": subs["bureau"],
        "sub_interno": subs["comportamento_interno"], "sub_financeiro": subs["financeiro"],
        "dados_ausentes": ", ".join(ausentes),
        "classe": ("BLOQUEADO" if bloqueios else (classe["classe"] if classe else None)),
        "lim_necessidade": necessidade, "lim_capacidade": capacidade, "lim_historico": historico,
        "limite_solicitado": solicitado,
        "metodo_limitante": metodo_limitante,
        "limite_pos_classe": limite_risco,
        "teto_concentracao": teto_conc,
        "garantia": garantia,
        "limite_sugerido": None if limite_final is None else round(limite_final, 2),
        "prazo_sugerido_dias": prazo_sug,
        "exposicao_atual": expo,
        "alcada": alcada(limite_final, pol["alcadas"]) if limite_final else "-",
        "bloqueios": "; ".join(bloqueios),
        "acao": ("Bloquear credito / venda antecipada" if bloqueios else (classe["acao"] if classe else "Completar dados")),
        "alertas": "; ".join(alertas),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clientes", required=True)
    ap.add_argument("--politica", required=True)
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    pol = json.load(open(a.politica, encoding="utf-8"))
    df = pd.read_excel(a.clientes) if a.clientes.lower().endswith((".xlsx", ".xls")) else pd.read_csv(a.clientes, sep=None, engine="python")
    df.columns = [c.strip().lower() for c in df.columns]
    if "cliente" not in df.columns:
        sys.exit("Coluna obrigatoria 'cliente' nao encontrada.")
    res = pd.DataFrame([analisar(r.to_dict(), pol) for _, r in df.iterrows()])

    # Concentracao por grupo economico
    teto = res["teto_concentracao"].dropna()
    if len(teto):
        t = teto.iloc[0]
        grp = res[res["grupo_economico"] != ""].groupby("grupo_economico")["limite_sugerido"].sum()
        for g, soma in grp.items():
            if soma > t:
                msk = res["grupo_economico"] == g
                res.loc[msk, "alertas"] = res.loc[msk, "alertas"].apply(
                    lambda s: (s + "; " if s else "") + f"Grupo '{g}' soma {soma:,.2f}, acima do teto {t:,.2f}: ratear limites")

    res = res.sort_values("limite_sugerido", ascending=False, na_position="last")
    premissas = pd.DataFrame(
        [("aviso", pol.get("_aviso", ""))] + [(k, json.dumps(v, ensure_ascii=False)) for k, v in pol.items() if k != "_aviso"],
        columns=["parametro", "valor"])
    for c in ("bloqueios", "alertas", "dados_ausentes", "grupo_economico"):
        res[c] = res[c].fillna("")
    with pd.ExcelWriter(a.saida) as w:
        res.to_excel(w, sheet_name="Analise", index=False)
        premissas.to_excel(w, sheet_name="Premissas", index=False)

    print(f"{len(res)} clientes analisados -> {a.saida}")
    print(f"Bloqueados: {(res['bloqueios'] != '').sum()} | Com alertas: {(res['alertas'] != '').sum()}")
    print(f"Limite sugerido total: {res['limite_sugerido'].sum():,.2f} {pol.get('moeda_base', '')}")


if __name__ == "__main__":
    main()
