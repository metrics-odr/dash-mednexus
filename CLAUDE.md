# CLAUDE.md — Contexto do projeto (template)

> Este arquivo é lido automaticamente pelo Claude Code ao abrir o repositório.
> Ele carrega TODO o contexto necessário para continuar o trabalho sem depender
> de mensagens anteriores. Mantenha-o atualizado.

## ✅ Checklist de novo cliente — concluído (MedNexus)

Este template já foi configurado para a MedNexus (ver seções abaixo: fontes de
dados, MQL, cruzamento de vendas, imposto, convenções de campanha). Detalhes
de implementação ficam documentados inline em `build/build.py`/`build/app.js`.
Pendências conhecidas, fora do escopo desta configuração inicial:
- **Insights de Tráfego** (`build/GUIA-RELATORIOS.md`): contexto do funil já
  preenchido e Routine diária **criada e ativa** (`trig_01SzEeMq9byxK3vDYYUryZbD`,
  cron `59 2 * * *` UTC = 23h59 BRT — lê `relatorios_dados.json` + os 2 guias e
  escreve `relatorios.json` na `main`, sem API da Anthropic). O `relatorios.json`
  fica vazio até a 1ª execução com dados reais (o coletor `briefing.yml` roda
  23h50 BRT no runner do Actions, que alcança a planilha; o sandbox do agente
  não). Guia reforçado (ago/2026): Quadrante 4 agora exige **veredito por
  estrutura** (todas as campanhas/conjuntos/anúncios com gasto → Cortar/Otimizar/
  Observar/Manter/Escalar, justificado) + banco de tom.
- **Agendamentos/Reuniões Realizadas**: sem fonte de dados (lista do comercial)
  — aparecem como "-" até existir essa planilha.

---

## O que é

Dashboard de **Captura de Leads** — um app de BI estático (HTML/CSS/JS
puro + Chart.js via CDN) publicado no **GitHub Pages**, que cruza a lista de
**Leads** com o gerenciador de mídia paga e se atualiza sozinho a cada ~30 min
(build 100% na nuvem via GitHub Actions, disparado externamente pelo cron-job.org).

- **URL pública:** `https://metrics-odr.github.io/dash-mednexus/`
- **Somente leitura** das planilhas. Nunca escrever de volta.

## Fontes de dados (Google Sheets)

Spreadsheet ID: `1npTWHf_taXBhGlOT-WFtlt7CvX44sVbKf8WGs8nQhgE` ("MEDNEXUS | Planilha Central").

| Aba | gid | Colunas usadas |
|-----|-----|----------------|
| **Conversas** ("Leads MSG", fonte principal — webhook Umbler/WhatsApp) | `718101807` | `Data` · `Mensagem` · `Nome` · `Telefone` · `É médico?` · `Compra Detectada`/`Faturamento Detectado`/`Receita Detectada` (não usadas — build.py recalcula) · `Campanha` · `Conjunto` · `Anúncio` · `Especialidades` |
| **Leads** ("Leads LP", legado — popup/form antigo, só contada) | `179764332` | `Data` · `Nome` · `Email` · `Telefone` · `Médico?` · `Especialidade` · `utm_source`/`utm_campaign`/`utm_medium`/`utm_term`/`utm_content` · `fbc`/`fbp`/`user_agent`/`client_ip`/`external_id` · `MQL` · `Compra Detectada`/`Faturamento Detectado`/`Receita Detectada`/`Data Compra` |
| **Meta Ads** | `316997495` | `Day` · `Ad ID` · `Campaign Name` · `Ad Set Name` · `Ad Name` · `Amount Spent` · `Impressions` · `Link Clicks` · `Landing Page Views` · `Content Views` · `Adds to Cart` · `Subscriptions` · `Subscribe Conversion Value` |
| **New Subscriptions** (Compradores) | `510373601` | `Data` · `Nome` · `Email` · `Telefone` · `Produto` · `Oferta` · `Faturamento` · `Receita` · `Método de Pagamento` · `utm_cap-source` · `Campanha` · `Conjunto` · `Anúncio` · `UF` · `Cidade` · `Zip Code` · `Endereço` |

URL de export CSV: `https://docs.google.com/spreadsheets/d/<ID>/export?format=csv&gid=<GID>`

