import yfinance as yf
import pandas as pd
import os

import os
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC



"""
    Info :
    - Input Data saham 
    - Periode 3 tahun
"""

"""
    Aturan:
    1. Hapus duplikat date
    2. Overwrite ke data lama
    3. Urutin berdasarkan tanggal
"""
def historical_price(Code_Saham):
    path_csv = f"../../database/{Code_Saham}.csv"
    saham = yf.download(Code_Saham, period="3y", interval="1d")
    # Fix multi-index header
    saham.columns = [col[0] if isinstance(col, tuple) else col for col in saham.columns]

    # Jadikan Date kolom biasa
    saham.reset_index(inplace=True)

    # Convert ke datetime
    saham["Date"] = pd.to_datetime(saham["Date"])

    # 1. kalau file sudah ada → gabung ( Overwrite )

    if os.path.exists(path_csv):
        old = pd.read_csv(path_csv)
        # samakan format Date
        old["Date"] = pd.to_datetime(old["Date"])
        # concat
        df = pd.concat([old, saham])
        
        # 2. hapus duplicate berdasarkan Date
        df = df.drop_duplicates(subset="Date", keep="last")

        # 3. urutkan
        df = df.sort_values(by="Date").reset_index(drop=True)

    else:
        df = saham

    # simpan (overwrite tapi isinya sudah gabungan)
    df.to_csv(path_csv, index=False)
    return df


# # Contoh Pemanggilan
# data = historical_price("BBCA.JK")

# data.dtypes


# ====== MAPPING URL ======
TARGET_URL = {
    "Barang-Konsumen-Primer": {
        "Perdagangan Ritel Barang Primer": "https://stockbit.com/sector/barang-konsumen-primer/perdagangan-ritel-barang-primer",
        "Makanan-Minuman": "https://stockbit.com/sector/barang-konsumen-primer/makanan-minuman",
        "Produk-Rumah-Tangga-Tidak-Tahan-Lama": "https://stockbit.com/sector/barang-konsumen-primer/produk-rumah-tangga-tidak-tahan-lama",
        "Rokok": "https://stockbit.com/sector/barang-konsumen-primer/rokok"
    },
    "Keuangan": {
        "Asuransi": "https://stockbit.com/sector/keuangan/asuransi",
        "jasa-pembiayaan": "https://stockbit.com/sector/keuangan/jasa-pembiayaan",
        "Bank": "https://stockbit.com/sector/keuangan/bank",
        "jasa-investasi": "https://stockbit.com/sector/keuangan/jasa-investasi",
        "holding-investasi": "https://stockbit.com/sector/keuangan/perusahaan-holding-investasi"
    },
    "Barang-Konsumen-NonPrimer": {
        "media-hiburan": "https://stockbit.com/sector/barang-konsumen-non-primer/media-hiburan",
        "perdagangan-ritel": "https://stockbit.com/sector/barang-konsumen-non-primer/perdagangan-ritel",
        "pakaian-barang-mewah": "https://stockbit.com/sector/barang-konsumen-non-primer/pakaian-barang-mewah",
        "Komponen-Otomotif": "https://stockbit.com/sector/barang-konsumen-non-primer/otomotif-komponen-otomotif",
        "Barang-Rekreasi": "https://stockbit.com/sector/barang-konsumen-non-primer/barang-rekreasi",
        "Barang-Rumah-Tangga": "https://stockbit.com/sector/barang-konsumen-non-primer/barang-rumah-tangga",
        "Jasa-Konsumen": "https://stockbit.com/sector/barang-konsumen-non-primer/Jasa-konsumen"
    },
    "Energi": {
        "Minyak-Gas-BatuBara": "https://stockbit.com/sector/energi/minyak-gas-batu-bara",
        "Energi-Alternatif": "https://stockbit.com/sector/energi/energi-alternatif"
    },
    "Teknologi": {
        "Hardware": "https://stockbit.com/sector/teknologi/perangkat-keras-peralatan-teknologi"
    },
    "Kesehatan": {
        "Farmasi-Riset": "https://stockbit.com/sector/delisted-stock/farmasi-riset-kesehatan"
    },
    "Properti": {
        "Properti-RealEstate": "https://stockbit.com/sector/properti-real-estat/properti-dan-real-estate"
    },
    "Barang-Baku": {
        "Barang-Baku": "https://stockbit.com/sector/barang-baku/barang-baku"
    },
    "Perindustrian": {
        "Perusahaan-Holding": "https://stockbit.com/sector/Perindustrian/perusahaan-holding-multi-sektor",
        "Barang-Perindustrian": "https://stockbit.com/sector/Perindustrian/barang-perindustrian"
    },
    "Transportasi": {
        "Transportasi": "https://stockbit.com/sector/transportasi-logistik/transportasi",
        "Logistik": "https://stockbit.com/sector/transportasi-logistik/logistik-pengantaran"
    }
}


