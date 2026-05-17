import streamlit as st
import pandas as pd

# Load Data Perusahaan
Dataset = pd.read_csv("database/Perusahaan.csv")



# Baris 1
Kolom_Search1, Kolom_Search2 = st.columns([1, 1])
with Kolom_Search1:
    with st.container():
        search1 = st.text_input("Cari Perusahaan", placeholder="Ketik Disini....")
        search1 = search1.upper()


# Baris 2
pilihan = st.selectbox(
    "Pilih Kategori",
    options=["All"] + Dataset["Sektor"].unique().tolist()
)

st.write(f"Dipilih: {pilihan}")
st.write(f"Search: {search1}")

# Filter
filtered = Dataset.copy()


if pilihan != "All":
    filtered = filtered[filtered["Sektor"] == pilihan]

if search1:
    filtered = filtered[filtered["Ticker"].str.contains(search1, case=False, na=False)]

for index, row in filtered.iterrows():
    with st.container(border=True):
        kategori1, kategori2 = st.columns([1, 1])

        with kategori1:
            st.subheader(row['Ticker'])
            st.write(f"Sektor: {row['Sektor']}")
            st.write(f"Sub Sektor: {row['Sub_Sektor']}")


        with kategori2:
            st.link_button("Lihat Detail", row['Link'])