### Regra de Lead Qualificado (MQL)
Coluna **"É médico?"** (Conversas) / **"Médico?"** (Leads) == "Sim". Lógica em
`build.py` → `is_medico`. O gráfico "Leads por especialidade" (`app.js`,
`renderGeralCore`) colore verde/cinza pelo mesmo critério, usando a coluna
`Especialidades`/`Especialidade` como dimensão (sem faixa de faturamento —
este cliente não usa esse critério).

### Vendas & Faturamento (cruzamento com Compradores)
`build.py` → `build_sales_index()` lê a aba **New Subscriptions** e indexa por
**telefone** (normalizado, só dígitos) → lista de compras **não agregada**,
uma entrada por linha: `[{d, fat, receita}, ...]` (`d` = data real daquela
compra). Em `process()`, as linhas da **Conversas** são ordenadas pela **data
já parseada** (`parse_date`, não a string bruta da planilha — ordenar pela
string quebraria a ordem cronológica entre meses, ex. "01/09" viria antes de
"15/01") para achar a **1ª conversa** (mais antiga de fato) de cada telefone;
essa conversa define **apenas** camp/adset/ad da venda (o anúncio que trouxe
aquele contato) — nunca a data. Cada compra vira um registro próprio em
`DATA.sales[]` (`{d, camp, adset, ad, vendas:1, fat, receita}`) com a **data
real da compra**, nunca a data da conversa — isso evita empilhar num único dia
todo o histórico de compras de um telefone (bug corrigido: um cliente com 2
compras em datas diferentes não pode aparecer como "2 vendas" no dia da
primeira conversa). No navegador, `salesActive()` (`app.js`) filtra `sales[]`
pela mesma data ativa que `leadsActive()`/`metaActive()`, e os três arrays
(`fL`/`fM`/`fS`) se propagam juntos em `buildAgg`/`daily`/`totals`, acendendo
o funil (Vendas/Faturamento/CAC/ROAS/Ticket) e as tabelas Top/Piores anúncios
(que mostram **Receita** no lugar de TM).

