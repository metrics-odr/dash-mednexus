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

## 3. Pendências do gestor
- Metas de CPMQL e CAC.
- Amostra mínima por janela (gasto e MQLs).
- Percentuais de "forte"/"leve" se quiser diferentes dos acima.

## 4. Clientes (acesso rápido)

| Cliente | Repositório | Dashboard publicada | Dados para otimização |
|---|---|---|---|
| MedNexus | https://github.com/metrics-odr/dash-mednexus | https://metrics-odr.github.io/dash-mednexus/ | `build/relatorios_dados.json` |

> Novo cliente: adicionar uma linha aqui com o link do repositório do cliente
> (e a dashboard publicada) ao concluir o checklist de novo cliente.
