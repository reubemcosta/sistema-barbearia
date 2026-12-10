import os
import glob
import sqlite3
import urllib.parse
from datetime import date, datetime
import streamlit as st
from PIL import Image

BARBEARIA = "CALDAS BARBEARIA"
SLOGAN = "SEU ESTILO, NOSSA PAIXÃO."
BARBEIRO = "Leonardo Caldas"
WHATSAPP_TESTE = "5584999999999"
SENHA_BARBEIRO = "caldas2026"

SERVICOS = {
    "Corte — R$ 30,00": {"nome": "Corte", "preco": 30.00, "desc": "Estilo e precisão do seu jeito."},
    "Barba — R$ 15,00": {"nome": "Barba", "preco": 15.00, "desc": "Acabamento impecável para o seu visual."},
    "Sobrancelha — R$ 5,00": {"nome": "Sobrancelha", "preco": 5.00, "desc": "Design que valoriza o seu olhar."},
    "Combo: Corte + Barba — R$ 45,00": {"nome": "Corte + Barba", "preco": 45.00, "desc": "Corte completo + barba alinhada."},
    "Combo Completo (Corte + Barba + Sobrancelha) — R$ 50,00": {"nome": "Corte + Barba + Sobrancelha", "preco": 50.00, "desc": "Pacote completo de visual."}
}

HORARIOS_PADRAO = [
    "08:00", "08:40", "09:20", "10:00", "10:40", "11:20",
    "13:30", "14:10", "14:50", "15:30", "16:10", "16:50", "17:30", "18:10", "18:50"
]

def achar_imagens_barbearia():
    icone_pg, logo_pg = "✂️", None
    imgs = sorted(glob.glob("*.png") + glob.glob("*.jpg") + glob.glob("*.jpeg"))
    for arq in imgs:
        try:
            with Image.open(arq) as im:
                w, h = im.size
                ratio = w / float(h)
                if 0.85 <= ratio <= 1.35:
                    icone_pg = arq
                elif ratio > 1.35:
                    logo_pg = arq
        except Exception:
            pass
    if not logo_pg and imgs:
        logo_pg = imgs[0]
    return icone_pg, logo_pg

icone_pg, logo_pg = achar_imagens_barbearia()
st.set_page_config(page_title="Caldas Barbearia • Agendamento Online", page_icon=icone_pg, layout="centered")

def init_db():
    conn = sqlite3.connect("agenda_caldas.db", check_same_thread=False)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            horario TEXT NOT NULL,
            cliente TEXT NOT NULL,
            telefone TEXT NOT NULL,
            servico TEXT NOT NULL,
            valor REAL NOT NULL,
            status TEXT DEFAULT 'Agendado',
            criado_em TEXT
        )
    """)
    conn.commit()
    return conn

conn = init_db()

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at top, #1A1610 0%, #0B0B0B 65%);
        color: #F5F5F5;
    }
    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    .card-preco {
        background: linear-gradient(145deg, #161412 0%, #0E0D0C 100%);
        border: 1.5px solid #C59B48;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 4px 12px rgba(197, 155, 72, 0.12);
    }
    .card-preco h4 { color: #FFFFFF; margin: 0; font-size: 1.08rem; letter-spacing: 0.5px; }
    .card-preco p { color: #B8A88A; margin: 2px 0 0 0; font-size: 0.82rem; }
    .valor-dourado { color: #E2B857; font-size: 1.35rem; font-weight: 800; }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #C59B48 0%, #E2B857 100%);
        color: #0B0B0B;
        font-weight: 800;
        border: none;
        border-radius: 8px;
        padding: 0.65rem 1.2rem;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #E2B857 0%, #F5D27A 100%);
        color: #000000;
    }
    h1, h2, h3, label { color: #E2B857 !important; }
</style>
""", unsafe_allow_html=True)

if logo_pg:
    c_l1, c_l2, c_l3 = st.columns([1, 2, 1])
    c_l2.image(logo_pg, use_container_width=True)
else:
    st.markdown(f"<h1 style='text-align:center; letter-spacing:3px;'>{BARBEARIA}</h1>", unsafe_allow_html=True)

st.markdown(f"<p style='text-align:center; color:#C59B48; letter-spacing:4px; font-size:0.85rem; margin-top:-8px;'>✂️ {SLOGAN} ✂️</p>", unsafe_allow_html=True)

