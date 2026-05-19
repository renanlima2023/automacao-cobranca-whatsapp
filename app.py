"""
app.py
Interface visual do sistema de cobrança via WhatsApp.
Execute com:  streamlit run app.py
"""

import html
import time
import pandas as pd
import streamlit as st
from pathlib import Path

from src.pipeline import (
    ler_clientes,
    filtrar_inadimplentes,
    montar_mensagem,
    enviar_whatsapp,
    atualizar_planilha,
    atualizar_status,
    calcular_metricas,
    CAMINHO_PLANILHA,
    STATUS_IGNORADOS,
)

# ── Configuração da página ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Cobrança WhatsApp",
    page_icon="📲",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS personalizado ─────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Cartões de KPI */
    [data-testid="metric-container"] {
        background: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 10px;
        padding: 16px;
    }
    /* Badge de status */
    .badge-critico  { background:#ffe0e0; color:#c0392b; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
    .badge-atencao  { background:#fff3cd; color:#856404; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
    .badge-recente  { background:#d4edda; color:#155724; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
    .badge-enviado  { background:#cce5ff; color:#004085; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
    .badge-pago     { background:#d4edda; color:#155724; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
    .badge-pendente { background:#e2e3e5; color:#383d41; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
    /* Caixa de preview da mensagem */
    .msg-preview {
        background: #e8f5e9;
        border-left: 4px solid #4CAF50;
        border-radius: 8px;
        padding: 14px 18px;
        font-family: monospace;
        font-size: 14px;
        white-space: pre-wrap;
        line-height: 1.6;
    }
    .aviso-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)


# ── Cache: recarrega os dados apenas quando necessário ───────────────────────
@st.cache_data(ttl=30)
def carregar_dados() -> pd.DataFrame:
    return ler_clientes(CAMINHO_PLANILHA)


def recarregar():
    """Limpa o cache e força releitura da planilha."""
    st.cache_data.clear()


# ════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg", width=48)
    st.title("Cobrança WhatsApp")
    st.caption("Sistema de automação de cobrança")
    st.divider()

    st.subheader("⚙️ Configurações de Envio")

    modo_envio = st.radio(
        "Modo de operação",
        ["🧪 Simulação (sem envio real)", "📲 Envio real (WhatsApp Web)"],
        help="No modo simulação nenhuma mensagem é enviada. Ideal para testes.",
    )
    envio_real = modo_envio.startswith("📲")

    dias_minimos = st.slider(
        "Dias mínimos de atraso",
        min_value=1, max_value=180, value=1,
        help="Clientes com menos dias que esse valor não entram na fila.",
    )

    intervalo = st.slider(
        "Intervalo entre envios (segundos)",
        min_value=15, max_value=60, value=20,
        help="Tempo de espera entre cada mensagem. Valores baixos aumentam risco de ban.",
        disabled=not envio_real,
    )

    st.divider()

    if envio_real:
        st.markdown("""
        <div class="aviso-box">
        ⚠️ <strong>Antes de enviar:</strong><br>
        • Abra o <a href="https://web.whatsapp.com" target="_blank">WhatsApp Web</a> e faça login<br>
        • Mantenha o navegador aberto<br>
        • Não use o PC durante o envio
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Modo simulação ativo.\nNenhuma mensagem será enviada.")

    st.divider()
    if st.button("🔄 Recarregar planilha", use_container_width=True):
        recarregar()
        st.success("Dados atualizados!")


# ════════════════════════════════════════════════════════════════════════════
#  CARREGAMENTO DOS DADOS
# ════════════════════════════════════════════════════════════════════════════
try:
    df = carregar_dados()
except FileNotFoundError:
    st.error("⚠️ Planilha não encontrada. Execute `python gerar_dados.py` primeiro.")
    st.stop()

metricas = calcular_metricas(df)
fila     = filtrar_inadimplentes(df, dias_minimos)


# ════════════════════════════════════════════════════════════════════════════
#  CABEÇALHO
# ════════════════════════════════════════════════════════════════════════════
st.title("📲 Sistema de Cobrança via WhatsApp")
st.caption(f"Dados carregados de: `{CAMINHO_PLANILHA.name}` — {len(df)} clientes na base")
st.divider()


# ════════════════════════════════════════════════════════════════════════════
#  KPIs
# ════════════════════════════════════════════════════════════════════════════
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("👥 Total de Clientes",    metricas["total"])
col2.metric("⚠️ Em Atraso",           metricas["em_atraso"],
            delta=f"-{metricas['em_dia']} em dia", delta_color="inverse")
col3.metric("🔴 Críticos (>90 dias)",  metricas["criticos"])
col4.metric("✅ Mensagens Enviadas",   metricas["enviados"])
col5.metric(
    "💰 Valor em Aberto",
    f"R$ {metricas['valor_em_aberto']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
)

st.divider()


# ════════════════════════════════════════════════════════════════════════════
#  ABAS PRINCIPAIS
# ════════════════════════════════════════════════════════════════════════════
aba1, aba2, aba3 = st.tabs(["📋 Fila de Cobrança", "📊 Todos os Clientes", "📝 Atualizar Status"])


# ─────────────────────────────────────────────────────────────────────────────
#  ABA 1 — Fila de cobrança + envio
# ─────────────────────────────────────────────────────────────────────────────
with aba1:
    st.subheader(f"Clientes na fila de cobrança — {len(fila)} encontrados")

    if fila.empty:
        st.success("✅ Nenhum cliente elegível para cobrança com os filtros atuais.")
    else:
        # ── Tabela da fila ──────────────────────────────────────────────────
        colunas_fila = ["ID", "Nome", "Telefone", "Servico", "Valor (R$)", "DiasAtraso", "Status"]
        st.dataframe(
            fila[colunas_fila].style
                .apply(lambda row: [
                    "background-color: #ffe0e0" if row["DiasAtraso"] > 90
                    else "background-color: #fff3cd" if row["DiasAtraso"] >= 30
                    else "background-color: #d4edda"
                    for _ in row
                ], axis=1),
            use_container_width=True,
            hide_index=True,
        )

        # ── Preview de mensagem ─────────────────────────────────────────────
        st.subheader("👁️ Preview da mensagem")
        cliente_preview = st.selectbox(
            "Selecione um cliente para visualizar a mensagem:",
            options=fila["ID"].tolist(),
            format_func=lambda i: f"{fila[fila['ID']==i]['Nome'].values[0]} ({fila[fila['ID']==i]['DiasAtraso'].values[0]} dias)",
        )

        if cliente_preview:
            linha_preview = fila[fila["ID"] == cliente_preview].iloc[0]
            msg_preview   = montar_mensagem(linha_preview)
            st.markdown(f'<div class="msg-preview">{html.escape(msg_preview)}</div>', unsafe_allow_html=True)

        st.divider()

        # ── Botão de envio ──────────────────────────────────────────────────
        modo_label = "📲 Enviar mensagens agora (REAL)" if envio_real else "🧪 Simular envio para todos"
        cor_botao  = "primary" if envio_real else "secondary"

        if envio_real:
            st.warning(f"⚠️ Você está no **modo real**. Serão enviadas **{len(fila)} mensagens** via WhatsApp Web.")

        if st.button(modo_label, type=cor_botao, use_container_width=True):

            progress_bar = st.progress(0, text="Iniciando...")
            log_area     = st.empty()
            logs         = []
            df_atual     = ler_clientes(CAMINHO_PLANILHA)  # leitura fresca antes de salvar

            enviados = 0
            falhas   = 0

            for i, (_, cliente) in enumerate(fila.iterrows()):
                nome     = cliente["Nome"]
                mensagem = montar_mensagem(cliente)
                pct      = int((i + 1) / len(fila) * 100)

                progress_bar.progress(pct, text=f"Processando {i+1}/{len(fila)}: {nome}")

                if envio_real:
                    resultado = enviar_whatsapp(
                        telefone=cliente["Telefone"],
                        mensagem=mensagem,
                        nome=nome,
                        intervalo_segundos=intervalo,
                    )
                else:
                    # Simulação: apenas marca como enviado
                    resultado = {"sucesso": True, "erro": None}
                    time.sleep(0.3)  # pausa visual para o usuário acompanhar

                if resultado["sucesso"]:
                    df_atual = atualizar_status(df_atual, int(cliente["ID"]), "Enviado")
                    logs.append(f"✅ {nome}")
                    enviados += 1
                else:
                    df_atual = atualizar_status(df_atual, int(cliente["ID"]), "Erro no Envio", resultado["erro"])
                    logs.append(f"❌ {nome} — {resultado['erro']}")
                    falhas += 1

                log_area.code("\n".join(logs), language=None)

            # Salva planilha e limpa cache
            atualizar_planilha(df_atual)
            recarregar()

            progress_bar.progress(100, text="Concluído!")

            if falhas == 0:
                st.success(f"✅ {enviados} mensagens {'enviadas' if envio_real else 'simuladas'} com sucesso!")
            else:
                st.warning(f"Concluído com alertas: {enviados} ✅ | {falhas} ❌")

            st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
#  ABA 2 — Todos os clientes
# ─────────────────────────────────────────────────────────────────────────────
with aba2:
    st.subheader("Base completa de clientes")

    # Filtros rápidos
    col_f1, col_f2 = st.columns(2)
    filtro_status = col_f1.multiselect(
        "Filtrar por Status",
        options=df["Status"].unique().tolist(),
        default=df["Status"].unique().tolist(),
    )
    filtro_nome = col_f2.text_input("Buscar por nome")

    df_filtrado = df[df["Status"].isin(filtro_status)]
    if filtro_nome:
        df_filtrado = df_filtrado[df_filtrado["Nome"].str.contains(filtro_nome, case=False)]

    st.dataframe(
        df_filtrado[["ID", "Nome", "Telefone", "Servico", "Valor (R$)", "DataVencimento", "DiasAtraso", "Status", "DataEnvio"]],
        use_container_width=True,
        hide_index=True,
    )

    st.caption(f"{len(df_filtrado)} clientes exibidos")


# ─────────────────────────────────────────────────────────────────────────────
#  ABA 3 — Atualizar status manualmente
# ─────────────────────────────────────────────────────────────────────────────
with aba3:
    st.subheader("Atualizar status de um cliente")
    st.caption("Use para marcar pagamentos confirmados, negociações, etc.")

    col_s1, col_s2 = st.columns(2)

    cliente_sel = col_s1.selectbox(
        "Selecione o cliente",
        options=df["ID"].tolist(),
        format_func=lambda i: f"{df[df['ID']==i]['Nome'].values[0]} — Status: {df[df['ID']==i]['Status'].values[0]}",
    )

    novo_status = col_s2.selectbox(
        "Novo status",
        options=["Pago", "Negociando", "Pendente", "Enviado"],
    )

    observacao = st.text_input("Observação (opcional)", placeholder="Ex: Pagou via Pix, aguardando compensação")

    if st.button("💾 Salvar alteração", type="primary"):
        df_atual    = ler_clientes(CAMINHO_PLANILHA)
        df_atualizado = atualizar_status(df_atual, cliente_sel, novo_status, observacao)
        atualizar_planilha(df_atualizado)
        recarregar()
        nome_sel = df[df["ID"] == cliente_sel]["Nome"].values[0]
        st.success(f"✅ Status de **{nome_sel}** atualizado para **{novo_status}**!")
        st.rerun()
