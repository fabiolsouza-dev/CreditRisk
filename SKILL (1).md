---
name: analise-limite-credito-b2b
description: Analisa e sugere limite de crédito e prazo para clientes B2B (um cliente ou carteira inteira) com score, bloqueios, concentração por grupo econômico, alçada e parecer de crédito.
---

# Análise de limite de crédito B2B

Sugere **limite, prazo e condições** para clientes pessoa jurídica, de forma reproduzível e auditável, e redige o parecer. A decisão final é sempre humana: a skill recomenda e documenta, não aprova.

Arquivos da skill:
- `scripts/limite_credito.py` — calculadora (score, bloqueios, métodos de limite, concentração, alçada). Todo número sai dela, nunca de conta de cabeça.
- `references/politica_modelo.json` — parâmetros da política (pesos, classes, % de limite, tetos, bloqueios, alçadas). **Os valores vêm como exemplo e não estão validados.**
- `assets/modelo_clientes.csv` — modelo de planilha de entrada com todas as colunas reconhecidas.

## Regras que vencem tudo

1. **Não inventar dado.** Campo não informado fica vazio (dado ausente), nunca zero nem estimativa. A calculadora redistribui o peso e mostra a cobertura de dados; abaixo de 60% o score é provisório e isso tem de aparecer no parecer.
2. **Política da empresa primeiro.** Pedir a política de crédito e copiar `politica_modelo.json` para o diretório de trabalho com os parâmetros dela. Se o usuário não tiver política, rodar com o modelo e escrever no topo do resultado: "Parâmetros de exemplo, não validados pela política da empresa".
3. **Concentração é risco à parte.** Um cliente que paga em dia ainda pode exigir teto se representar fatia grande da carteira ou do PL da credora. Avaliar também pela soma do **grupo econômico**.
4. **Bloqueio é bloqueio.** Recuperação judicial ou falência, CNPJ/RUC inativo, vencidos internos acima do máximo, protestos acima do máximo e empresa nova sem garantia zeram o limite (venda antecipada). Exceção só por alçada, registrada no parecer.
5. **Dados pessoais de sócios** (CPF, cédula) só para a finalidade de crédito, sem copiar para resumos (LGPD no Brasil; Ley 6534/2020 no Paraguai).

## Fluxo

### 1. Escopo (perguntar só o que faltar, com a ferramenta de perguntas)
- Um cliente (pedido novo, aumento de limite, revisão) ou a carteira inteira?
- País/moeda e bureaus disponíveis (ex.: Serasa Experian, Boa Vista, Quod no Brasil; Informconf/Equifax no Paraguai).
- Existe política de crédito escrita, seguro de crédito, e quais são as alçadas?
- Valor total da carteira de contas a receber e PL da empresa credora (para os tetos de concentração).

### 2. Coleta (checklist)
| Bloco | O que buscar | Fonte típica |
|---|---|---|
| Cadastral | Fundação, situação cadastral, sócios, grupo econômico, endereço | Receita Federal (BR) / DNIT (PY), ficha cadastral |
| Bureau | Score, protestos, pendências financeiras, RJ/falência, consultas recentes | Bureau contratado |
| Interno | Meses de relacionamento, atraso médio ponderado, % pago em atraso, maior atraso, vencidos atuais, maior acúmulo em 12 meses, exposição atual | ERP: aging e histórico de recebimentos |
| Financeiro | Faturamento, PL, dívida líquida, EBITDA, liquidez corrente (3 anos se possível; auditado é melhor) | Demonstrativos do cliente |
| Pedido | Compras mensais previstas, prazo pedido, limite solicitado | Área comercial |
| Garantias | Seguro de crédito, carta-fiança, aval com lastro, garantia real (valor coberto) | Contratos / seguradora |

Montar a planilha no formato de `assets/modelo_clientes.csv` (CSV com `;` ou XLSX). Valores na moeda do cliente; preencher `cambio_para_base` quando for outra moeda.

