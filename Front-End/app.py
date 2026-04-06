import pandas as pd
import streamlit as st
from numpy.random import default_rng as rng

df = pd.read_csv(".././Back-End/Schema_Harga/Price_Dataset/bbca.csv")
df = df[["Date", "Close"]]

st.line_chart(df, x="Date", y="Close")