def _get_driver(webdriver_path: str, profile_dir: str = r"D:\Tools\selenium_edge_profile") -> webdriver.Edge:
    """
    Inisialisasi Edge WebDriver.
    
    Args:
        webdriver_path: Path ke msedgedriver.exe
        profile_dir: Path ke folder profil Edge untuk session login
    """
    options = Options()
    options.add_argument(f"user-data-dir={profile_dir}")
    options.add_argument("profile-directory=Stockbit")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    service = Service(executable_path=webdriver_path)
    driver = webdriver.Edge(service=service, options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    return driver


def _check_login(driver: webdriver.Edge, wait: WebDriverWait) -> None:
    """Cek dan handle login ke Stockbit."""
    driver.get("https://stockbit.com/login")
    time.sleep(3)

    try:
        login_button = wait.until(EC.presence_of_element_located((By.ID, "google-login-button")))
        login_button.click()
        time.sleep(2)
    except Exception:
        print("Sepertinya sudah login")


def _scrape_sektor(
    driver: webdriver.Edge,
    wait: WebDriverWait,
    sektor: str,
    sub_sektor: str,
    url: str,
    log_func=None
) -> list[dict]:
    """
    Scrape satu sub-sektor dan kembalikan list data perusahaan.

    Args:
        log_func: Optional callback untuk logging (misal st.write untuk Streamlit)
    """
    data = []

    try:
        driver.get(url)
        wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a[href^="/symbol/"]'))
        )

        all_links = driver.find_elements(
            By.CSS_SELECTOR, 'div.ant-table-container tbody a[href^="/symbol/"]'
        )

        for el in all_links:
            ticker = el.text.strip()
            link = el.get_attribute("href") or ""
            data.append({
                "Sektor": sektor,
                "Sub_Sektor": sub_sektor,
                "Ticker": ticker,
                "Ticker_YF": f"{ticker}.JK",
                "Link": link
            })

        msg = f"✓ {sub_sektor}: {len(all_links)} perusahaan"
        print(msg)
        if log_func:
            log_func(msg)

        time.sleep(2)

    except Exception as e:
        msg = f"✗ Error di {sub_sektor}: {str(e)}"
        print(msg)
        if log_func:
            log_func(msg)

    return data


def run_scraper(
    webdriver_path: str = None,
    profile_dir: str = r"D:\Tools\selenium_edge_profile",
    output_path: str = None,
    log_func=None
) -> pd.DataFrame:
    """
    Jalankan scraper Stockbit dan kembalikan DataFrame hasil scraping.

    Args:
        webdriver_path : Path ke msedgedriver.exe. Default: cari di folder root project.
        profile_dir    : Path ke folder profil Edge untuk session login.
        output_path    : Path untuk simpan CSV. Jika None, tidak disimpan otomatis.
        log_func       : Optional callback untuk logging per sub-sektor,
                         contoh: st.write (untuk Streamlit) atau print.

    Returns:
        pd.DataFrame berisi kolom: Sektor, Sub_Sektor, Ticker, Ticker_YF, Link
    
    Contoh pemakaian di Streamlit:
        from utils.scraper import run_scraper

        if st.button("Jalankan Scraper"):
            with st.spinner("Sedang scraping..."):
                df = run_scraper(log_func=st.write)
            st.success(f"Selesai! Total: {len(df)} perusahaan")
            st.dataframe(df)
    """
    # Tentukan path webdriver
    if webdriver_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        webdriver_path = os.path.join(base_dir, "..", "msedgedriver.exe")

    driver = _get_driver(webdriver_path, profile_dir)
    wait = WebDriverWait(driver, 5)
    all_data = []

    try:
        _check_login(driver, wait)

        for sektor, sub_sektor_dict in TARGET_URL.items():
            if log_func:
                log_func(f"**Sektor: {sektor}**")
            print(f"\n{'='*50}\nSektor: {sektor}\n{'='*50}")

            for sub_sektor, url in sub_sektor_dict.items():
                hasil = _scrape_sektor(driver, wait, sektor, sub_sektor, url, log_func)
                all_data.extend(hasil)

    finally:
        driver.quit()

    df = pd.DataFrame(all_data)

    # Simpan ke CSV kalau output_path diberikan
    if output_path and not df.empty:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False, encoding="utf-8-sig")
        print(f"\n✓ Disimpan ke: {output_path}")
        print(f"✓ Total perusahaan: {len(df)}")

    return df



