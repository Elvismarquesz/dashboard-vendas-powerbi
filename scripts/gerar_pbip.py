"""Gera o Projeto do Power BI (.pbip: TMDL + PBIR) com dados embutidos, medidas, 3 páginas e tema preto/verde."""
import base64, json, random, shutil, zlib, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "Dashboard_Vendas"
SM = ROOT / f"{NAME}.SemanticModel"
RP = ROOT / f"{NAME}.Report"
T = "\t"
rnd = random.Random(7)
hexid = lambda: "%020x" % rnd.getrandbits(80)

for p in (SM, RP):
    if p.exists():
        shutil.rmtree(p)

def w(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")

def wj(path: Path, obj):
    w(path, json.dumps(obj, ensure_ascii=False, indent=2))

def b64csv(name):
    raw = (ROOT / "data" / f"{name}.csv").read_bytes()
    c = zlib.compressobj(9, zlib.DEFLATED, -15)  # raw deflate = Compression.Deflate do Power Query
    return base64.b64encode(c.compress(raw) + c.flush()).decode()

def q(n):  # nome TMDL
    return n if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n) else f"'{n}'"

# ----------------------------------------------------------------- MODELO
TABLES = {
 "fato_vendas": [("id_venda","int64","Int64.Type",None),("data","dateTime","type date","dd/mm/yyyy"),("id_cliente","int64","Int64.Type",None),
   ("id_produto","int64","Int64.Type",None),("quantidade","int64","Int64.Type","#,##0"),("preco_unitario","double","type number",'"R$" #,##0.00'),
   ("custo_unitario","double","type number",'"R$" #,##0.00'),("desconto","double","type number","0%"),("canal","string","type text",None),("vendedor","string","type text",None)],
 "dim_produto": [("id_produto","int64","Int64.Type",None),("produto","string","type text",None),("categoria","string","type text",None),
   ("preco","double","type number",'"R$" #,##0.00'),("custo","double","type number",'"R$" #,##0.00')],
 "dim_cliente": [("id_cliente","int64","Int64.Type",None),("cliente","string","type text",None),("segmento","string","type text",None),
   ("regiao","string","type text",None),("estado","string","type text",None)],
}
KEYS = {"id_venda","id_cliente","id_produto"}
R = '"R$" #,##0'
MEAS = [  # (nome, dax, formato, pasta)
 ("Receita","SUMX(fato_vendas, fato_vendas[quantidade] * fato_vendas[preco_unitario] * (1 - fato_vendas[desconto]))",R,"1. Base"),
 ("Custo","SUMX(fato_vendas, fato_vendas[quantidade] * fato_vendas[custo_unitario])",R,"1. Base"),
 ("Lucro","[Receita] - [Custo]",R,"1. Base"),
 ("Margem %","DIVIDE([Lucro], [Receita])","0.0%","1. Base"),
 ("Pedidos","DISTINCTCOUNT(fato_vendas[id_venda])","#,##0","1. Base"),
 ("Unidades","SUM(fato_vendas[quantidade])","#,##0","1. Base"),
 ("Clientes Ativos","DISTINCTCOUNT(fato_vendas[id_cliente])","#,##0","1. Base"),
 ("Ticket Médio","DIVIDE([Receita], [Pedidos])",'"R$" #,##0.00',"1. Base"),
 ("Desconto Médio %","AVERAGE(fato_vendas[desconto])","0.0%","1. Base"),
 ("Receita LY","CALCULATE([Receita], SAMEPERIODLASTYEAR(dim_calendario[data]))",R,"2. Tempo"),
 ("Crescimento YoY %","IF(HASONEVALUE(dim_calendario[ano]), DIVIDE([Receita] - [Receita LY], [Receita LY]), BLANK())","0.0%","2. Tempo"),
 ("Receita YTD","TOTALYTD([Receita], dim_calendario[data])",R,"2. Tempo"),
 ("Receita MM3","AVERAGEX(DATESINPERIOD(dim_calendario[data], MAX(dim_calendario[data]), -3, MONTH), [Receita])",R,"2. Tempo"),
 ("Receita Mês Anterior","CALCULATE([Receita], PREVIOUSMONTH(dim_calendario[data]))",R,"2. Tempo"),
 ("Crescimento MoM %","DIVIDE([Receita] - [Receita Mês Anterior], [Receita Mês Anterior])","0.0%","2. Tempo"),
 ("% do Total","DIVIDE([Receita], CALCULATE([Receita], ALLSELECTED()))","0.0%","3. Análise"),
 ("Ranking Produto","RANKX(ALLSELECTED(dim_produto[produto]), [Receita], , DESC, DENSE)","#,##0","3. Análise"),
 ("Receita Top 5 Produtos","CALCULATE([Receita], TOPN(5, ALLSELECTED(dim_produto[produto]), [Receita], DESC))",R,"3. Análise"),
 ("Receita Acumulada % (Pareto)",
  "VAR _atual = [Receita]\nVAR _acum = CALCULATE([Receita], FILTER(ALLSELECTED(dim_produto[produto]), [Receita] >= _atual))\nRETURN DIVIDE(_acum, CALCULATE([Receita], ALLSELECTED(dim_produto[produto])))","0.0%","3. Análise"),
 ("Meta Receita","[Receita LY] * 1.10",R,"4. Meta"),
 ("Atingimento Meta %","DIVIDE([Receita], [Meta Receita])","0.0%","4. Meta"),
 ("Cor Crescimento",'IF([Crescimento YoY %] >= 0, "#00E676", "#F87171")',None,"5. UX"),
 ("Seta YoY",'IF([Crescimento YoY %] >= 0, "▲ ", "▼ ") & FORMAT(ABS([Crescimento YoY %]), "0.0%")',None,"5. UX"),
 ("Título Dinâmico",'"Receita — " & SELECTEDVALUE(dim_calendario[ano], "Todos os anos")',None,"5. UX"),
 ("Última Atualização",'"Atualizado em " & FORMAT(MAX(fato_vendas[data]), "dd/mm/yyyy")',None,"5. UX"),
]

