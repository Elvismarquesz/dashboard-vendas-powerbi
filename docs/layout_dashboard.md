# Guia de Layout — Dashboard (16:9, 1280×720)

**Tema:** importe `theme/tema_preto_verde.json` (Exibição → Temas → Procurar temas).
Fundo `#0A0A0A` · cards `#141414` · verde primário `#00E676` · apoio: ciano `#22D3EE`, âmbar `#FBBF24`, roxo `#A78BFA`, vermelho `#F87171`.

## Página 1 — Visão Executiva
| Área | Visual | Campos |
|---|---|---|
| Topo | 4 Cartões KPI | Receita · Lucro · Margem % · Ticket Médio (subtítulo = `Seta YoY`, cor = `Cor Crescimento`) |
| Topo dir. | Segmentação (botões) | `dim_calendario[ano]` |
| Centro esq. | Gráfico de área | Eixo `mes` · Valores `Receita`, `Receita LY` |
| Centro dir. | Rosca | Legenda `regiao` · Valores `Receita` |
| Base esq. | Barras empilhadas | Eixo `categoria` · Valores `Receita` / Legenda `canal` |
| Base dir. | Medidor | `Atingimento Meta %` |

## Página 2 — Produtos
Pareto (colunas + linha `Receita Acumulada % (Pareto)`), Top 10 produtos (barras), Matriz categoria × produto com formatação condicional (barras de dados verdes), Dispersão Margem % × Receita (tamanho = Unidades).

## Página 3 — Clientes & Regiões
Mapa de formas/preenchido por `estado`, Treemap por `segmento`, Tabela Top 15 clientes, Cartão `Clientes Ativos`.

## Página 4 — Detalhes (drill-through)
Tabela com `id_venda`, `data`, `cliente`, `produto`, `quantidade`, `desconto`, `Receita`, `Lucro`. Botão de voltar.

## Interações
Navegador de páginas (botões), favoritos "Visão Geral / Foco Margem", dicas de ferramenta personalizadas, sincronização de segmentações entre páginas.
