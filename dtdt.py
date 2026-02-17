import streamlit as st
from datetime import date

# --- CONFIGURATION ---
st.set_page_config(page_title="DoubleTree Nexus | Command Center", layout="wide")

# --- INITIALISATION DE LA MÉMOIRE ---
if 'losses' not in st.session_state:
    st.session_state.losses = []
if 'complaints' not in st.session_state:
    st.session_state.complaints = []

# --- STYLE CSS ---
st.markdown("""
    <style>
    [data-testid="stMetricValue"] { color: #003B5C; font-weight: bold; }
    .summary-box { background-color: #f1f3f6; padding: 15px; border-radius: 10px; border-left: 5px solid #003B5C; margin-bottom: 20px; }
    .complaint-box { padding: 15px; border-radius: 10px; border: 1px solid #ddd; background: #fff; margin-bottom: 10px; box-shadow: 2px 2px 5px rgba(0,0,0,0.05); }
    .conf-badge { background-color: #003B5C; color: white; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; }
    .status-resolu { color: #006100; background: #C6EFCE; padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: bold; }
    .status-progres { color: #9C5700; background: #FFEB9C; padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: bold; }
    .status-direction { color: #9C0006; background: #FFC7CE; padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    
    st.subheader("📅 Archivage")
    report_date = st.date_input("Date du rapport", date.today())
    
    # --- SECTION MÉTRIQUES DU JOUR ---
    with st.expander("📊 État de l'Hôtel", expanded=True):
        occ_val = st.number_input("Occupancy %", 0.0, 100.0, 72.9)
        adr_val = st.number_input("ADR ($)", value=208.56)
        arr_val = st.number_input("Arrivals", value=0)
        dep_val = st.number_input("Departures", value=0)
        inh_val = st.number_input("In-House (Pax)", value=0)
        rm_occ_val = st.number_input("Rooms Occupied", value=0)
        du_val = st.number_input("Day Use", value=0)

    st.divider()
    st.subheader("🛑 Log de Perte")
    with st.form("loss_form", clear_on_submit=True):
        l_type = st.selectbox("Type", ["No-Show", "Annulation"])
        l_qty = st.number_input("Quantité", min_value=1, value=1)
        l_reason = st.text_input("Raison / Justification")
        if st.form_submit_button("Inscrire la perte"):
            st.session_state.losses.append({
                "type": l_type, "qty": l_qty, "reason": l_reason, "impact": l_qty * adr_val
            })
            st.rerun()

    st.subheader("📝 Log de Plainte")
    with st.form("comp_form", clear_on_submit=True):
        c_room = st.text_input("Chambre / Nom")
        c_conf = st.text_input("N° Confirmation")
        c_shift = st.selectbox("Shift", ["AM", "PM", "Night"])
        c_status = st.selectbox("Statut", ["Résolu", "En Progrès", "Transmis à la haute direction"])
        c_issue = st.text_area("Problème")
        c_action = st.text_input("Action prise")
        c_email = st.radio("Email envoyé ?", ["OUI", "NON"], horizontal=True)
        if st.form_submit_button("Inscrire la plainte"):
            if c_room:
                st.session_state.complaints.append({
                    "room": c_room, "conf": c_conf, "shift": c_shift, 
                    "status": c_status, "issue": c_issue, "action": c_action, "email": c_email
                })
                st.rerun()
    
    st.divider()
    if st.button("🗑️ Reset Complet (Vider la mémoire)"):
        st.session_state.losses = []
        st.session_state.complaints = []
        st.rerun()

# --- AFFICHAGE PRINCIPAL ---
st.title("🏨 DoubleTree Nexus Command Center")
st.write(f"### Rapport Opérationnel du {report_date.strftime('%d %B %Y')}")

# --- AFFICHAGE DES 7 KPIs ---
st.markdown('<div class="metric-row">', unsafe_allow_html=True)
m1, m2, m3, m4, m5, m6, m7 = st.columns(7)
m1.metric("Occupancy", f"{occ_val}%")
m2.metric("ADR", f"${adr_val:,.2f}")
m3.metric("Arrivals", arr_val)
m4.metric("Departures", dep_val)
m5.metric("In-House", inh_val)
m6.metric("Rooms Occ.", rm_occ_val)
m7.metric("Day Use", du_val)
st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# --- SECTION : PERTES ---
st.subheader("🛑 SUIVI DÉTAILLÉ DES PERTES")
total_ns = sum(item['qty'] for item in st.session_state.losses if item['type'] == "No-Show")
total_ann = sum(item['qty'] for item in st.session_state.losses if item['type'] == "Annulation")
total_impact = sum(item['impact'] for item in st.session_state.losses)

st.markdown(f'<div class="summary-box">Total No-Shows : <b>{total_ns}</b> | Total Annulations : <b>{total_ann}</b> | Impact : <b>${total_impact:,.2f}</b></div>', unsafe_allow_html=True)

if st.session_state.losses:
    for i, loss in enumerate(st.session_state.losses):
        r1, r2, r3, r4, r5 = st.columns([1, 0.5, 3, 1, 0.5])
        r1.write(f"**{loss['type']}**"); r2.write(loss['qty']); r3.write(loss['reason']); r4.write(f"${loss['impact']:,.2f}")
        if r5.button("❌", key=f"del_l_{i}"):
            st.session_state.losses.pop(i)
            st.rerun()

st.divider()

# --- SECTION : PLAINTES ---
st.subheader("🗣️ JOURNAL DES PLAINTES")
s_am, s_pm, s_night = st.columns(3)

def show_complaints(name, col):
    with col:
        st.info(f"**{name} SHIFT**")
        for i, c in enumerate(st.session_state.complaints):
            if c['shift'] == name:
                # SÉCURITÉ : On vérifie si 'status' existe pour éviter le crash
                current_status = c.get('status', 'En Progrès')
                
                mail_color = "#C6EFCE" if c['email'] == "OUI" else "#FFC7CE"
                status_class = "status-resolu" if current_status == "Résolu" else "status-progres" if current_status == "En Progrès" else "status-direction"
                
                st.markdown(f"""
                    <div class='complaint-box'>
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px;">
                            <b>Chambre {c['room']}</b>
                            <span class='conf-badge'>#{c.get('conf', 'N/A')}</span>
                        </div>
                        <div style="margin-bottom: 10px;">
                            <span class='{status_class}'>{current_status.upper()}</span>
                        </div>
                        <small><i>{c['issue']}</i></small><br>
                        <hr style="margin:8px 0;">
                        <b>Action:</b> {c['action']}<br>
                        <div style='background:{mail_color}; padding:2px 5px; border-radius:3px; font-size:10px; margin-top:5px; display:inline-block;'>EMAIL: {c['email']}</div>
                    </div>
                """, unsafe_allow_html=True)
                if st.button(f"Supprimer", key=f"del_c_{i}"):
                    st.session_state.complaints.pop(i)
                    st.rerun()

show_complaints("AM", s_am)
show_complaints("PM", s_pm)
show_complaints("Night", s_night)