def col_tmdl(name, dt, fmt, extra=""):
    s = f"{T}column {q(name)}\n{T*2}dataType: {dt}\n"
    if fmt: s += f"{T*2}formatString: {fmt}\n"
    s += f"{T*2}sourceColumn: {name}\n{T*2}summarizeBy: none\n{extra}\n"
    return s

def type_list(cols):
    return ", ".join('{"%s", %s}' % (n, mt) for n, _, mt, _ in cols)

def import_m(name, cols):
    return (f"let\n{T}Fonte = Csv.Document(Binary.Decompress(Binary.FromText(\"{b64csv(name)}\", BinaryEncoding.Base64), Compression.Deflate), "
            f"[Delimiter=\",\", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n"
            f"{T}Cab = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),\n"
            f"{T}Tipos = Table.TransformColumnTypes(Cab, {{{type_list(cols)}}}, \"en-US\")\nin\n{T}Tipos")

def partition(name, m):
    body = "\n".join(T*3 + l for l in m.split("\n"))
    return f"{T}partition {q(name)} = m\n{T*2}mode: import\n{T*2}source =\n{body}\n"

tables_out = {}
for tname, cols in TABLES.items():
    s = f"table {tname}\n\n"
    if tname == "fato_vendas":
        for n, dax, fmt, folder in MEAS:
            lines = dax.split("\n")
            if len(lines) == 1:
                s += f"{T}measure {q(n)} = {dax}\n"
            else:
                s += f"{T}measure {q(n)} =\n" + "\n".join(T*3 + l for l in lines) + "\n"
            if fmt: s += f"{T*2}formatString: {fmt}\n"
            s += f"{T*2}displayFolder: {folder}\n\n"
    for n, dt, mt, fmt in cols:
        s += col_tmdl(n, dt, fmt, f"{T*2}isHidden\n" if (tname == "fato_vendas" and n in KEYS) else "")
    s += partition(tname, import_m(tname, cols))
    tables_out[tname] = s

# calendário (Power Query)
cal_cols = [("data","dateTime",None,"dd/mm/yyyy",""),("ano","int64",None,"0","") ,("mes_num","int64",None,"0",""),("mes","string",None,None,"mes_num"),
            ("trimestre","string",None,None,""),("dia_semana_num","int64",None,"0",""),("dia_semana","string",None,None,"dia_semana_num"),("ano_mes","string",None,None,"")]
