# Restaurar o projeto em ~5 minutos
1. **Dados:** Obter dados > Consulta em branco > Editor avançado. Cole cada bloco de `powerquery/consultas.m`
   (crie antes o parâmetro `CaminhoDados` com o caminho da pasta `data\`, terminando em `\`). Inclui a `dim_calendario`.
2. **Modelo:** Exibição de modelo. Relacione `dim_calendario[data]`->`fato_vendas[data]`, `dim_produto[id_produto]`->`fato_vendas[id_produto]`,
   `dim_cliente[id_cliente]`->`fato_vendas[id_cliente]`. Marque `dim_calendario` como tabela de datas.
3. **Medidas:** Exibição de consulta DAX > cole `dax/medidas_dax_query_view.dax` > "Atualizar modelo: adicionar novas medidas".
4. **Tema:** Exibição > Temas > Procurar temas > `theme/tema_preto_verde.json`.
5. **Layout:** siga `docs/layout_dashboard.md`.

## Para nunca mais perder o trabalho
- Arquivo > Salvar como **Projeto do Power BI (.pbip)**: salva o modelo em texto (TMDL), versionável no Git.
- Ative Arquivo > Opções > Recuperação automática, e salve com Ctrl+S a cada etapa.