### 3. Cálculo
```bash
python3 <skill>/scripts/limite_credito.py --clientes clientes.xlsx --politica politica.json --saida analise_credito.xlsx
```
O que a calculadora faz:
- **Score 0–100** = média ponderada de 4 sub-scores (cadastral, bureau, comportamento interno, financeiro). Sem histórico (< 3 meses) o comportamento interno fica ausente, e não zero.
- **Classe A–E** pelo score; cada classe tem fator de limite, prazo máximo e ação.
- **Limite base** = menor valor entre: necessidade (compras mensais × (prazo + ciclo de faturamento) / 30), limite solicitado e teto de risco (capacidade = menor entre % do faturamento mensal e % do PL do cliente; sem demonstrativos, usa maior acúmulo em 12 meses × fator).
- Limite × fator da classe → corte pelo teto de concentração → + garantias (sem passar da necessidade ou do pedido) → bloqueios zeram.
- Alerta de grupo econômico acima do teto, exposição atual acima do limite e prazo reduzido.
- Aba "Premissas" com todos os parâmetros usados, para auditoria.

As faixas de pontuação (fundação, alavancagem, liquidez, penalidades) ficam no topo do script e também são exemplos: ajustar à política quando ela as definir.

### 4. Análise qualitativa (o que o score não vê)
Revisar e registrar, por cliente relevante:
- **5 Cs**: caráter (histórico e reputação), capacidade, capital, colateral, condições (setor, ciclo, câmbio).
- **Sinais de alerta**: mudança societária ou de endereço recente; pedido muito acima do histórico; muitas consultas recentes no bureau; sócios com restrições; dependência de poucos clientes; receita em moeda diferente da dívida; demonstrativos sem assinatura ou incoerentes (ex.: liquidez alta com vencidos altos).
- O analista pode recomendar limite diferente do calculado, **desde que justifique por escrito** e indique a alçada.

### 5. Saídas
- **Carteira**: a planilha `analise_credito.xlsx` + resumo no chat (quantos bloqueados, maiores exposições, alertas de concentração e de exposição acima do limite).
- **Um cliente**: parecer de crédito (documento) com esta estrutura:
  1. Recomendação — limite, prazo, condições e garantias exigidas, alçada aprovadora.
  2. Dados do pedido — solicitado vs. necessidade calculada.
  3. Score e classe — sub-scores, cobertura de dados e dados ausentes.
  4. Comportamento interno — atrasos, vencidos, maior acúmulo, exposição atual.
  5. Situação financeira e de bureau — indicadores com fonte e data-base.
  6. Concentração — % da carteira, grupo econômico.
  7. Riscos e mitigantes — cada risco com um mitigante real (garantia, prazo menor, antecipação, seguro); "bom relacionamento" não é mitigante.
  8. Premissas e limitações — política usada (ou aviso de parâmetros de exemplo), datas das consultas, o que não foi verificado.
  9. Revisão — data da próxima revisão pela classe e gatilhos antecipados.

### 6. Monitoramento (gatilhos de revisão antecipada)
Atraso acima de 15 dias, novo protesto ou pendência, queda de classe no bureau, uso acima de 90% do limite por 2 meses, mudança societária, pedido de aumento, notícia de RJ no setor ou no grupo.

## Verificação antes de entregar
- Conferir se a soma dos limites bate com o total impresso pela calculadora e se todo bloqueado está com limite 0.
- Conferir que nenhum número do parecer foi digitado à mão: todos vêm da planilha de saída.
- Dizer explicitamente o que não foi checado (ex.: consulta ao bureau feita pelo usuário, demonstrativos não auditados).

## Créditos
Ideias adaptadas (sem cópia de código) de skills MIT no GitHub: natan-mohart/24-finance-skills-for-claude (`credit-risk-scoring`: concentração como sinal separado e alertas ligados a ações) e gajetoso/financeskills (`credit-analysis`: estrutura de parecer, riscos com mitigantes, teste de estresse).
