# GUIA-OTIMIZACAO — Como otimizar campanhas

> O Claude só **recomenda**. Pausar, ativar ou mudar verba no Meta exige
> confirmação explícita do gestor, ação por ação.

## 0. Regra de ouro: SEMPRE olhar as métricas reais pela dashboard do projeto

Antes de qualquer recomendação, ler os números **da dashboard do cliente**
(não de memória, não só da interface do Meta):

1. Abrir o repositório do cliente (seção "Clientes" abaixo) e ler
   `build/relatorios_dados.json` (números já agregados e cruzados com Leads,
   MQL e Vendas) e, se precisar do bruto, a dashboard publicada.
2. Usar o **Meta Ads ao vivo** só para o que a dashboard não tem: status,
   orçamento, fase de aprendizado, entrega, frequência.
3. As métricas oficiais são as da dashboard: gasto **com imposto**, MQL pela
   regra do cliente e venda cruzada por telefone. Se Meta e dashboard
   divergirem, vale a dashboard; avisar a divergência.
4. Ler `build/GUIA-INTERPRETACAO-METRICAS.md` antes de diagnosticar.
5. As metas (CPMQL/CAC) ficam no painel da aba Relatório (`localStorage`) e
   nos defaults de `build.py`; **perguntar ao gestor** se estiverem "não definidas".

## 1. Método 14d · 7d · 3d · 1d

Métrica principal: **CPMQL** (ou CAC, quando houver vendas suficientes).
Compare cada janela com a meta: 🟢 dentro da meta · 🔴 fora.

| Situação | Ação |
|---|---|
| 🔴 nas 4 janelas (muito fora) | **Pausa** |
| 🔴 em 3 janelas | **Reduz forte** (−50%) |
| 🔴 em 2 janelas recentes (3d e 1d) | **Reduz leve** (−20%) |
| 🔴 em 1 janela | **Mantém** |
| 🟢 nas 4 janelas | **Escala forte** |
| 🟢 em 3 janelas recentes (7d, 3d, 1d) | **Escala até 50%** |
| 🟢 em 2 janelas recentes (3d e 1d) | **Escala até 20%** |
| 🟢 em 1 janela | **Mantém** |

## 2. Travas

1. **Sem amostra, sem decisão.** Janela com pouco gasto ou poucos MQLs não
   conta. Sem nenhuma janela com amostra → mantém.
2. **Só dia fechado.** O 1d é ontem, nunca hoje parcial.
3. **Uma mudança por vez.** Após mexer na verba, esperar 72h antes de mexer
   de novo no mesmo item.
4. **Escala em passos** de no máximo ~25% por vez (evita reiniciar o aprendizado).
5. Se algo fugir do normal (rastreio/planilha parou, anúncio novo, só o 1d
   ruim), **avisar o gestor** em vez de aplicar a tabela.

## 2.1 Vendas e CAC entram SEMPRE na análise (lição de dez/2026)

Erro registrado: uma proposta foi montada só com CPMQL e quase pausou uma
campanha que **vende** (PURCHASE V2: CPMQL 4× a meta, mas 7 vendas, CAC R$ 302
e ROAS 11,3 na dashboard). **Nunca recomendar pausa/corte olhando só CPMQL.**

- As vendas **existem** (aba New Subscriptions × Conversas por telefone, atribuídas
  ao anúncio da 1ª conversa). Estão na dashboard: tabelas hierárquicas
  Campanha → Conjunto → Anúncio têm Vendas · CAC · Fat. · Receita · ROAS.
- `build/relatorios_dados.json` agora traz, em TODAS as janelas e níveis
  (`totais`, `por_campanha`, `por_conjunto`, `por_anuncio`, `criativos_consolidado`,
  `serie_diaria`): `vendas`, `fat`, `receita`, `cac`, `roas`, `roas_receita`,
  `ticket`, `convmql`. Fórmulas idênticas às do `app.js` (`salesOf`): CAC =
  gasto(c/ imposto)÷vendas · ROAS = fat÷gasto · ticket = fat÷vendas.
- Regra: se a estrutura tem venda na janela, **o CAC decide junto com o CPMQL**:
  - CPMQL 🔴 mas CAC dentro da meta (ou ROAS bom) → **não pausa**; no máximo
    reduz leve se o volume de MQL for fraco. Dizer isso explicitamente.
  - CPMQL 🟢/🟡 mas CAC 🔴 com amostra → **não escala**.
  - Venda tem atraso: CAC de 1d/3d é subestimado; decidir CAC em 14d/30d.
- Se o JSON estiver defasado (`generated_at` antigo, o coletor roda 1×/dia) ou sem
  as colunas novas, **pedir um print da dashboard** (ou rodar o coletor com os CSVs)
  em vez de assumir "sem venda".

