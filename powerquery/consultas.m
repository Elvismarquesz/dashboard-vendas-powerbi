// ===== Parâmetro: caminho da pasta /data =====
// Home > Gerenciar Parâmetros > Novo. Nome: CaminhoDados | Tipo: Texto
// Exemplo: C:\Projetos\powerbi-vendas-dashboard\data\

// ===== fato_vendas =====
let
    Fonte = Csv.Document(File.Contents(CaminhoDados & "fato_vendas.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cab = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cab, {
        {"id_venda", Int64.Type}, {"data", type date}, {"id_cliente", Int64.Type}, {"id_produto", Int64.Type},
        {"quantidade", Int64.Type}, {"preco_unitario", type number}, {"custo_unitario", type number},
        {"desconto", Percentage.Type}, {"canal", type text}, {"vendedor", type text}}, "en-US"),
    Receita = Table.AddColumn(Tipos, "receita_linha", each [quantidade] * [preco_unitario] * (1 - [desconto]), type number)
in
    Receita

// ===== dim_produto =====
let
    Fonte = Csv.Document(File.Contents(CaminhoDados & "dim_produto.csv"), [Delimiter=",", Encoding=65001]),
    Cab = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cab, {{"id_produto", Int64.Type}, {"preco", type number}, {"custo", type number}}, "en-US")
in
    Tipos

// ===== dim_cliente =====
let
    Fonte = Csv.Document(File.Contents(CaminhoDados & "dim_cliente.csv"), [Delimiter=",", Encoding=65001]),
    Cab = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cab, {{"id_cliente", Int64.Type}})
in
    Tipos

// ===== dim_calendario (opcional: pode usar a versão DAX) =====
let
    Inicio = #date(2024,1,1), Fim = #date(2025,12,31),
    Datas = List.Dates(Inicio, Duration.Days(Fim - Inicio) + 1, #duration(1,0,0,0)),
    Tabela = Table.FromList(Datas, Splitter.SplitByNothing(), {"data"}, null, ExtraValues.Error),
    Tipo = Table.TransformColumnTypes(Tabela, {{"data", type date}}),
    Ano = Table.AddColumn(Tipo, "ano", each Date.Year([data]), Int64.Type),
    Mes = Table.AddColumn(Ano, "mes_num", each Date.Month([data]), Int64.Type),
    MesNome = Table.AddColumn(Mes, "mes", each Text.Start(Date.MonthName([data], "pt-BR"), 3), type text),
    Trim = Table.AddColumn(MesNome, "trimestre", each "T" & Text.From(Date.QuarterOfYear([data])), type text),
    Dia = Table.AddColumn(Trim, "dia_semana", each Date.DayOfWeekName([data], "pt-BR"), type text),
    AnoMes = Table.AddColumn(Dia, "ano_mes", each Date.ToText([data], "yyyy-MM"), type text)
in
    AnoMes
