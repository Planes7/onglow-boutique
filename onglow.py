import streamlit as st
import time
import random
import os # Pour créer des fichiers sur le PC

# --- CONFIGURATION ---
st.set_page_config(page_title="OnGlow | Facturation", page_icon="🧾", layout="wide")

# --- STYLE PRO ---
st.markdown("""
<style>
    .stApp { background: linear-gradient(to bottom right, #FFF5F0, #FFECEC); color: #444; }
    h1, h2 { color: #E67E6D !important; text-transform: uppercase; }
    
    .invoice-box {
        background-color: white; padding: 20px; border: 1px solid #ccc;
        font-family: 'Courier New', monospace; margin-bottom: 20px;
    }
    
    .stButton>button {
        background: #28a745; border: none; color: white; border-radius: 5px; font-weight: bold; width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# --- DONNÉES ---
if 'page' not in st.session_state: st.session_state.page = "boutique"
if 'panier' not in st.session_state: st.session_state.panier = {}

# --- FONCTION QUI CRÉE LE FICHIER FACTURE ---
def generer_facture_fichier(nom_client, article, prix, qte, total):
    date_now = time.strftime("%d/%m/%Y à %H:%M")
    num_facture = random.randint(10000, 99999)
    
    # Contenu du ticket de caisse
    contenu = f"""
    =========================================
               ONGLOW PARIS - FACTURE
    =========================================
    Date : {date_now}
    Numéro : #{num_facture}
    Client : {nom_client}
    -----------------------------------------
    DÉTAIL COMMANDE :
    Article : {article}
    Quantité : x{qte}
    Prix Unit. : {prix} EUR
    -----------------------------------------
    TOTAL RÉGLÉ : {total:.2f} EUR
    -----------------------------------------
    STATUT : PAYÉ (Carte Bancaire)
    
    Merci de votre confiance !
    Service Client : aurelie@onglow.com
    =========================================
    """
    
    # Création du fichier sur le PC
    nom_fichier = f"FACTURE_{num_facture}_{nom_client}.txt"
    with open(nom_fichier, "w", encoding="utf-8") as f:
        f.write(contenu)
    
    return nom_fichier

# --- FONCTION PANIER ---
def ajouter_panier(nom, prix, option, qte):
    total = prix * qte
    st.session_state.panier = {"article": nom, "option": option, "qte": qte, "prix_u": prix, "total": total}
    st.session_state.page = "paiement"

# --- MENU ---
with st.sidebar:
    st.title("OnGlow ✨")
    if st.button("🏠 BOUTIQUE"): st.session_state.page = "boutique"
    
    st.markdown("---")
    st.caption("ADMINISTRATION")
    if st.checkbox("Mode Admin (Aurélie)"):
        mdp = st.text_input("Mot de passe", type="password")
        if mdp == "198719":
            st.success("Connecté")
            st.metric("Caisse du jour", "1,450 €")

# ==========================================
# 1. BOUTIQUE
# ==========================================
if st.session_state.page == "boutique":
    st.title("BOUTIQUE EN LIGNE")
    
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.subheader("Sérum Éclat")
            st.write("Prix : **49.00 €**")
            q = st.number_input("Quantité", 1, 10, 1, key="q1")
            if st.button("ACHETER MAINTENANT"):
                ajouter_panier("Sérum Éclat", 49.00, "Standard", q)
                
    with c2:
        with st.container(border=True):
            st.subheader("Crème Glow")
            st.write("Prix : **35.50 €**")
            q = st.number_input("Quantité", 1, 10, 1, key="q2")
            if st.button("ACHETER MAINTENANT", key="b2"):
                ajouter_panier("Crème Glow", 35.50, "Peau Sèche", q)

# ==========================================
# 2. PAIEMENT & CRÉATION FICHIER
# ==========================================
elif st.session_state.page == "paiement":
    p = st.session_state.panier
    
    col_g, col_d = st.columns([1, 1])
    
    with col_g:
        st.subheader("💳 PAIEMENT SÉCURISÉ")
        st.info("Aucun prélèvement réel ne sera effectué (Mode Test).")
        
        nom_client = st.text_input("Nom du titulaire de la carte", placeholder="Noah Myers")
        num_cb = st.text_input("Numéro Carte", placeholder="4970 ....")
        date_cb = st.text_input("Date Exp", placeholder="MM/AA")
        cvv = st.text_input("CVV", type="password", max_chars=3)
        
        st.markdown("---")
        
        if st.button(f"PAYER {p['total']:.2f} €"):
            if nom_client and num_cb and date_cb and cvv:
                with st.spinner("Transaction bancaire en cours..."):
                    time.sleep(2)
                
                # --- C'EST ICI QUE LA MAGIE OPÈRE ---
                # Le code crée un vrai fichier sur ton PC
                fichier_cree = generer_facture_fichier(nom_client, p['article'], p['prix_u'], p['qte'], p['total'])
                
                st.session_state.last_invoice = fichier_cree
                st.session_state.page = "succes"
                st.rerun()
            else:
                st.error("Veuillez remplir les informations bancaires.")

    with col_d:
        st.markdown(f"""
        <div class="invoice-box">
            <h4>RÉCAPITULATIF</h4>
            <p>Produit : {p['article']}</p>
            <p>Quantité : {p['qte']}</p>
            <hr>
            <h3>TOTAL : {p['total']:.2f} €</h3>
        </div>
        """, unsafe_allow_html=True)

# ==========================================
# 3. SUCCÈS & PREUVE
# ==========================================
elif st.session_state.page == "succes":
    st.markdown("<br>", unsafe_allow_html=True)
    st.success("✅ PAIEMENT VALIDÉ !")
    st.balloons()
    
    fichier = st.session_state.last_invoice
    
    st.markdown(f"""
    ### 📂 DOCUMENT GÉNÉRÉ
    Une facture officielle a été créée directement dans votre dossier `OnGlow_Site`.
    
    **Nom du fichier :** `{fichier}`
    """)
    
    st.info("💡 Allez voir dans le dossier, ouvrez le fichier texte, c'est votre preuve d'achat !")
    
    if st.button("RETOUR BOUTIQUE"):
        st.session_state.page = "boutique"
        st.rerun()