aba_cliente, aba_barbeiro = st.tabs(["📅 Agendar Horário", "💈 Painel do Barbeiro (Leonardo)"])
with aba_cliente:
    st.subheader("Tabela de Preços")
    for k in ["Corte — R$ 30,00", "Barba — R$ 15,00", "Sobrancelha — R$ 5,00"]:
        item = SERVICOS[k]
        st.markdown(f"""
        <div class="card-preco">
            <div>
                <h4>✂️ {item['nome'].upper()}</h4>
                <p>{item['desc']}</p>
            </div>
            <div class="valor-dourado">R$ {item['preco']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.subheader(f"Agendar com {BARBEIRO}")
    col_d1, col_d2 = st.columns(2)
    data_escolhida = col_d1.date_input("Escolha o Dia", value=date.today(), min_value=date.today(), format="DD/MM/YYYY")
    data_str = data_escolhida.strftime("%d/%m/%Y")

    ocupados = [r[0] for r in conn.execute("SELECT horario FROM agendamentos WHERE data = ? AND status != 'Cancelado'", (data_str,)).fetchall()]
    livres = [h for h in HORARIOS_PADRAO if h not in ocupados]

    if not livres:
        st.warning("Todos os horários deste dia já estão preenchidos. Escolha outra data acima.")
    else:
        horario_escolhido = col_d2.selectbox("Horários Disponíveis", livres)
        servico_key = st.selectbox("Escolha o Serviço ou Combo", list(SERVICOS.keys()))
        srv = SERVICOS[servico_key]

        c_cli1, c_cli2 = st.columns(2)
        nome_cli = c_cli1.text_input("Seu Nome Completo")
        tel_cli = c_cli2.text_input("Seu WhatsApp (com DDD)", placeholder="Ex: 84 99999-9999")

        if st.button("✅ Confirmar Agendamento", type="primary", use_container_width=True):
            if not nome_cli.strip() or not tel_cli.strip():
                st.error("Por favor, preencha seu nome e WhatsApp para confirmar.")
            else:
                conn.execute(
                    "INSERT INTO agendamentos (data, horario, cliente, telefone, servico, valor, status, criado_em) VALUES (?, ?, ?, ?, ?, ?, 'Agendado', ?)",
                    (data_str, horario_escolhido, nome_cli.strip(), tel_cli.strip(), srv["nome"], srv["preco"], datetime.now().strftime("%d/%m/%Y %H:%M"))
                )
                conn.commit()
                st.success(f"Horário reservado! {nome_cli}, esperamos você dia {data_str} às {horario_escolhido} ({srv['nome']}).")

                msg_zap = (
                    f"Olá! Acabei de agendar na *{BARBEARIA}*:\n"
                    f"• *Cliente:* {nome_cli}\n"
                    f"• *Barbeiro:* {BARBEIRO}\n"
                    f"• *Serviço:* {srv['nome']} (R$ {srv['preco']:.2f})\n"
                    f"• *Data:* {data_str} às {horario_escolhido}"
                )
                link_zap = f"https://wa.me{WHATSAPP_TESTE}?text={urllib.parse.quote(msg_zap)}"
                st.link_button("📲 Enviar Comprovante no WhatsApp", link_zap, use_container_width=True)
with aba_barbeiro:
    if "logado_barbeiro" not in st.session_state:
        st.session_state.logado_barbeiro = False

    if not st.session_state.logado_barbeiro:
        st.subheader("🔒 Área Restrita — Leonardo Caldas")
        senha_in = st.text_input("Digite a senha do barbeiro:", type="password")
        if st.button("Entrar no Painel", type="primary"):
            if senha_in == SENHA_BARBEIRO:
                st.session_state.logado_barbeiro = True
                st.rerun()
            else:
                st.error("Senha incorreta.")
    else:
        st.subheader(f"Agenda e Controle — {BARBEIRO}")
        filtro_data = st.date_input("Filtrar Agenda por Data", value=date.today(), format="DD/MM/YYYY", key="filtro_dt")
        f_str = filtro_data.strftime("%d/%m/%Y")

        rows = conn.execute("SELECT id, horario, cliente, telefone, servico, valor, status FROM agendamentos WHERE data = ? ORDER BY horario", (f_str,)).fetchall()
        total_previsto = sum(r[5] for r in rows if r[6] != "Cancelado")
        total_concluido = sum(r[5] for r in rows if r[6] == "Concluído")

        m1, m2, m3 = st.columns(3)
        m1.metric("Agendamentos do Dia", len([r for r in rows if r[6] != "Cancelado"]))
        m2.metric("Faturamento Previsto", f"R$ {total_previsto:.2f}")
        m3.metric("Já Recebido (Concluído)", f"R$ {total_concluido:.2f}")

        if not rows:
            st.info(f"Nenhum cliente agendado para {f_str}.")
        else:
            for r_id, hr, cli, tel, srv_n, val, stt in rows:
                with st.container(border=True):
                    c_info, c_ac1, c_ac2 = st.columns([3, 1, 1])
                    c_info.markdown(f"**⏰ {hr}** — **{cli}** (`{tel}`)  \nServiço: {srv_n} • **R$ {val:.2f}** • Status: **{stt}**")
                    if c_ac1.button("✔️ Concluir", key=f"ok_{r_id}"):
                        conn.execute("UPDATE agendamentos SET status = 'Concluído' WHERE id = ?", (r_id,))
                        conn.commit()
                        st.rerun()
                    if c_ac2.button("❌ Cancelar", key=f"del_{r_id}"):
                        conn.execute("UPDATE agendamentos SET status = 'Cancelado' WHERE id = ?", (r_id,))
                        conn.commit()
                        st.rerun()

        with st.expander("🚫 Bloquear Horário (Folga / Almoço)"):
            b_hr = st.selectbox("Horário para bloquear neste dia", HORARIOS_PADRAO, key="blq_hr")
            if st.button("Bloquear Horário"):
                conn.execute("INSERT INTO agendamentos (data, horario, cliente, telefone, servico, valor, status) VALUES (?, ?, 'HORÁRIO BLOQUEADO', '-', 'Bloqueio', 0, 'Bloqueado')", (f_str, b_hr))
                conn.commit()
                st.rerun()
