# GUIA-OTIMIZACAO — Método 14d · 7d · 3d · 1d (RASCUNHO v0.2)

> Status: rascunho em desenvolvimento. Itens marcados `[DEFINIR]` dependem de
> decisão do gestor. O Claude só **recomenda**; pausar/ativar/mudar orçamento no
> Meta exige confirmação explícita, ação por ação.

## 1. Método original (anotado como o gestor ditou)

Janelas: **14d · 7d · 3d · 1d**, olhando a métrica principal vs. a meta.

Fora da meta:
- "muito fora" nos 4 ranges → **pausa**
- em 3 ranges → **reduz agressivo**
- em 2 ranges recentes → **reduz de leve**
- em 1 range → **mantém**

Dentro da meta:
- nos 4 ranges → **escala agressivo**
- em 3 ranges recentes → **escala até 50%**
- em 2 ranges recentes → **escala até 20%**
- em 1 range recente → **mantém**

## 2. Lacunas do método original (o que o refinamento precisa cobrir)

- Quais 3 ranges? (as janelas são cumulativas: 14d contém 7d, que contém 3d, que contém 1d)
- E os casos mistos (parte dentro, parte fora, zona cinza entre meta e "muito fora")?
- Qual é a "métrica principal" e o que fazer se ela não tiver amostra?
- 1d tem pouco volume → ruído; como evitar decisão errada?
- Que % é "agressivo" e "leve"? Qual o intervalo entre mudanças?
- Fase de aprendizado, atraso de venda, fadiga, qualidade do lead, ABO vs CBO.

## 3. Proposta refinada

### 3.1 Métrica principal (hierarquia)
1. **CAC** (gasto c/ imposto ÷ vendas) — só se a janela tiver vendas suficientes `[DEFINIR mín.]`.
2. Senão **CPMQL** (gasto c/ imposto ÷ MQLs) — métrica padrão do funil atual.
3. Senão custo por lead/conversa **+ Tx-MQL** como proxy (nunca CPL sozinho).
Todas com o imposto de 13,806% já aplicado, igual ao dash.

### 3.2 Classificação de cada janela
| Estado | Regra |
|---|---|
| 🟢 Dentro | métrica ≤ meta |
| 🟡 Cinza | meta < métrica ≤ meta + 30% `[DEFINIR]` |
| 🔴 Muito fora | métrica > meta + 30% (ou gasto ≥ N× a meta sem nenhum MQL/venda) |
| ⚪ Sem amostra | gasto < mínimo ou MQLs < `VOLUME_MIN_AMOSTRAL` → **não conta voto** |

Janela ⚪ não vota. Se 14d e 7d forem ⚪ → "Em observação", sem ação de verba.

### 3.3 Janela 1d: peso baixo
- 1d só conta se gastou ≥ ~50% do orçamento diário `[DEFINIR]`; usar dia fechado (ontem), nunca hoje parcial.
- 1d sozinho nunca dispara pausa nem escala; só confirma ou alerta a tendência.
- Considerar dia da semana (fim de semana pode ter CPMQL naturalmente diferente).

### 3.4 Leitura por padrão (14d · 7d · 3d · 1d)
Pesos de recência: 1d e 3d indicam a direção atual; 14d dá a base de amostra.

| Padrão | Ação |
|---|---|
| 🔴🔴🔴🔴 | **Pausar** (anúncio/conjunto). Registrar motivo. |
| 🔴🔴🔴🟢/🟡 | Reduz agressivo, mas se 1d e 3d melhoraram, reduz de leve (recuperando) |
| 🔴🔴🔴⚪ ou 🔴🔴🔴🔴 com 3d/1d ⚪ | Reduz agressivo |
| 🟢/🟡 🔴 🔴 | Reduz de leve (piora recente) |
| 🔴 🟢 🟢 🟢 | Mantém (14d puxado por fase antiga) |
| 🟢🟢🔴🔴 ou 🟢🟢🟢🔴 | Mantém e observa (1d isolado = ruído) |
| 🟡 em maioria | Mantém, trabalhar criativo/público; sem escalar |
| 🟢🟢🟢🟢 | **Escala agressivo** (se passar nos pré-requisitos de 3.6) |
| ⚪🟢🟢🟢 | Escala até 50% |
| ⚪⚪🟢🟢 | Escala até 20% |
| qualquer 🟢 só em 1 range recente | Mantém |

> Regra geral de conflito: na dúvida entre duas ações, a mais conservadora vence para escalar; para pausar exige 14d e 7d ambos 🔴 com amostra.

### 3.5 Magnitudes e cadência `[DEFINIR valores]`
- Reduz agressivo: −50% do orçamento · Reduz leve: −20%
- Escala agressivo: +50% a +100% (em passos) · até 50% · até 20%
- No Meta, mudanças > 20–30% de uma vez tendem a reiniciar aprendizado; preferir passos de +20–30% a cada 48–72h, ou duplicar o conjunto.
- **Cooldown:** após qualquer mudança de verba, esperar 72h antes de reavaliar o mesmo item; 1 mudança de verba por dia por item.
- **Reavaliação** marcada a cada ação (data + janela que será olhada).

### 3.6 Pré-requisitos para ESCALAR (guardrails)
- Está entregando o orçamento atual (se não gasta o que tem, escalar verba não ajuda).
- Tx-MQL estável (qualidade do lead não caiu enquanto o CPL melhorou).
- Se há vendas: CAC/ROAS dentro da meta ou, no mínimo, MQLs gerando venda no histórico (CPMQL bom + 0 venda após N MQLs = não escalar `[DEFINIR N]`).
- Frequência e CTR sem sinal de fadiga (frequência alta + CTR caindo = renovar criativo antes de escalar).
- Fora da fase de aprendizado / sem edição significativa nos últimos 3 dias.
- Teto de verba total diária da conta `[DEFINIR]`.

### 3.7 Pré-requisitos para PAUSAR / REDUZIR
- Amostra mínima atingida (nunca pausar por 1–2 resultados).
- Não pausar o último anúncio ativo de um conjunto sem substituto; propor criativo novo.
- Antes de pausar, checar causa: entrega/limitação, aprendizado, rejeição, pixel/rastreamento, fadiga, público saturado.
- Preferir pausar **o anúncio ruim** a pausar conjunto bom (e o conjunto antes da campanha).

### 3.8 Nível de decisão (ABO / CBO)
- **ABO:** decidir verba no conjunto; pausa no anúncio/conjunto.
- **CBO:** não dá para controlar verba por conjunto; decidir pausando/ativando conjuntos ou anúncios e ajustando o orçamento da campanha.
- Criativo presente em várias estruturas: avaliar por ocorrência e no agregado.

### 3.9 Atraso de venda
Venda chega com atraso → CAC em 1d/3d é subestimado em receita. Usar **CPMQL** nas janelas curtas e **CAC** em 14d/30d; não pausar por CAC de 1d/3d.

### 3.10 Registro e rollback
- Log de cada decisão: item, padrão das 4 janelas, ação, % aplicado, data, data da reavaliação.
- Gatilho de rollback `[DEFINIR]`: se 72h depois de escalar o CPMQL piorar > X%, voltar ao orçamento anterior.

## 4. Decisões pendentes do gestor
1. Meta de **CPMQL** e de **CAC** (hoje `None` em `build.py`).
2. Limite de "muito fora" (proposta: +30%).
3. % de "agressivo" (escala e redução) e "leve".
4. Amostra mínima por janela (gasto e MQLs) e mínimo de vendas para usar CAC.
5. Regra do 1d (mínimo de gasto/dia, peso).
6. Teto de verba diária e cooldown.
