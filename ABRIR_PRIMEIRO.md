# ▶️ Como abrir o projeto pronto (Dashboard_Vendas.pbip)

Esta pasta contém um **Projeto do Power BI (.pbip)** completo: modelo de dados (4 tabelas + 3 relacionamentos),
28 medidas DAX, tema preto/verde e 3 páginas de relatório. Os dados estão **embutidos** no modelo — não precisa
configurar caminho de arquivo.

## Passo a passo
1. Instale/atualize o **Power BI Desktop** (versão mais recente).
2. Ative os recursos de projeto (só na primeira vez):
   *Arquivo > Opções e configurações > Opções > Recursos em versão prévia*, marque:
   - **Armazenar o modelo semântico usando o formato TMDL**
   - **Armazenar relatórios usando o formato de metadados avançado (PBIR)**
   Reinicie o Power BI Desktop.
3. Dê duplo clique em **`Dashboard_Vendas.pbip`** (ou *Arquivo > Abrir relatório*).
4. Na guia **Página Inicial**, clique em **Atualizar**. Isso carrega os dados embutidos (~9 mil linhas).
5. Converta para `.pbix` se quiser: *Arquivo > Salvar como > .pbix*.

## Páginas
| Página | Conteúdo |
|---|---|
| Visão Executiva | filtro de ano, 5 cartões (Receita, Lucro, Margem, Ticket, YoY), área mensal vs ano anterior, rosca por região, categoria, canal, meta |
| Produtos | receita por produto, margem por categoria, ranking em tabela |
| Clientes e Regiões | estado, segmento, clientes ativos, pedidos, tabela de clientes |

## Se algo não abrir
- **Erro ao abrir o relatório:** abra pela guia *Exibição de modelo*; as medidas e relacionamentos ficam no modelo. Recrie visuais usando `docs/layout_dashboard.md`.
- **Visual com ícone de erro:** clique nele e reatribua os campos (o tema e as medidas continuam valendo).
- **Medidas faltando:** cole `dax/medidas_dax_query_view.dax` na *Exibição de consulta DAX*.

> ⚠️ Este projeto foi gerado por script (`scripts/gerar_pbip.py`) seguindo a documentação oficial do formato PBIP/TMDL/PBIR,
> mas não foi aberto no Power BI Desktop durante a geração. Se algum ajuste for necessário, a pasta é editável como texto
> e o gerador pode ser reexecutado: `python scripts/gerar_pbip.py`.
