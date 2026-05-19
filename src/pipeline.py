"""
pipeline.py
Funções de negócio do sistema de cobrança.
Usado tanto pelo terminal quanto pelo app Streamlit.
"""

import re
import logging
import pandas as pd
from datetime import datetime
from pathlib import Path

# ── Caminhos padrão ──────────────────────────────────────────────────────────
BASE_DIR         = Path(__file__).parent.parent
CAMINHO_PLANILHA = BASE_DIR / "data" / "clientes.xlsx"
CAMINHO_LOG      = BASE_DIR / "logs" / "execucoes.log"

STATUS_IGNORADOS = ["Pago", "Enviado", "Negociando"]

# ── Logger ───────────────────────────────────────────────────────────────────
log = logging.getLogger("cobranca")
if not log.handlers:
    log.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%Y-%m-%d %H:%M:%S")
    CAMINHO_LOG.parent.mkdir(exist_ok=True)
    fh = logging.FileHandler(CAMINHO_LOG, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    log.addHandler(fh)
    log.addHandler(sh)


# ── 1. Leitura ───────────────────────────────────────────────────────────────
def ler_clientes(caminho: Path = CAMINHO_PLANILHA) -> pd.DataFrame:
    """Lê a planilha e recalcula DiasAtraso em tempo real."""
    if not caminho.exists():
        raise FileNotFoundError(f"Planilha não encontrada: {caminho}")

    df = pd.read_excel(
        caminho,
        sheet_name="Clientes",
        dtype={"Telefone": str, "DataEnvio": str, "Observacao": str, "Status": str},
    )

    df["DataVencimento"] = pd.to_datetime(df["DataVencimento"], errors="coerce")
    df["DiasAtraso"] = (datetime.today() - df["DataVencimento"]).dt.days.clip(lower=0).fillna(0).astype(int)
    df["Status"] = df["Status"].fillna("Pendente")

    return df


# ── 2. Filtro ────────────────────────────────────────────────────────────────
def filtrar_inadimplentes(df: pd.DataFrame, dias_minimos: int = 1) -> pd.DataFrame:
    """Retorna clientes elegíveis para cobrança."""
    mask = (
        (df["DiasAtraso"] >= dias_minimos) &
        (~df["Status"].isin(STATUS_IGNORADOS))
    )
    return df[mask].copy()


# ── 3. Validação de telefone ─────────────────────────────────────────────────
def validar_telefone(telefone: str) -> tuple:
    """
    Limpa e valida o telefone.
    Retorna (valido: bool, numero_limpo: str).
    Aceita: 11999999999 | (11)99999-9999 | +5511999999999
    """
    limpo = re.sub(r"\D", "", str(telefone))

    # Remove DDI 55 se vier embutido
    if limpo.startswith("55") and len(limpo) > 11:
        limpo = limpo[2:]

    # Válido: 10 dígitos (fixo) ou 11 dígitos (celular com 9)
    return len(limpo) in (10, 11), limpo


# ── 4. Mensagem personalizada ────────────────────────────────────────────────
def montar_mensagem(cliente: pd.Series) -> str:
    """Gera mensagem com tom adequado ao tempo de atraso."""
    nome    = str(cliente["Nome"]).split()[0]
    dias    = int(cliente["DiasAtraso"])
    valor   = f"R$ {float(cliente['Valor (R$)']):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    servico = cliente["Servico"]

    if dias > 90:
        corpo = (
            f"⚠️ Sua conta referente a *{servico}* está em aberto há *{dias} dias* "
            f"no valor de *{valor}*.\n"
            f"Para evitar a suspensão do serviço, regularize o quanto antes."
        )
    elif dias >= 30:
        corpo = (
            f"Sua fatura de *{servico}* está em aberto há *{dias} dias* "
            f"no valor de *{valor}*.\n"
            f"Podemos ajudar com condições especiais para regularização. 😊"
        )
    else:
        corpo = (
            f"Identificamos uma pendência recente referente a *{servico}* "
            f"no valor de *{valor}*.\n"
            f"Se já realizou o pagamento, desconsidere esta mensagem."
        )

    return (
        f"Olá, *{nome}*! 👋\n\n"
        f"{corpo}\n\n"
        f"Para dúvidas, responda esta mensagem.\n"
        f"Obrigado!"
    )


# ── 5. Envio real via pywhatkit ──────────────────────────────────────────────
def enviar_whatsapp(telefone: str, mensagem: str, nome: str, intervalo_segundos: int = 20) -> dict:
    """
    Envia mensagem real via pywhatkit (WhatsApp Web).

    Retorna dict: { sucesso: bool, erro: str | None }

    REQUISITOS:
      - pywhatkit instalado  →  pip install pywhatkit
      - WhatsApp Web logado no Chrome ou Edge
      - Não feche o navegador durante o envio
    """
    valido, numero_limpo = validar_telefone(telefone)

    if not valido:
        return {
            "sucesso": False,
            "erro": f"Telefone inválido: '{telefone}' — {len(numero_limpo)} dígitos após limpeza (esperado 10 ou 11)"
        }

    numero_formatado = f"+55{numero_limpo}"

    try:
        import pywhatkit as kit

        agora        = datetime.now()
        hora_envio   = agora.hour
        minuto_envio = agora.minute + 2   # margem para o WhatsApp Web abrir

        if minuto_envio >= 60:
            hora_envio   = (hora_envio + 1) % 24
            minuto_envio = minuto_envio - 60

        kit.sendwhatmsg(
            phone_no=numero_formatado,
            message=mensagem,
            time_hour=hora_envio,
            time_min=minuto_envio,
            wait_time=intervalo_segundos,
            tab_close=False,
        )

        log.info(f"✅ Enviado → {nome} | {numero_formatado}")
        return {"sucesso": True, "erro": None}

    except ModuleNotFoundError:
        return {"sucesso": False, "erro": "pywhatkit não instalado. Execute: pip install pywhatkit"}
    except Exception as e:
        log.error(f"❌ Falha → {nome} | {numero_formatado} | {e}")
        return {"sucesso": False, "erro": str(e)}


# ── 6. Salvar planilha ───────────────────────────────────────────────────────
def atualizar_planilha(df: pd.DataFrame, caminho: Path = CAMINHO_PLANILHA):
    """Salva o DataFrame preservando as outras abas do arquivo."""
    with pd.ExcelWriter(caminho, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(writer, sheet_name="Clientes", index=False)
    log.info(f"💾 Planilha salva: {caminho.name}")


# ── 7. Atualizar status de um cliente ────────────────────────────────────────
def atualizar_status(df: pd.DataFrame, cliente_id: int, novo_status: str, observacao: str = "") -> pd.DataFrame:
    """Atualiza Status, DataEnvio e Observacao pelo ID do cliente."""
    idx = df[df["ID"] == cliente_id].index
    if idx.empty:
        return df
    df.at[idx[0], "Status"]    = novo_status
    df.at[idx[0], "DataEnvio"] = datetime.today().strftime("%d/%m/%Y %H:%M")
    if observacao:
        df.at[idx[0], "Observacao"] = observacao
    return df


# ── 8. KPIs resumo ───────────────────────────────────────────────────────────
def calcular_metricas(df: pd.DataFrame) -> dict:
    """Retorna métricas para o painel do Streamlit."""
    atrasados = df[df["DiasAtraso"] > 0]
    return {
        "total":           len(df),
        "em_atraso":       len(atrasados),
        "criticos":        len(df[df["DiasAtraso"] > 90]),
        "atencao":         len(df[(df["DiasAtraso"] >= 30) & (df["DiasAtraso"] <= 90)]),
        "recentes":        len(df[(df["DiasAtraso"] > 0) & (df["DiasAtraso"] < 30)]),
        "em_dia":          len(df[df["DiasAtraso"] == 0]),
        "valor_em_aberto": atrasados[~atrasados["Status"].isin(["Pago"])]["Valor (R$)"].sum(),
        "enviados":        len(df[df["Status"] == "Enviado"]),
        "pagos":           len(df[df["Status"] == "Pago"]),
    }