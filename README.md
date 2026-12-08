# 📊 Dashboard de Vendas — Power BI (Preto & Verde)

Projeto de análise de vendas de e-commerce/varejo com modelo estrela, medidas DAX avançadas (YoY, YTD, média móvel, Pareto, ranking, metas) e tema customizado **preto + verde neon**.

> 🔗 **Prévia interativa:** `docs/dashboard_preview.html` (ative o GitHub Pages para publicar)
> 🖼️ Adicione seus prints em `docs/img/` depois de montar o `.pbix`.

> ✅ **Projeto pronto para abrir:** `Dashboard_Vendas.pbip` — veja [`ABRIR_PRIMEIRO.md`](ABRIR_PRIMEIRO.md).

## 🧱 Stack
Power BI Desktop · DAX · Power Query (M) · Python (geração de dados)

## 📁 Estrutura
```
├── Dashboard_Vendas.pbip        projeto pronto (abrir no Power BI Desktop)
├── Dashboard_Vendas.SemanticModel/  modelo TMDL (tabelas, relacionamentos, medidas)
├── Dashboard_Vendas.Report/     relatório PBIR (3 páginas + tema)
├── data/          fato_vendas.csv · dim_produto.csv · dim_cliente.csv  (~8,9 mil vendas, 2024–2025)
├── theme/         tema_preto_verde.json
├── dax/           medidas.dax
├── powerquery/    consultas.m
├── docs/          layout_dashboard.md · dashboard_preview.html
└── scripts/       gerar_dados.py
```

## 🗺️ Modelo de dados (esquema estrela)
```
dim_calendario ─┐
dim_produto ────┼──► fato_vendas
dim_cliente ────┘
```
Relacionamentos 1:N, filtro único: `dim_calendario[data]`→`fato_vendas[data]`, `id_produto`, `id_cliente`.
Marque `dim_calendario` como **tabela de datas**.

## 🚀 Como montar (≈10 min)
1. Abra o Power BI Desktop → **Obter dados → Consulta em branco → Editor avançado** e cole cada bloco de `powerquery/consultas.m` (crie o parâmetro `CaminhoDados` com o caminho da pasta `data/`).
2. Crie a tabela `_Medidas` (Inserir dados) e cole as medidas de `dax/medidas.dax`. Crie também o parâmetro What-if **Meta Crescimento** (0–50%).
3. **Exibição → Temas → Procurar temas** → `theme/tema_preto_verde.json`.
4. Monte as 4 páginas seguindo `docs/layout_dashboard.md`.
5. Salve como `Dashboard_Vendas.pbix`, tire prints e coloque em `docs/img/`.

## 🎨 Paleta
| Uso | Cor |
|---|---|
| Fundo | `#0A0A0A` |
| Cards | `#141414` |
| Primária | `#00E676` |
| Apoio | `#22D3EE` `#FBBF24` `#A78BFA` `#F87171` |

## 📈 Insights esperados
- Crescimento de receita ~28% de 2024 para 2025
- Sazonalidade forte em Nov/Dez (Black Friday e Natal)
- Moda e Esporte com maior margem; Informática lidera em receita (~41%)
- Sudeste concentra ~45% das vendas

## 🔁 Regenerar dados
```bash
python scripts/gerar_dados.py
```
*Dados 100% sintéticos, para fins de portfólio.*