**TODA venda entra na dash** (regra do cliente: "todas as vendas entram na
Visão Geral; só as atribuídas ao Meta entram na aba de mídia paga"). O
cruzamento Compradores × Conversas usa `canon_phone()` — **chave canônica** =
DDD + últimos 8 dígitos, robusta a **DDI "55"** presente/ausente e ao **9º
dígito** do celular (os telefones das duas abas vinham em formatos diferentes,
o que fazia ~75% das vendas não baterem e **sumirem** — bug corrigido). Quando
o telefone bate com uma conversa, a venda recebe camp/adset/ad daquela conversa
(atribuição do anúncio de origem). Quando **não** bate (compra por outro canal,
ou telefone divergente que a canonicalização não cobre), a venda **ainda conta
nos totais/Visão Geral**, porém como `(sem campanha)` / `src="org"` — some
apenas da quebra por campanha do Meta, nunca dos totais. `log_unmatched_sales()`
loga no build (stderr) quantas vendas ficaram sem anúncio de origem. **Não**
usa as colunas `Compra Detectada` / `Faturamento Detectado` já calculadas na
planilha (decisão do cliente: cruzar
do zero, mais robusto a erro de fórmula na planilha).

### Imposto da mídia paga
`TAX_FACTOR = 1.13806` em `build.py` (13,806%). O toggle "Imposto Meta" fica
**ativo por padrão** (`STATE.tax=true` em `app.js`) e aplica o fator em todo
o gasto/derivados (CPL, CPMQL, CAC etc.); desativar o toggle volta ao gasto
sem imposto.

### Convenções de campanha (do cliente)
Todas as campanhas usam o prefixo `MEDNEXUS` (`MAIN_PRODUCT_PREFIX`), sem
filtrar por sub-funil — o cliente pediu para manter TODAS as campanhas no
dashboard, mesmo as de sigla diferente. Duas siglas de etapa coexistem nos
nomes (`MEDNEXUS | <etapa> | <público> | <objetivo> | <estratégia> | <data> |
<teste>`): `E6-VEN` é o funil **ativo** hoje (WhatsApp direto); `E2-CAP` é
legado, fora de uso. Além dessas, há campanhas antigas fora do padrão
estruturado. A Conversas já traz `Campanha`/`Conjunto`/`Anúncio` prontos
(nomes idênticos ao `Campaign Name`/`Ad Set Name`/`Ad Name` do Meta Ads) —
`build.py` só copia esses valores, sem precisar de UTM nessa aba.

## Arquitetura / arquivos

```
build/build.py            # lê os 2 CSVs (read-only), emite REGISTROS BRUTOS (leads[]/meta[]/sales[]/ad_links); render() COSTURA os 4 arquivos abaixo
build/template.html       # esqueleto HTML. Placeholders __STYLES__, __APP_JS__, __DATA_JSON__, __BUILD_ID__, __GENERATED_BRT__
build/identidade-visual.css  # TODAS as cores (tema claro=padrão / escuro). Mexa AQUI p/ trocar só cor
build/estilos.css         # layout/componentes (sidebar, topbar, period-picker, funil, tabelas, gráficos, aba Relatório)
build/app.js              # lógica + renderização (KPIs, funil, tabelas, filtro cruzado, period-picker, heatmap, Relatório)
build/relatorios.json     # Insights de Tráfego por período (aba Relatório) — VERSIONADO; lido no build, sem API. Vazio no template.
build/relatorios_dados.json      # números brutos por período (insumo p/ a Routine escrever relatorios.json) — não lido pelo site. Vazio no template.
build/relatorio_lib.py           # datas/agregação compartilhadas (gerar_relatorios.py + coletar_dados_relatorio.py)
build/coletar_dados_relatorio.py # gera relatorios_dados.json (só números, sem texto) — roda no briefing.yml, 1x/dia
build/gerar_relatorios.py        # gera relatorios.json determinístico (sem IA) — fallback MANUAL, não roda mais sozinho
build/GUIA-RELATORIOS.md            # formato/estrutura dos Insights da aba Relatório (os 7 blocos) — contexto do funil preenchido
build/GUIA-INTERPRETACAO-METRICAS.md # regras de diagnóstico por métrica (High Ticket) — leitura obrigatória p/ redigir
build/GUIA-OTIMIZACAO.md          # método 14d·7d·3d·1d (pausa/reduz/escala) + regra de SEMPRE ler as métricas pela dashboard do cliente + links dos clientes
build/analisar_otimizacao.py       # aplica o método sobre relatorios_dados.json (por campanha/conjunto/anúncio, c/ vendas+CAC) — só leitura
.github/workflows/deploy.yml    # roda build.py e publica no Pages (workflow_dispatch + schedule + push)
.github/workflows/briefing.yml  # roda coletar_dados_relatorio.py e commita relatorios_dados.json na main (cron 1x/dia, 23h50 BRT)
dist/index.html           # saída gerada (gitignored; o Actions reconstrói)
GUIA-REPLICACAO.md        # como replicar este modelo para outros relatórios/clientes
SETUP-CRON.md             # valores exatos do cron-job.org (com marcadores a preencher)
```

### Aba Relatório
Terceira página (sidebar, entre a de mídia paga e o rodapé). **Espelha a Visão
Geral** (mesmo funil/KPIs/gráficos/tabela diária, via `renderGeralCore(REL_IDS)`)
e, abaixo, acrescenta 3 blocos novos + um painel de metas editável:
- **Metas & parâmetros (painel editável)** — no topo da aba: Meta CPMQL, Meta CAC, Volume
  mínimo amostral (MQLs), N dias p/ corte. Persiste em `localStorage['dm_metas']`, default de
  `build.py` (`META_CPMQL`/`META_CAC`=None → "não definida"; `VOLUME_MIN_AMOSTRAL`/`N_DIAS_CORTE`).
  Editar recolore **CPMQL/CAC** nas tabelas de anúncio (verde ≤ meta · amarelo até +30% ·
  vermelho acima) e ajusta o badge Em observação/Avaliável (usa o volume mínimo), **tudo ao vivo**
  (`METAS` + `renderRelAds()` em `app.js`, sem re-render dos gráficos).
- **Top Anúncios** e **Piores Anúncios** — 17 colunas + coluna **Status** (Anúncio · Status ·
  Campanha · Conjunto · Gasto · Impr · CPM · CTR · Leads · CPL · MQLs · Tx‑MQL · CPMQL · ConvMQL ·
  Vendas · CAC · Faturamento · ROAS · **Link**). Sem Agendamentos/Reuniões Realizadas (sem fonte
  neste cliente — ver "Lacunas de dados"). Anúncio, Status e Link ficam **sticky** (visíveis sem
  rolar). Ranking pelo **resultado mais profundo disponível** (Venda→MQL, já que este cliente não
  tem Reunião/Agendamento), amostra relevante primeiro; sem amostra → badge
  **"Em observação"** (nunca "vencedor"/"ruim" por 1 resultado ou por CTR/CPM/CPL isolados).
  Limiares em `build.py`: `SAMPLE_MIN_SPEND`, `SAMPLE_MIN_MQLS`, `TOP_ADS_N`. Scroll lateral
  **contido na tabela** (`.rel-adt` → `table-layout:auto`).
- **Insights de Tráfego** — texto por período redigido pelo **Claude** (linguagem de
  gestor de tráfego, profundo mas sem enrolação), lido de `build/relatorios.json`
  (sem API no build/navegador — o site só exibe o texto já pronto). Formato em **4
  quadrantes** por período: 1) Resumo executivo + **nota de saúde do funil (0–10)**
  + bloco pronto para copiar no WhatsApp; 2) Diagnóstico do funil (comparação com
  período anterior, gargalos, hipóteses); 3) Campanhas/estruturas/anúncios campeões
  (estrutura completa campanha→conjunto→anúncio, criativos em múltiplas estruturas
  analisados por ocorrência); 4) Ações priorizadas (Fazer hoje/Escalar/Manter/
  Observar/Otimizar/Cortar/Produzir/Evitar/Próxima revisão). Cada período compara
  com o período anterior **correto para aquela janela** (regra em
  `relatorio_lib.previous_period` — ex.: "mês" vs. mesmo intervalo de dias do mês
  anterior, "máximo" vs. metade antiga do histórico, nunca período inventado).
  Chaves de período fixas (`hoje/ontem/3d/7d/14d/30d/mes/mespass/todo`), tags
  `Escalar/Otimizar/Cortar/Observar`. Toda a aritmética (totais, variações %/pp,
  nota de saúde, ranking, formatação do bloco WhatsApp) é pré-calculada em
  `build/relatorios_dados.json` — a Routine só interpreta, nunca recalcula (economia
  de tokens). Regras completas em `build/GUIA-RELATORIOS.md` (formato/schema) +
  `build/GUIA-INTERPRETACAO-METRICAS.md` (diagnóstico por métrica + ABO/CBO + unidade
  de análise do anúncio). Ver "Briefing automático do gestor" abaixo. `app.js` ainda
  reconhece o formato antigo (`{"html": "…"}`) como fallback até a próxima geração real.