cal_m = ("let\n"
 f"{T}Datas = List.Dates(#date(2024,1,1), Duration.Days(#date(2025,12,31) - #date(2024,1,1)) + 1, #duration(1,0,0,0)),\n"
 f"{T}Tabela = Table.FromList(Datas, Splitter.SplitByNothing(), {{\"data\"}}, null, ExtraValues.Error),\n"
 f"{T}Tipo = Table.TransformColumnTypes(Tabela, {{{{\"data\", type date}}}}),\n"
 f"{T}Ano = Table.AddColumn(Tipo, \"ano\", each Date.Year([data]), Int64.Type),\n"
 f"{T}MesNum = Table.AddColumn(Ano, \"mes_num\", each Date.Month([data]), Int64.Type),\n"
 f"{T}Mes = Table.AddColumn(MesNum, \"mes\", each Text.Proper(Text.Start(Date.MonthName([data], \"pt-BR\"), 3)), type text),\n"
 f"{T}Tri = Table.AddColumn(Mes, \"trimestre\", each \"T\" & Text.From(Date.QuarterOfYear([data])), type text),\n"
 f"{T}DiaNum = Table.AddColumn(Tri, \"dia_semana_num\", each Date.DayOfWeek([data], Day.Monday) + 1, Int64.Type),\n"
 f"{T}Dia = Table.AddColumn(DiaNum, \"dia_semana\", each Text.Proper(Text.Start(Date.DayOfWeekName([data], \"pt-BR\"), 3)), type text),\n"
 f"{T}AnoMes = Table.AddColumn(Dia, \"ano_mes\", each Date.ToText([data], \"yyyy-MM\"), type text)\nin\n{T}AnoMes")
s = f"table dim_calendario\n{T}dataCategory: Time\n\n"
for n, dt, _, fmt, sortby in cal_cols:
    s += f"{T}column {q(n)}\n{T*2}dataType: {dt}\n"
    if n == "data": s += f"{T*2}isKey\n"
    if fmt: s += f"{T*2}formatString: {fmt}\n"
    s += f"{T*2}sourceColumn: {n}\n{T*2}summarizeBy: none\n"
    if sortby: s += f"{T*2}sortByColumn: {sortby}\n"
    s += "\n"
s += partition("dim_calendario", cal_m)
tables_out["dim_calendario"] = s

for n, txt in tables_out.items():
    w(SM / "definition" / "tables" / f"{n}.tmdl", txt)

w(SM / "definition" / "database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
w(SM / "definition" / "model.tmdl",
  "model Model\n\tculture: pt-BR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\tsourceQueryCulture: pt-BR\n\n"
  + "".join(f"ref table {t}\n" for t in ["fato_vendas","dim_produto","dim_cliente","dim_calendario"]))
rels = [("fato_vendas.data","dim_calendario.data"),("fato_vendas.id_produto","dim_produto.id_produto"),("fato_vendas.id_cliente","dim_cliente.id_cliente")]
w(SM / "definition" / "relationships.tmdl", "\n".join(
    f"relationship {'%08x-0000-4000-8000-%012x' % (rnd.getrandbits(32), rnd.getrandbits(48))}\n{T}fromColumn: {a}\n{T}toColumn: {b}\n" for a, b in rels))
wj(SM / "definition.pbism", {"$schema":"https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json","version":"4.0","settings":{}})

# ----------------------------------------------------------------- RELATÓRIO
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
solid = lambda h: {"solid": {"color": lit(f"'{h}'")}}
G, CY, AM, PU, RD, TX, MU, CARD, BD, BG = "#00E676","#22D3EE","#FBBF24","#A78BFA","#F87171","#F2F2F2","#B8B8B8","#141414","#1F2A24","#0A0A0A"

def col(e, p): return {"Column": {"Expression": {"SourceRef": {"Entity": e}}, "Property": p}}
def mea(e, p): return {"Measure": {"Expression": {"SourceRef": {"Entity": e}}, "Property": p}}
def proj(kind, e, p, active=None):
    d = {"field": (col if kind == "c" else mea)(e, p), "queryRef": f"{e}.{p}", "nativeQueryRef": p}
    if active is not None: d["active"] = active
    return d
F = "fato_vendas"
def M(p): return proj("m", F, p)

def container(title=None, bg=True):
    o = {}
    if bg:
        o["background"] = [{"properties": {"show": lit("true"), "color": solid(CARD), "transparency": lit("0D")}}]
        o["border"] = [{"properties": {"show": lit("true"), "color": solid(BD), "radius": lit("10D")}}]
    if title:
        o["title"] = [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontColor": solid(TX), "fontSize": lit("12D")}}]
    else:
        o["title"] = [{"properties": {"show": lit("false")}}]
    return o

axis = {"categoryAxis": [{"properties": {"labelColor": solid(MU), "showAxisTitle": lit("false")}}],
        "valueAxis": [{"properties": {"labelColor": solid(MU), "gridlineColor": solid("#242424"), "showAxisTitle": lit("false")}}],
        "legend": [{"properties": {"labelColor": solid(MU), "position": lit("'Bottom'")}}]}

def sort_desc(measure): return {"sort": [{"field": mea(F, measure), "direction": "Descending"}]}

pages = []
def page(title_text, specs):
    pid = hexid(); pages.append(pid)
    wj(RP / "definition" / "pages" / pid / "page.json", {
        "$schema": SCH + "page/2.0.0/schema.json", "name": pid, "displayName": title_text, "displayOption": "FitToPage",
        "height": 720, "width": 1280,
        "objects": {"background": [{"properties": {"color": solid(BG), "transparency": lit("0D")}}]}})
    for z, (vtype, x, y, wd, h, query, objs, cont, extra) in enumerate(specs, start=1):
        vid = hexid()
        v = {"visualType": vtype, "drillFilterOtherVisuals": True}
        if query: v["query"] = query
        if objs: v["objects"] = objs
        vis = {"$schema": SCH + "visualContainer/2.4.0/schema.json", "name": vid,
               "position": {"x": x, "y": y, "z": z * 1000, "height": h, "width": wd, "tabOrder": z * 1000},
               "visual": v}
        if cont: v["visualContainerObjects"] = cont
        if extra: vis.update(extra)
        wj(RP / "definition" / "pages" / pid / "visuals" / vid / "visual.json", vis)

def textbox(txt, size="22pt", color=G):
    return ("textbox", 0, 0, 0, 0, None,
            {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": txt, "textStyle": {"fontWeight": "bold", "fontSize": size, "color": color}}]}]}}]},
            {"background": [{"properties": {"show": lit("false")}}], "title": [{"properties": {"show": lit("false")}}]}, None)

def at(spec, x, y, wd, h):
    s = list(spec); s[1:5] = [x, y, wd, h]; return tuple(s)

def card(measure, label, color=G):
    return ("card", 0, 0, 0, 0, {"queryState": {"Values": {"projections": [M(measure)]}}},
            {"labels": [{"properties": {"color": solid(color), "fontSize": lit("26D")}}],
             "categoryLabels": [{"properties": {"show": lit("true"), "color": solid(MU), "fontSize": lit("10D")}}]},
            container(None), None)

def slicer(entity, prop, horizontal=False, preselect=None):
    objs = {"data": [{"properties": {"mode": lit("'Basic'")}}],
            "header": [{"properties": {"show": lit("false")}}],
            "items": [{"properties": {"fontColor": solid(TX), "background": solid(CARD)}}]}
    if horizontal: objs["general"] = [{"properties": {"orientation": lit("1L")}}]
    if preselect is not None:
        flt = {"filter": {"Version": 2, "From": [{"Name": "d", "Entity": entity, "Type": 0}],
               "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": prop}}],
                                               "Values": [[{"Literal": {"Value": f"{preselect}L"}}]]}}}]}}
        objs.setdefault("general", [{"properties": {}}])[0]["properties"]["filter"] = flt
    return ("slicer", 0, 0, 0, 0, {"queryState": {"Values": {"projections": [proj("c", entity, prop)]}}}, objs, container(None), None)

