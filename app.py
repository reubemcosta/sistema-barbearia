import os
import re
import glob
import sqlite3
import urllib.parse
from datetime import date, datetime
import streamlit as st
from PIL import Image

BARBEARIA = "CALDAS BARBEARIA"
SLOGAN = "SEU ESTILO, NOSSA PAIXÃO."
BARBEIRO = "Leonardo Caldas"
WHATSAPP_BARBEARIA = "5584998582881"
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

def limpar_zap(tel):
    nums = re.sub(r"\D", "", tel)
    if not nums.startswith("55") and len(nums) >= 10:
        nums = "55" + nums
    return nums

def montar_link_zap(numero, mensagem):
    query = urllib.parse.urlencode({"phone": numero, "text": mensagem})
    dominio = "api." + "whatsapp.com"
    return urllib.parse.urlunparse(("https", dominio, "/send", "", query, ""))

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
            status TEXT DEFAULT 'Aguardando Confirmação',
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
    button[data-baseweb="tab"] p { color: #F5F5F5 !important; font-weight: 600; }
    button[data-baseweb="tab"][aria-selected="true"] p { color: #E2B857 !important; }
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

        if st.button("✅ Solicitar Agendamento", type="primary", use_container_width=True):
            if not nome_cli.strip() or not tel_cli.strip():
                st.error("Por favor, preencha seu nome e WhatsApp para continuar.")
            else:
                conn.execute(
                    "INSERT INTO agendamentos (data, horario, cliente, telefone, servico, valor, status, criado_em) VALUES (?, ?, ?, ?, ?, ?, 'Aguardando Confirmação', ?)",
                    (data_str, horario_escolhido, nome_cli.strip(), tel_cli.strip(), srv["nome"], srv["preco"], datetime.now().strftime("%d/%m/%Y %H:%M"))
                )
                conn.commit()
                st.success("Pré-reserva feita! Clique no botão abaixo para enviar no WhatsApp do Leonardo e confirmar.")

                msg_zap = (
                    f"Olá Leonardo! Acabei de fazer um agendamento na *{BARBEARIA}* ✂️\n"
                    f"• *Cliente:* {nome_cli}\n"
                    f"• *WhatsApp:* {tel_cli}\n"
                    f"• *Serviço:* {srv['nome']} (R$ {srv['preco']:.2f})\n"
                    f"• *Data:* {data_str} às {horario_escolhido}"
                )
                link_zap = montar_link_zap(WHATSAPP_BARBEARIA, msg_zap)
                st.link_button("📲 Enviar Agendamento no WhatsApp", link_zap, use_container_width=True)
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
        total_previsto = sum(r[5] for r in rows if r[6] not in ("Cancelado", "Bloqueado"))
        total_concluido = sum(r[5] for r in rows if r[6] == "Concluído")

        m1, m2, m3 = st.columns(3)
        m1.metric("Agendamentos do Dia", len([r for r in rows if r[6] not in ("Cancelado", "Bloqueado")]))
        m2.metric("Faturamento Previsto", f"R$ {total_previsto:.2f}")
        m3.metric("Já Recebido (Concluído)", f"R$ {total_concluido:.2f}")

        if not rows:
            st.info(f"Nenhum cliente agendado para {f_str}.")
        else:
            for r_id, hr, cli, tel, srv_n, val, stt in rows:
                with st.container(border=True):
                    st.markdown(f"**⏰ {hr}** — **{cli}** (`{tel}`)  \nServiço: **{srv_n}** • **R$ {val:.2f}** • Status: **{stt}**")
                    c_ac1, c_ac2, c_ac3 = st.columns([1.4, 1, 1])

                    zap_cli = limpar_zap(tel)
                    msg_conf = (
                        f"Olá *{cli}*! Aqui é da *{BARBEARIA}* ✂️\n"
                        f"Seu horário com *{BARBEIRO}* está *CONFIRMADO*!\n"
                        f"• *Data:* {f_str} às {hr}\n"
                        f"• *Serviço:* {srv_n} (R$ {val:.2f})\n"
                        f"Te aguardamos!"
                    )
                    link_cli = montar_link_zap(zap_cli, msg_conf)

                    if zap_cli:
                        c_ac1.link_button("📲 Confirmar no Zap", link_cli, use_container_width=True)
                    if c_ac2.button("✔️ Concluir", key=f"ok_{r_id}", use_container_width=True):
                        conn.execute("UPDATE agendamentos SET status = 'Concluído' WHERE id = ?", (r_id,))
                        conn.commit()
                        st.rerun()
                    if c_ac3.button("❌ Cancelar", key=f"del_{r_id}", use_container_width=True):
                        conn.execute("UPDATE agendamentos SET status = 'Cancelado' WHERE id = ?", (r_id,))
                        conn.commit()
                        st.rerun()

        with st.expander("🚫 Bloquear Horário (Folga / Almoço)"):
            b_hr = st.selectbox("Horário para bloquear neste dia", HORARIOS_PADRAO, key="blq_hr")
            if st.button("Bloquear Horário"):
                conn.execute("INSERT INTO agendamentos (data, horario, cliente, telefone, servico, valor, status) VALUES (?, ?, 'HORÁRIO BLOQUEADO', '-', 'Bloqueio', 0, 'Bloqueado')", (f_str, b_hr))
                conn.commit()
                st.rerun()