### Briefing automático do gestor (Routine do Claude, sem chamada à API Anthropic)
`build/relatorios.json` é escrito 1×/dia às **23:59 BRT** por uma **Routine do
Claude** (Claude Code Remote — mesma infraestrutura de sessão/agente deste
repo, agendada; não é uma chamada paga à API Anthropic). Fluxo em 2 etapas,
porque o ambiente da Routine não alcança `docs.google.com` (só o runner do
GitHub Actions alcança — ver item 4 de "Publicação" abaixo):
1. `build/coletar_dados_relatorio.py` (GitHub Actions, `.github/workflows/briefing.yml`,
   1×/dia 23h50 BRT) agrega **só números** (totais, comparativos 7/14/30d + período
   anterior, quebra por campanha/conjunto/anúncio com série diária) em
   `build/relatorios_dados.json` e commita na `main`.
2. A Routine do Claude (23h59 BRT) lê esse JSON + `build/GUIA-RELATORIOS.md` +
   `build/GUIA-INTERPRETACAO-METRICAS.md`, redige `build/relatorios.json` (os 7
   blocos, aplicando diagnóstico probabilístico — nunca métrica isolada) e faz
   commit/push direto na `main`, disparando o `deploy.yml` (reage a `build/**`)
   e republicando o dashboard. **Precisa ser recriada por cliente**
   (`create_trigger` apontando para o repo novo) — não vem pronta neste template.

`build/gerar_relatorios.py` (gerador determinístico mais raso, sem IA) continua
no repo só como **fallback manual** — não roda mais automaticamente; rode-o à
mão se a Routine falhar num dia. Limitação conhecida (herdada por ambos os
scripts): usam `META_CPMQL`/`META_CAC`/`VOLUME_MIN_AMOSTRAL`/`N_DIAS_CORTE` de
`build.py` (defaults), não o que o gestor editou no painel da aba Relatório
(fica em `localStorage` do navegador — o build server-side não enxerga);
ajuste os defaults em `build.py` se quiser metas fixas refletidas no texto.