def chart(vtype, cat, ys, title, series=None, sortm=None, objs_extra=None):
    qs = {"Category": {"projections": [proj("c", *cat)]}, "Y": {"projections": [M(y) if isinstance(y, str) else proj("m", *y) for y in ys]}}
    if series: qs["Series"] = {"projections": [proj("c", *series)]}
    qd = {"queryState": qs}
    if sortm: qd["sortDefinition"] = sort_desc(sortm)
    o = dict(axis); o.update(objs_extra or {})
    return (vtype, 0, 0, 0, 0, qd, o, container(title), None)

def table(cols, title, sortm=None):
    pr = [proj("c", e, p) if k == "c" else proj("m", e, p) for k, e, p in cols]
    qd = {"queryState": {"Values": {"projections": pr}}}
    if sortm: qd["sortDefinition"] = sort_desc(sortm)
    o = {"columnHeaders": [{"properties": {"fontColor": solid(G), "backColor": solid("#0F1A14")}}],
         "values": [{"properties": {"fontColorPrimary": solid(TX), "backColorPrimary": solid(CARD),
                                     "fontColorSecondary": solid(TX), "backColorSecondary": solid("#1A1A1A")}}],
         "grid": [{"properties": {"gridVertical": lit("false"), "gridHorizontalColor": solid("#242424")}}]}
    return ("tableEx", 0, 0, 0, 0, qd, o, container(title), None)

donut_objs = {"legend": [{"properties": {"labelColor": solid(MU), "position": lit("'Right'")}}],
              "labels": [{"properties": {"color": solid(TX)}}]}
CAL = "dim_calendario"

