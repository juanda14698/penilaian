import streamlit as st
import pandas as pd
import numpy as np

def topsis_method(df):
    weights = df.iloc[0, 1:].astype(float).values
    types = df.iloc[1, 1:].astype(str).values
    data = df.iloc[2:].copy()

    names = data.iloc[:, 0].values
    matrix = data.iloc[:, 1:].astype(float).values

    # Normalisasi matriks keputusan
    norm_matrix = matrix / np.sqrt((matrix**2).sum(axis=0))
    st.write("🔢 Matriks Normalisasi")
    st.dataframe(pd.DataFrame(norm_matrix, columns=df.columns[1:], index=names))

    # Matriks Ternormalisasi Terbobot
    weighted_matrix = norm_matrix * weights
    st.write("🧮 Matriks Ternormalisasi Terbobot")
    st.dataframe(pd.DataFrame(weighted_matrix, columns=df.columns[1:], index=names))

    # Menentukan solusi ideal positif dan negatif
    ideal_pos, ideal_neg = [], []
    for i, t in enumerate(types):
        t = t.strip().lower()
        if t == 'benefit':
            ideal_pos.append(np.max(weighted_matrix[:, i]))
            ideal_neg.append(np.min(weighted_matrix[:, i]))
        else:
            ideal_pos.append(np.min(weighted_matrix[:, i]))
            ideal_neg.append(np.max(weighted_matrix[:, i]))

    st.write("🌟 Solusi Ideal Positif:", ideal_pos)
    st.write("⚠️ Solusi Ideal Negatif:", ideal_neg)

    # Menghitung jarak ke solusi ideal
    d_pos = np.sqrt(((weighted_matrix - ideal_pos)**2).sum(axis=1))
    d_neg = np.sqrt(((weighted_matrix - ideal_neg)**2).sum(axis=1))

    st.write("📏 Jarak ke Solusi Ideal Positif:", d_pos)
    st.write("📏 Jarak ke Solusi Ideal Negatif:", d_neg)

    scores = d_neg / (d_neg + d_pos)

    result = pd.DataFrame({
        'Nama Waiter': names,
        'Skor Preferensi': scores,
    })
    # Urutkan berdasarkan Skor Preferensi menurun
    result = result.sort_values(by='Skor Preferensi', ascending=False).reset_index(drop=True)
    # Tambahkan kolom peringkat berdasarkan urutan sekarang
    result['Peringkat'] = range(1, len(result) + 1)
    return result

# ========= STREAMLIT =========
st.title("📊 Aplikasi SPK Waiter Terbaik")

uploaded_file = st.file_uploader("📥 Upload file Excel", type=["xlsx"])
if uploaded_file:
    xls = pd.ExcelFile(uploaded_file)
    sheet_names = xls.sheet_names

    method = st.selectbox("🧠 Pilih Metode:", ["TOPSIS", "ANP+TOPSIS"])

    if method == "TOPSIS":
        sheet_topsis = st.selectbox("📄 Pilih Sheet untuk TOPSIS:", sheet_names)
        df = pd.read_excel(xls, sheet_name=sheet_topsis, header=None)

        st.subheader("📋 Data Mentah")
        st.dataframe(df)

        try:
            result = topsis_method(df)
            st.success("✅ Berhasil dihitung dengan TOPSIS.")
            st.subheader("🏆 Hasil Ranking")
            st.dataframe(result)
        except Exception as e:
            st.error(f"❌ Gagal memproses data: {e}")

    elif method == "ANP+TOPSIS":
        sheet_anp = st.selectbox("📄 Pilih Sheet untuk ANP+TOPSIS:", sheet_names)
        df_anp = pd.read_excel(xls, sheet_name=sheet_anp, header=None)

        st.subheader("📋 Data ANP+TOPSIS (sementara dummy logic sama)")
        st.dataframe(df_anp)

        try:
            result_anp = topsis_method(df_anp)  # sementara kita pakai logika TOPSIS yang sama
            st.success("✅ Berhasil dihitung dengan ANP+TOPSIS.")
            st.subheader("🏆 Hasil Ranking ANP+TOPSIS")
            st.dataframe(result_anp)
        except Exception as e:
            st.error(f"❌ Gagal memproses data ANP+TOPSIS: {e}")