Funil completo (venda 1:1 por reunião, se for o caso do cliente): `Impressões → Cliques → Leads →
MQLs → Agendamentos → Reuniões Realizadas → Vendas → Faturamento`. Enquanto só houver mídia
paga × Leads, o funil vai até MQL; Agendamentos/Reuniões Realizadas/Vendas/Fat aparecem "-" até
chegar a lista do comercial — quando os campos `agendamentos`/`reunioes`/`vendas`/`fat` forem
somados em `buildAgg/daily/totals`, `salesOf()` acende tudo sozinho.

### Link do criativo (aba de mídia paga)
`build.py` lê uma coluna opcional de permalink do criativo na aba de mídia →
mapa `ad_links` (anúncio → 1 permalink). Usado no "Link" das tabelas Top/Piores
(abre em nova aba). Sem a coluna, o link vira "—".

> **Layout modular:** o front-end é separado em `identidade-visual.css` + `estilos.css`
> + `app.js`, costurados por `render()` nos placeholders `__STYLES__`/`__APP_JS__`.
> Página 1 usa **funil vertical de leads** (Gasto → Impressões → Cliques → Leads →
> MQLs → Vendas → Receita/Faturamento) + KPIs secundários. Cards de Gasto, Receita e
> Faturamento têm destaque visual (`hl-gasto`/`hl-fat`, fundo colorido + valor maior);
> Receita vem antes de Faturamento e traz Ticket/ROAS calculados sobre a receita.
> Topbar tem **seletor de período em calendário** (period-picker, default **"Este
> mês"**). **Heatmap** das tabelas diárias = cor FIXA por
> métrica (só opacidade varia): **Gasto=vermelho · Leads=azul · MQLs=ciano ·
> Vendas=verde** (`--heat-gasto/leads/mqls/vendas`), aplicado só nessas colunas.

O `build.py` **não agrega**: exporta as linhas cruas e TODA a lógica (filtros de
data, filtro cruzado, KPIs, tabelas, gráficos, heatmap, imposto) roda no navegador.
Isso permite interatividade total sem servidor.

## Rodar/testar local

```bash
python build/build.py --leads-file leads.csv --meta-file meta.csv --out dist/index.html
# (o sandbox do agente NÃO alcança docs.google.com; use CSVs locais para testar.
#  O runner do GitHub Actions tem internet e busca os CSVs ao vivo.)
```
Para conferir o visual sem depender do CDN: baixe `chart.js@4.4.1` do npm, troque a
`<script src=...>` por um caminho local e rode um screenshot com Chromium headless.

## Especificação funcional (resumo)

Três **páginas separadas** (sidebar, sem rolar entre elas):
1. **Visão Geral de Leads** — **funil vertical** (Gasto → Impressões → Cliques → Leads →
   MQLs → Vendas/Faturamento = "-", com CPM/CTR/CPC/CPL/ConvForm/Tx‑MQL/CPMQL inline) +
   **KPIs secundários**; gráfico combinado diário colado à **tabela diária com
   heatmap (todos os leads)**; barras por origem/faixa/plataforma/profissão.
2. **Captura mídia paga** — funil em etapas; combinado diário; barras por utm_content;
   **tabela diária com heatmap (só mídia paga)**; **3 tabelas hierárquicas** Campanha →
   Conjunto → Anúncio, cada uma com **gráfico de linha colado embaixo**.
3. **Relatório** — espelha a Visão Geral e acrescenta **painel de Metas editável** +
   **Top Anúncios · Piores Anúncios** (17 colunas + Status, com link do criativo) +
   **Insights de Tráfego** (texto de `relatorios.json`, foco em ação). Ver seção
   "Aba Relatório" acima e `build/GUIA-RELATORIOS.md`.

**Ordem das colunas nas tabelas de heatmap/hierarquia:**
`Data · Dia · Gasto · CPM · CTR · ConvForm(=Leads/Cliques) · Leads · CPL · Tx‑MQL · MQLs · CPMQL ·
ConvMQL · Vendas · CAC · Fat. · Receita · ROAS` (nas hierárquicas a 1ª coluna é a dimensão em vez de
Data/Dia). Nas tabelas diárias (heatmap, `DAILY_COLS`) entram também **Checkouts** e **VisCHK**
(`Checkouts/Page Views`) logo após CPMQL e antes de ConvMQL — vêm da coluna **"Adds to Cart"**
da aba **Meta Ads** (usada como proxy de Checkout: o cliente não tem o evento "Initiate Checkout"
configurado no pixel; aliases em `build.py`: `adds to cart`/`add to cart`, com fallback para
`initiate checkout`/`checkouts iniciados`/`checkouts` caso um dia venha a existir). Sem nenhuma
dessas colunas na planilha, ambas ficam "-". Não entram nas tabelas hierárquicas
Campanha/Conjunto/Anúncio.

**Tabelas hierárquicas = UMA `<table>` só** (`renderTable`, `band:'l'` → colunas dim+Gasto
`position:sticky` com `left` acumulado, fundo opaco; heat vira `background-image` gradiente). Um único
scroller (`.tbl-wrap`) ⇒ linhas nunca desalinham (o antigo `renderSplitTable`, 3 tabelas com scroll
sincronizado por JS, foi removido — NÃO recriar). `renderTable` guarda/restaura `scrollLeft/Top` do
`.tbl-wrap` ao reordenar/re-renderizar. Métricas centralizadas e com largura compacta
(`compactWidth`); nome da dimensão NUNCA quebra linha (largura = nome inteiro; colunas travadas só enquanto couberem em 70% da largura visível).
Larguras salvas ficam em `localStorage['dm_colw2']`.

**Regras obrigatórias das tabelas** (ver `GUIA-REPLICACAO.md`): cabeçalho sticky;
ordenação tri‑state (asc→desc→reset); colunas redimensionáveis (persist localStorage);
linha "Total Geral" fixa; dimensão nunca truncada (400/250/600px, wrap, ≥11px);
seleção com toggle + **Ctrl multi (Set/OR)**; **filtro cruzado bidirecional** com
âncora Anúncio>Conjunto>Campanha, reconstruindo tudo da fonte filtrada; tabela diária
com **último dia no topo**. **Heatmap de cor fixa por métrica** (só a opacidade varia,
maior valor = mais vibrante), aplicado em **Gasto (vermelho) · Leads (azul) · MQLs (ciano) ·
Vendas (verde) · ROAS (amarelo)** — cores em `--heat-gasto/leads/mqls/vendas/roas`. As demais
colunas ficam sem heatmap. Linha "Total Geral" da tabela diária soma Vendas/CAC/Fat./Receita/
ROAS (via `totals()`/`salesOf()`, não um objeto parcial) — mesma lógica das tabelas hierárquicas.

## Lacunas de dados (comuns até o cliente enviar mais fontes)
- **Vendas, Faturamento, ROAS, CAC** → precisam de uma aba de compradores (`GID_SALES`
  em `build.py`, ainda não usado), com utm_source/produto.
- **Page Views, CR, CPV, ConvLP** → precisam de uma fonte de page views.
- Enquanto não vierem, essas métricas aparecem como "-".

## Publicação — como resolver os problemas conhecidos

1. **Push:** se a integração GitHub da sessão for somente‑leitura (`git push` e as
   MCP tools derem 403 "Resource not accessible by integration"), o caminho que
   funciona é `git push` direto para `github.com` usando o **PAT do usuário** (o
   proxy permite o túnel git bruto; a API REST do Actions/Pages costuma ser
   bloqueada). Nunca gravar o token no `.git/config` (usar URL efêmera
   `https://x-access-token:<TOKEN>@github.com/...`).
2. **cron-job.org só funciona na `main`:** `workflow_dispatch` só existe quando o
   workflow está na branch padrão. Levar `build/` + `.github/workflows/deploy.yml` para
   a `main` para ativar.
3. **Pages liga sozinho:** `actions/configure-pages@v5` com `enablement: true`
   habilita o Pages na 1ª execução (precisa `permissions: pages: write, id-token: write`).
4. **Proxy do sandbox:** o ambiente do agente costuma NÃO alcançar `docs.google.com`,
   `*.github.io` nem a API REST de Actions/Pages — mas o runner do GitHub Actions
   alcança tudo. Testar dados via CSV local; confiar no Actions para o resto.
5. **Token exposto:** se um token/PAT foi colado no chat, avisar para **revogar e
   gerar um novo** (fine‑grained, só Actions: read/write neste repo).

## Branch / git
- Desenvolvimento em `claude/mednexus-paid-traffic-dashboard-rszgef`; manter sincronizada com `main`.
- **Autorização permanente do usuário:** toda mudança pronta e validada vai direto
  para a `main` (publica a dash) — não precisa perguntar antes de levar para a `main`.
