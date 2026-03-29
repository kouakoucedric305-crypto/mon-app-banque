import streamlit as st
import pandas as pd
from datetime import datetime
import random

# --- CONFIGURATION ET STYLE ---
st.set_page_config(page_title="Cedric Bank Pro", page_icon="💳", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    [data-testid="stMetricValue"] { color: #00FFA3 !important; font-size: 30px; }
    div.stButton > button:first-child {
        background-color: #6200EA; color: white; border-radius: 8px; border: none;
        transition: 0.3s; width: 100%;
    }
    div.stButton > button:first-child:hover { background-color: #00FFA3; color: black; }
    .stSidebar { background-color: #161B22; }
    </style>
    """, unsafe_allow_html=True)

# --- FONCTIONS SYSTÈME ---
def generer_iban():
    suite = "".join([str(random.randint(0, 9)) for _ in range(20)])
    return f"FR76 {suite[:4]} {suite[4:8]} {suite[8:12]} {suite[12:16]} {suite[16:]}"

def salutation(nom):
    heure = datetime.now().hour
    if heure < 12: return f" Bonjour, {nom.capitalize()}"
    elif heure < 18: return f" Bon après-midi, {nom.capitalize()}"
    else: return f" Bonsoir, {nom.capitalize()}"

def ajouter_notification(message):
    st.session_state.session["notifications"].append({
        "heure": datetime.now().strftime("%H:%M"),
        "texte": message
    })

def ajouter_transaction(utilisateur, compte, type_op, montant, detail=""):
    nouvelle_transac = {
        "Date": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "Type": type_op,
        "Détail": detail,
        "Montant": f"{montant:,.2f} €",
        "Solde": f"{st.session_state.db_soldes[utilisateur][compte]:,.2f} €"
    }
    st.session_state.db_transactions[utilisateur][compte].insert(0, nouvelle_transac)
    # On ajoute aussi une notification système
    ajouter_notification(f"{type_op}: {montant:,.2f} € ({compte})")

# --- INITIALISATION ---
if "db_comptes" not in st.session_state:
    st.session_state.db_comptes = {
        "cedric": {"password": "abcd", "avatar": "https://www.w3schools.com/howto/img_avatar.png", "question": "Ville", "reponse": "Abidjan", "iban": generer_iban()},
        "alice": {"password": "1234", "avatar": "https://www.w3schools.com/howto/img_avatar2.png", "question": "Chat", "reponse": "Miaou", "iban": generer_iban()}
    }
if "db_soldes" not in st.session_state:
    st.session_state.db_soldes = {"cedric": {"Courant": 1500.0, "Épargne": 5000.0}, "alice": {"Courant": 800.0, "Épargne": 2000.0}}
if "db_transactions" not in st.session_state:
    st.session_state.db_transactions = {"cedric": {"Courant": [], "Épargne": []}, "alice": {"Courant": [], "Épargne": []}}
if "session" not in st.session_state:
    st.session_state.session = {"connecte": False, "utilisateur": None, "notifications": []}

# --- ÉCRAN DE CONNEXION ---
if not st.session_state.session["connecte"]:
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("<h1 style='text-align: center;'>🏦 Banque Cedric</h1>", unsafe_allow_html=True)
        t_log, t_reg = st.tabs(["🔐 Connexion", "📝 Créer un compte"])
        
        with t_log:
            u_in = st.text_input("Identifiant", key="l_u").lower()
            p_in = st.text_input("Mot de passe", type="password", key="l_p")
            c_b1, c_b2 = st.columns(2)
            with c_b1:
                if st.button("Se connecter", key="btn_login"):
                    if u_in in st.session_state.db_comptes and st.session_state.db_comptes[u_in]["password"] == p_in:
                        st.session_state.session["connecte"], st.session_state.session["utilisateur"] = True, u_in
                        st.rerun()
                    else: st.error("Identifiants incorrects.")
            with c_b2:
                if st.button("Mot de passe oublié ?", key="btn_forgot"): st.session_state.forgot = True
            
            if st.session_state.get("forgot", False):
                st.divider()
                f_u = st.text_input("Identifiant", key="f_u").lower()
                if f_u in st.session_state.db_comptes:
                    st.write(f"Question : {st.session_state.db_comptes[f_u]['question']}")
                    f_a = st.text_input("Réponse", key="f_a")
                    f_np = st.text_input("Nouveau mot de passe", type="password", key="f_np")
                    if st.button("Valider", key="btn_reset"):
                        if f_a.lower() == st.session_state.db_comptes[f_u]["reponse"].lower():
                            st.session_state.db_comptes[f_u]["password"] = f_np
                            st.success("C'est fait !")
                            st.session_state.forgot = False
                        else: st.error("Faux.")

        with t_reg:
            r_u = st.text_input("Identifiant désiré", key="r_u").lower()
            r_p = st.text_input("Mot de passe", type="password", key="r_p")
            r_q = st.text_input("Question de sécurité", key="r_q")
            r_re = st.text_input("Réponse", key="r_re")
            if st.button("Créer mon compte", key="btn_reg"):
                if r_u and r_p:
                    iban_new = generer_iban()
                    st.session_state.db_comptes[r_u] = {"password": r_p, "avatar": "https://www.w3schools.com/howto/img_avatar.png", "question": r_q, "reponse": r_re, "iban": iban_new}
                    st.session_state.db_soldes[r_u] = {"Courant": 100.0, "Épargne": 0.0}
                    st.session_state.db_transactions[r_u] = {"Courant": [], "Épargne": []}
                    st.success(f"Bienvenue ! IBAN : {iban_new}")
                else: st.warning("Remplissez tout.")

# --- ESPACE CLIENT ---
else:
    user = st.session_state.session["utilisateur"]
    notifs = st.session_state.session["notifications"]

    # --- HEADER AVEC SALUTATION ET CLOCHE ---
    head_col1, head_col2 = st.columns([4, 1])
    with head_col1:
        st.write(f"## {salutation(user)}")
    with head_col2:
        label_cloche = f"🔔 ({len(notifs)})" if notifs else "🔔"
        with st.popover(label_cloche):
            st.write("### Vos Notifications")
            if not notifs:
                st.write("Aucune nouvelle notification.")
            else:
                for n in reversed(notifs):
                    st.write(f"**[{n['heure']}]** {n['texte']}")
                if st.button("Effacer tout"):
                    st.session_state.session["notifications"] = []
                    st.rerun()

    with st.sidebar:
        st.image(st.session_state.db_comptes[user]["avatar"], width=80)
        st.write(f"### {user.capitalize()}")
        st.code(f"{st.session_state.db_comptes[user]['iban']}", language="text")
        menu = st.radio("Navigation", ["🏠 Accueil", "💸 Virements", "📊 Historique"])
        st.divider()
        if st.button("Se déconnecter"):
            st.session_state.session["connecte"] = False
            st.session_state.session["notifications"] = []
            st.rerun()

    if menu == "🏠 Accueil":
        st.title("Mes Comptes")
        c1, c2 = st.columns(2)
        c1.metric("Compte Courant", f"{st.session_state.db_soldes[user]['Courant']:,.2f} €")
        c2.metric("Livret Épargne", f"{st.session_state.db_soldes[user]['Épargne']:,.2f} €")
        
        st.divider()
        st.subheader("⚡ Opération Rapide")
        with st.container(border=True):
            col_a, col_b, col_c = st.columns(3)
            with col_a: c_op = st.selectbox("Compte", ["Courant", "Épargne"], key="main_c")
            with col_b: t_op = st.radio("Action", ["Dépôt", "Retrait"], horizontal=True, key="main_t")
            with col_c: m_op = st.number_input("Montant (€)", min_value=1.0, step=10.0, key="main_m")
            
            if st.button("Exécuter", key="btn_main"):
                if t_op == "Retrait" and st.session_state.db_soldes[user][c_op] < m_op:
                    st.error("Fonds insuffisants.")
                else:
                    v = m_op if t_op == "Dépôt" else -m_op
                    st.session_state.db_soldes[user][c_op] += v
                    ajouter_transaction(user, c_op, t_op, v, "Guichet automatique")
                    st.rerun()

    elif menu == "💸 Virements":
        st.title("Virements")
        v_tab1, v_tab2 = st.tabs(["🔄 Entre mes comptes", "👥 Vers un tiers (IBAN)"])
        
        with v_tab1:
            m_v = st.number_input("Montant (€)", min_value=1.0, key="v_i_m")
            sens = st.selectbox("Direction", ["Courant vers Épargne", "Épargne vers Courant"], key="v_i_s")
            if st.button("Confirmer", key="v_i_b"):
                src = "Courant" if "Courant" in sens else "Épargne"
                dst = "Épargne" if src == "Courant" else "Courant"
                if st.session_state.db_soldes[user][src] >= m_v:
                    st.session_state.db_soldes[user][src] -= m_v
                    st.session_state.db_soldes[user][dst] += m_v
                    ajouter_transaction(user, src, "Virement Interne", -m_v, f"Vers {dst}")
                    ajouter_transaction(user, dst, "Virement Interne", m_v, f"Depuis {src}")
                    st.success("Transfert effectué !")
                    st.rerun()

        with v_tab2:
            d_nom = st.text_input("Bénéficiaire", key="v_e_n")
            d_iban = st.text_input("IBAN", key="v_e_i").replace(" ", "")
            d_m = st.number_input("Montant (€)", min_value=1.0, key="v_e_m")
            if st.button("Envoyer", key="v_e_b"):
                if st.session_state.db_soldes[user]["Courant"] >= d_m:
                    st.session_state.db_soldes[user]["Courant"] -= d_m
                    ajouter_transaction(user, "Courant", "Virement Sortant", -d_m, f"À: {d_nom}")
                    
                    # Crédit si client interne
                    dest_u = next((u for u, info in st.session_state.db_comptes.items() if info["iban"].replace(" ", "") == d_iban), None)
                    if dest_u:
                        st.session_state.db_soldes[dest_u]["Courant"] += d_m
                        # Note: Dans une vraie app, on gérerait l'historique du destinataire ici aussi
                    st.balloons()
                    st.rerun()
                else: st.error("Solde insuffisant.")

    elif menu == "📊 Historique":
        st.title("Historique")
        h_c, h_e = st.tabs(["Courant", "Épargne"])
        with h_c:
            df_c = pd.DataFrame(st.session_state.db_transactions[user]["Courant"])
            if not df_c.empty: st.table(df_c)
            else: st.info("Vide.")
        with h_e:
            df_e = pd.DataFrame(st.session_state.db_transactions[user]["Épargne"])
            if not df_e.empty: st.table(df_e)
            else: st.info("Vide.")