Foto de referência (print da dashboard, gasto total R$ 12.471,99 — período do
print não identificado, compatível com "Este mês" em 30/11/2026):
total 14 vendas · CAC R$ 890,86 · Fat. R$ 75.546 · Receita R$ 21.583 · ROAS 6,1.
PURCHASE V2: 7 vendas, CAC R$ 302,50, Fat. R$ 23.838, ROAS 11,3 ·
PURCHASE V3: 1 venda, CAC R$ 827,59, Fat. R$ 20.000, ROAS 24,2 ·
LEAD-ADS CBO 10-19: 1 venda, CAC R$ 2.474 · demais campanhas LEAD-ADS: 0 vendas.
Ticket varia muito (R$ 3.000 a R$ 20.000): poucas vendas movem o ROAS — julgar
com cuidado, sempre citando o n de vendas.

## 2.2 Metas e teto de verba (MedNexus)

- **Meta de CPMQL: R$ 55 (COM imposto)**, "neste primeiro momento" — já está em
  `META_CPMQL` de `build.py`. Meta de CAC: ainda não definida (pedir ao gestor).
- **Verba máxima: R$ 600/dia COM imposto** (assumido diário; confirmar). O gasto no
  Meta Ads vem SEM imposto: teto no Meta = 600 ÷ 1,13806 ≈ **R$ 527/dia** somando
  as contas **MedNexus CA1 (900675294624191) + CA2 (621590540931248)**.
- O Meta pode gastar até **75% acima** do orçamento diário num dia (limite semanal =
  7× o diário; fonte: conhecimento da Meta, confirmar na doc). Observado aqui: dia
  seguinte a fim de semana parado gastou 134% (R$ 725 contra R$ 540 = R$ 826 c/ imposto).
  Teto **garantido** de R$ 600 c/ imposto no pior caso: `soma dos orçamentos × 1,75 ×
  1,13806 ≤ 600` → **soma ≤ R$ 300/dia sem imposto** (≈ R$ 341 c/ imposto em dia
  normal). NÃO usar R$ 390 (só cobre o pior dia já observado, não o pior possível; erro
  registrado em dez/2026). Acima de R$ 300, avisar o gestor de que o teto pode ser
  excedido e perguntar se aceita o risco.
- Ideia a testar (não verificada): limite de gasto diário por conjunto (`daily_spend_cap`)
  trava o gasto em 100% do orçamento e permitiria somar mais que R$ 300.
- Sempre listar orçamento atual → proposto por campanha/conjunto e o total com imposto.

## 2.3 Ferramenta: `build/analisar_otimizacao.py`

Aplica a tabela da seção 1 sobre `relatorios_dados.json` e imprime, por estrutura,
o estado das 4 janelas, CPMQL 14d/7d, **vendas 14d, CAC** e a ação sugerida:

```bash
python build/analisar_otimizacao.py --meta-cpmql 55                      # por campanha
python build/analisar_otimizacao.py --meta-cpmql 55 --meta-cac 300 --nivel conjunto
python build/analisar_otimizacao.py --meta-cpmql 55 --nivel anuncio --min-gasto 150
```

Regras codificadas (extensão do método para quando só 14d/7d têm amostra): janela
com gasto < R$ 100 não vota; gasto ≥ 3× meta sem MQL = 🔴; todas as janelas votantes
🔴 → CPMQL médio > 3× meta pausa, > 2× reduz forte, senão reduz leve; com CAC dentro
da meta a ferramenta avisa "confira CAC: está ok" em vez de pausar às cegas. É só
leitura/recomendação — aplicar no Meta exige aprovação do gestor.

Fluxo de uma análise completa: (1) ler `relatorios_dados.json` (checar `generated_at`)
→ (2) `analisar_otimizacao.py` → (3) Meta Ads ao vivo das 2 contas (status, orçamento,
aprendizado, frequência) → (4) montar proposta com CPMQL **e** vendas/CAC, orçamentos
antes→depois e total com imposto vs. R$ 600 → (5) pedir aprovação item a item.

## 3. Pendências do gestor
- Meta de CAC (a de CPMQL já é R$ 55 c/ imposto).
- Confirmar se o teto de R$ 600 com imposto é por dia.
- Se a pausa de fim de semana nas contas é proposital (a segunda seguinte estoura o orçamento).
- Amostra mínima por janela (gasto e MQLs).
- Percentuais de "forte"/"leve" se quiser diferentes dos acima.

## 4. Clientes (acesso rápido)

| Cliente | Repositório | Dashboard publicada | Dados para otimização |
|---|---|---|---|
| MedNexus | https://github.com/metrics-odr/dash-mednexus | https://metrics-odr.github.io/dash-mednexus/ | `build/relatorios_dados.json` (+ Meta Ads: contas CA1 `900675294624191` e CA2 `621590540931248`) |

> Novo cliente: adicionar uma linha aqui com o link do repositório do cliente
> (e a dashboard publicada) ao concluir o checklist de novo cliente.
