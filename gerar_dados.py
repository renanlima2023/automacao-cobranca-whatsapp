"""
gerar_dados.py
Gera a planilha 'clientes.xlsx' com dados sintéticos para teste do pipeline.
Execute este arquivo UMA VEZ antes de rodar o pipeline principal.
"""

import random
from datetime import datetime, timedelta
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ── Dados fictícios ─────────────────────────────────────────────
NOMES = [
    "Ana Paula Souza", "Carlos Eduardo Lima", "Fernanda Oliveira",
    "Roberto Santos", "Juliana Mendes", "Marcos Pereira",
    "Tatiana Costa", "André Rodrigues", "Camila Ferreira",
    "Lucas Almeida", "Patrícia Nunes", "Diego Barbosa",
    "Renata Carvalho", "Felipe Martins", "Beatriz Gomes",
    "Thiago Nascimento", "Larissa Pinto", "Gustavo Araújo",
    "Vanessa Ribeiro", "Leonardo Teixeira", "Renan Lima",
    "Gabriela Maria",
]

SERVICOS = [
    "Mensalidade - Plano Básico",
    "Mensalidade - Plano Premium",
    "Consultoria Mensal",
    "Licença de Software",
    "Manutenção Mensal",
]

def gerar_telefone():
    ddd = random.choice(["11", "21", "31", "41", "51", "71", "85"])
    numero = f"9{random.randint(10000000, 99999999)}"
    return f"{ddd}{numero}"

def gerar_clientes():
    clientes = []
    hoje = datetime.today()

    for i, nome in enumerate(NOMES):
        # Distribui os atrasos para cobrir diferentes cenários
        if i < 3:
            dias_atraso = random.randint(91, 180)   # Crítico (> 90 dias)
        elif i < 8:
            dias_atraso = random.randint(31, 89)    # Atenção (30–90 dias)
        elif i < 14:
            dias_atraso = random.randint(1, 29)     # Recente (< 30 dias)
        else:
            dias_atraso = random.randint(-30, 0)    # Em dia / futuro

        data_vencimento = hoje - timedelta(days=dias_atraso)
        valor = round(random.choice([99.90, 149.90, 199.90, 299.90, 499.90]), 2)

        clientes.append({
            "ID":               i + 1,
            "Nome":             nome,
            "Telefone":         gerar_telefone(),
            "Email":            f"{nome.split()[0].lower()}.{nome.split()[-1].lower()}@email.com",
            "Servico":          random.choice(SERVICOS),
            "Valor (R$)":       valor,
            "DataVencimento":   data_vencimento.date(),
            "DiasAtraso":       max(0, dias_atraso),
            "Status":           "Pendente",
            "DataEnvio":        "",
            "Observacao":       "",
        })

    return clientes

