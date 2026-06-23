import streamlit as st
import pandas as pd

from sbox_generator import generate_sbox
from evaluation import evaluate_sbox
from sbox_loader import load_sbox

st.set_page_config(
    page_title="S-Box GF(2^8)",
    page_icon="🧩",
    layout="wide"
)

st.markdown("""
<style>
.stApp{
background-color:#F8FBFF;
}

.hero{
background:linear-gradient(135deg,#0D6EFD,#4EA8FF);
padding:40px;
border-radius:20px;
color:white;
text-align:center;
margin-bottom:20px;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🧩 Menu")

menu = st.sidebar.radio(
    "Pilih Halaman",
    [
        "Home",
        "Generate S-Box",
        "Evaluasi S-Box",
        "Tentang Metode"
    ]
)

if menu == "Home":

    st.markdown("""
    <div class='hero'>
    <h1>Aplikasi Konstruksi dan Evaluasi S-Box GF(2⁸)</h1>
    <p>Metode Aljabar (AES S-Box)</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("""
    Aplikasi ini digunakan untuk menampilkan konstruksi S-Box GF(2⁸)
    dan mengevaluasi kualitasnya menggunakan parameter:

    - Nonlinearity (NL)
    - Strict Avalanche Criterion (SAC)
    - Bit Independence Criterion Nonlinearity (BIC-NL)
    - Bit Independence Criterion SAC (BIC-SAC)
    - Linear Approximation Probability (LAP)
    - Differential Approximation Probability (DAP)
    """)

elif menu == "Generate S-Box":

    st.title("🧩 Generate S-Box")

    sbox_choice = st.selectbox(
        "Pilih S-Box",
        ["A0", "A6", "A8"]
    )

    if st.button("Generate"):

        sbox = load_sbox(sbox_choice)

        hex_sbox = [[f"{value:02X}" for value in row] for row in sbox]

        df = pd.DataFrame(
            hex_sbox,
            columns=[f"{i:X}" for i in range(16)],
            index=[f"{i:X}" for i in range(16)]
        )

        st.success(f"S-Box {sbox_choice} berhasil dibangkitkan.")

        st.dataframe(df, use_container_width=True)

elif menu == "Evaluasi S-Box":

    st.title("📊 Evaluasi S-Box")

    sbox_choice = st.selectbox(
        "Pilih S-Box yang akan dievaluasi",
        ["A0", "A6", "A8"]
    )

    if st.button("Jalankan Evaluasi"):

        sbox = load_sbox(sbox_choice)
        hasil = evaluate_sbox(sbox)

        st.success(f"Hasil evaluasi S-Box {sbox_choice}")

        c1, c2, c3 = st.columns(3)
        c1.metric("NL", int(hasil["NL"]))
        c2.metric("SAC", round(hasil["SAC"], 6))
        c3.metric("BIC-NL", int(hasil["BIC-NL"]))

        c4, c5, c6 = st.columns(3)
        c4.metric("BIC-SAC", round(hasil["BIC-SAC"], 6))
        c5.metric("LAP", round(hasil["LAP"], 6))
        c6.metric("DAP", round(hasil["DAP"], 6))

        st.subheader("Detail NL per Boolean Function")

        df_nl = pd.DataFrame({
            "Boolean Function": [f"f{i}" for i in range(8)],
            "NL": hasil["NL Detail"]
        })

        st.dataframe(df_nl, use_container_width=True)

        st.subheader("Detail BIC-NL dan BIC-SAC per Pasangan Bit")

        pairs = []
        for i in range(8):
            for j in range(i + 1, 8):
                pairs.append(f"f{i} XOR f{j}")

        df_bic = pd.DataFrame({
            "Pasangan Boolean Function": pairs,
            "BIC-NL": hasil["BIC-NL Detail"],
            "BIC-SAC": hasil["BIC-SAC Detail"]
        })

        st.dataframe(df_bic, use_container_width=True)

elif menu == "Tentang Metode":

    st.title("📘 Tentang Metode")

    st.write("""
    S-Box dibangun menggunakan pendekatan aljabar yang digunakan pada AES.

    Langkah konstruksi:

    1. Invers multiplikatif pada GF(2⁸)
    2. Transformasi affine
    3. Pembentukan S-Box 16×16

    Evaluasi dilakukan menggunakan:
    NL, SAC, BIC-NL, BIC-SAC, LAP dan DAP.
    """)