# Página 1
page("Visão Executiva", [
  at(textbox("Dashboard de Vendas  |  Visão Executiva"), 16, 14, 760, 48),
  at(slicer(CAL, "ano", True, 2025), 1000, 18, 264, 44),
  at(card("Receita", ""), 16, 74, 240, 92), at(card("Lucro", ""), 268, 74, 240, 92),
  at(card("Margem %", "", CY), 520, 74, 240, 92), at(card("Ticket Médio", "", AM), 772, 74, 240, 92),
  at(card("Crescimento YoY %", "", PU), 1024, 74, 240, 92),
  at(chart("areaChart", (CAL, "mes"), ["Receita", "Receita LY"], "Receita mensal vs ano anterior"), 16, 178, 760, 268),
  at(chart("donutChart", ("dim_cliente", "regiao"), ["Receita"], "Receita por região", objs_extra=donut_objs), 788, 178, 476, 268),
  at(chart("barChart", ("dim_produto", "categoria"), ["Receita"], "Receita por categoria", sortm="Receita"), 16, 458, 620, 246),
  at(chart("columnChart", (F, "canal"), ["Receita"], "Receita por canal", sortm="Receita"), 648, 458, 316, 246),
  at(card("Atingimento Meta %", "", G), 976, 458, 288, 246),
])
# Página 2
page("Produtos", [
  at(textbox("Produtos & Categorias"), 16, 14, 700, 48),
  at(slicer(CAL, "ano", True, 2025), 1000, 18, 264, 44),
  at(chart("barChart", ("dim_produto", "produto"), ["Receita"], "Receita por produto", sortm="Receita"), 16, 74, 620, 630),
  at(chart("columnChart", ("dim_produto", "categoria"), ["Margem %"], "Margem % por categoria", sortm="Margem %"), 648, 74, 616, 250),
  at(table([("c","dim_produto","produto"),("c","dim_produto","categoria"),("m",F,"Receita"),("m",F,"Lucro"),("m",F,"Margem %"),("m",F,"Ranking Produto")],
           "Ranking de produtos", "Receita"), 648, 336, 616, 368),
])
# Página 3
page("Clientes e Regiões", [
  at(textbox("Clientes & Regiões"), 16, 14, 700, 48),
  at(slicer("dim_cliente", "regiao", True), 560, 18, 424, 44),
  at(slicer(CAL, "ano", True, 2025), 1000, 18, 264, 44),
  at(chart("barChart", ("dim_cliente", "estado"), ["Receita"], "Receita por estado", sortm="Receita"), 16, 74, 480, 300),
  at(chart("donutChart", ("dim_cliente", "segmento"), ["Receita"], "Receita por segmento", objs_extra=donut_objs), 508, 74, 340, 300),
  at(card("Clientes Ativos", "", CY), 860, 74, 404, 144), at(card("Pedidos", "", AM), 860, 230, 404, 144),
  at(table([("c","dim_cliente","cliente"),("c","dim_cliente","segmento"),("c","dim_cliente","regiao"),("c","dim_cliente","estado"),
            ("m",F,"Pedidos"),("m",F,"Receita"),("m",F,"Lucro")], "Clientes", "Receita"), 16, 386, 1248, 318),
])

wj(RP / "definition" / "pages" / "pages.json", {"$schema": SCH + "pagesMetadata/1.0.0/schema.json", "pageOrder": pages, "activePageName": pages[0]})
wj(RP / "definition" / "version.json", {"$schema": SCH + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
rv = {"visual": "2.4.0", "report": "3.1.0", "page": "2.3.0"}
wj(RP / "definition" / "report.json", {
  "$schema": SCH + "report/3.1.0/schema.json",
  "themeCollection": {"baseTheme": {"name": "CY25SU12", "reportVersionAtImport": rv, "type": "SharedResources"},
                      "customTheme": {"name": "PretoVerde.json", "reportVersionAtImport": rv, "type": "RegisteredResources"}},
  "resourcePackages": [
    {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY25SU12", "path": "BaseThemes/CY25SU12.json", "type": "BaseTheme"}]},
    {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "PretoVerde.json", "path": "PretoVerde.json", "type": "CustomTheme"}]}],
  "settings": {"useStylableVisualContainerHeader": True, "defaultFilterActionIsDataFilter": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True}})
wj(RP / "definition.pbir", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
                            "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
theme = json.loads((ROOT / "theme" / "tema_preto_verde.json").read_text(encoding="utf-8"))
theme["name"] = "PretoVerde"
wj(RP / "StaticResources" / "RegisteredResources" / "PretoVerde.json", theme)
wj(ROOT / f"{NAME}.pbip", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
                           "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
w(ROOT / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n__pycache__/\n.DS_Store\n")
print("ok:", sum(1 for _ in ROOT.rglob("*") if _.is_file()), "arquivos")