def criar_planilha(clientes):
    wb = Workbook()

    # ── Aba 1: Clientes ──────────────────────────────────────────────────────
    ws = wb.active
    ws.title = "Clientes"

    cabecalhos = list(clientes[0].keys())

    # Estilo do cabeçalho
    cor_header = "1F3864"  # Azul escuro profissional
    fonte_header = Font(name="Arial", bold=True, color="FFFFFF", size=11)
    fill_header = PatternFill("solid", start_color=cor_header)
    alinhamento_centro = Alignment(horizontal="center", vertical="center")
    borda = Border(
        bottom=Side(style="thin", color="CCCCCC"),
        right=Side(style="thin", color="CCCCCC"),
    )

    ws.append(cabecalhos)
    for col_idx, _ in enumerate(cabecalhos, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = fonte_header
        cell.fill = fill_header
        cell.alignment = alinhamento_centro
        cell.border = borda

    # Cores de status para as linhas
    COR_CRITICO  = "FFD7D7"  # Vermelho claro  → > 90 dias
    COR_ATENCAO  = "FFF3CD"  # Amarelo claro   → 30–90 dias
    COR_RECENTE  = "D4EDDA"  # Verde claro     → < 30 dias
    COR_EM_DIA   = "FFFFFF"  # Branco          → Em dia

    for row_idx, cliente in enumerate(clientes, start=2):
        ws.append(list(cliente.values()))

        # Cor condicional pela coluna DiasAtraso (índice 7 = coluna H)
        dias = cliente["DiasAtraso"]
        if dias > 90:
            cor = COR_CRITICO
        elif dias >= 30:
            cor = COR_ATENCAO
        elif dias > 0:
            cor = COR_RECENTE
        else:
            cor = COR_EM_DIA

        fill_row = PatternFill("solid", start_color=cor)
        for col_idx in range(1, len(cabecalhos) + 1):
            ws.cell(row=row_idx, column=col_idx).fill = fill_row
            ws.cell(row=row_idx, column=col_idx).font = Font(name="Arial", size=10)
            ws.cell(row=row_idx, column=col_idx).border = borda
            ws.cell(row=row_idx, column=col_idx).alignment = Alignment(vertical="center")

    # Larguras das colunas
    larguras = [5, 25, 16, 32, 28, 13, 17, 12, 14, 18, 25]
    for col_idx, largura in enumerate(larguras, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = largura

    ws.row_dimensions[1].height = 28
    ws.freeze_panes = "A2"  # Congela o cabeçalho

    # ── Aba 2: Resumo ────────────────────────────────────────────────────────
    ws2 = wb.create_sheet("Resumo")
    ws2.sheet_view.showGridLines = False

    resumo_dados = [
        ("PAINEL DE INADIMPLÊNCIA", ""),
        ("", ""),
        ("Indicador",               "Fórmula"),
        ("Total de Clientes",       f"=COUNTA(Clientes!B2:B{len(clientes)+1})"),
        ("Clientes em Atraso",      f"=COUNTIF(Clientes!H2:H{len(clientes)+1},\">0\")"),
        ("Críticos (> 90 dias)",    f"=COUNTIF(Clientes!H2:H{len(clientes)+1},\">90\")"),
        ("Atenção (30–90 dias)",    f"=COUNTIFS(Clientes!H2:H{len(clientes)+1},\">=30\",Clientes!H2:H{len(clientes)+1},\"<=90\")"),
        ("Recentes (< 30 dias)",    f"=COUNTIFS(Clientes!H2:H{len(clientes)+1},\">0\",Clientes!H2:H{len(clientes)+1},\"<30\")"),
        ("Valor Total em Aberto",   f"=SUMIF(Clientes!H2:H{len(clientes)+1},\">0\",Clientes!F2:F{len(clientes)+1})"),
        ("Mensagens Enviadas",      f"=COUNTIF(Clientes!I2:I{len(clientes)+1},\"Enviado\")"),
        ("Confirmados Pagos",       f"=COUNTIF(Clientes!I2:I{len(clientes)+1},\"Pago\")"),
    ]

    for row in resumo_dados:
        ws2.append(list(row))

    # Formata título
    ws2["A1"].font = Font(name="Arial", bold=True, size=14, color="1F3864")
    ws2["A3"].font = Font(name="Arial", bold=True, size=11, color="FFFFFF")
    ws2["B3"].font = Font(name="Arial", bold=True, size=11, color="FFFFFF")
    ws2["A3"].fill = PatternFill("solid", start_color="1F3864")
    ws2["B3"].fill = PatternFill("solid", start_color="1F3864")

    for row_idx in range(4, len(resumo_dados) + 1):
        ws2[f"A{row_idx}"].font = Font(name="Arial", size=10)
        ws2[f"B{row_idx}"].font = Font(name="Arial", size=10)
        if row_idx % 2 == 0:
            ws2[f"A{row_idx}"].fill = PatternFill("solid", start_color="F2F2F2")
            ws2[f"B{row_idx}"].fill = PatternFill("solid", start_color="F2F2F2")

    ws2.column_dimensions["A"].width = 28
    ws2.column_dimensions["B"].width = 55

    # Formata célula de valor monetário (linha calculada dinamicamente)
    linha_valor = next(
        i + 1
        for i, (indicador, _) in enumerate(resumo_dados)
        if indicador == "Valor Total em Aberto"
    )
    ws2[f"B{linha_valor}"].number_format = 'R$ #,##0.00'

    caminho = Path(__file__).parent / "data" / "clientes.xlsx"
    caminho.parent.mkdir(exist_ok=True)
    wb.save(caminho)
    print(f"✅ Planilha criada com {len(clientes)} clientes em: {caminho}")

if __name__ == "__main__":
    clientes = gerar_clientes()
    criar_planilha(clientes)