import datetime
import os
import joblib
import pandas as pd
import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))
st.set_page_config(page_title="Estimasi Energi", page_icon="⚡")


@st.cache_resource
def load_model():
    return joblib.load(os.path.join(BASE, "model_terbaik.pkl"))


st.title("⚡ Estimasi Konsumsi Energi Industri Baja")
st.caption("Estimasi pemakaian listrik per interval 15 menit.")
try:
    model = load_model()
except Exception as e:
    st.error(f"Gagal memuat model: {e}")
    st.stop()

st.info("Isi dengan hasil pengukuran aktual. Angka awal hanya contoh.")
c1, c2 = st.columns(2)
tanggal = c1.date_input("Tanggal", datetime.date(2018, 6, 1))
jam = c2.time_input("Jam", datetime.time(10, 0), step=900)
load = st.selectbox("Jenis beban", ["Light_Load", "Medium_Load", "Maximum_Load"])
lag_kvarh = c1.number_input("Energi reaktif lagging [kVArh]", 0.0, 100.0, 13.0)
lead_kvarh = c2.number_input("Energi reaktif leading [kVArh]", 0.0, 30.0, 0.0)
lag_pf = c1.number_input("Faktor daya lagging [%]", 0.0, 100.0, 80.0)
lead_pf = c2.number_input("Faktor daya leading [%]", 0.0, 100.0, 100.0)

if st.button("Estimasi", type="primary"):
    X = pd.DataFrame([{
        "Lagging_Current_Reactive.Power_kVarh": lag_kvarh,
        "Leading_Current_Reactive_Power_kVarh": lead_kvarh,
        "Lagging_Current_Power_Factor": lag_pf,
        "Leading_Current_Power_Factor": lead_pf,
        "NSM": jam.hour * 3600 + jam.minute * 60,
        "WeekStatus": "Weekend" if tanggal.weekday() >= 5 else "Weekday",
        "Day_of_week": tanggal.strftime("%A"),
        "Load_Type": load,
        "month": tanggal.month,
    }])
    st.metric("Estimasi pemakaian", f"{model.predict(X)[0]:.2f} kWh")
