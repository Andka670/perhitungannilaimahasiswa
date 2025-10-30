import streamlit as st
import pandas as pd
from supabase import create_client, Client
import altair as alt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io



# -------------------------------
# KONFIGURASI SUPABASE
# -------------------------------
# Ganti dengan URL dan KEY dari proyek kamu di https://supabase.com
SUPABASE_URL = "https://jrcudsqqajbtjbnjywri.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImpyY3Vkc3FxYWpidGpibmp5d3JpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjE3OTQzODcsImV4cCI6MjA3NzM3MDM4N30.032JOyKu-OLq-rZfVT3_Xq8A0NalowNwbTRkHkjwXHk"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# -------------------------------
# KONFIGURASI HALAMAN
# -------------------------------
st.set_page_config(page_title="Aplikasi Nilai Mahasiswa", layout="wide", page_icon="📘")

# -------------------------------
# CSS Styling dengan Background
# -------------------------------
st.markdown("""
    <style>
    /* Background gradasi */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #dbeafe 0%, #f0f9ff 100%);
        background-attachment: fixed;
    }

    /* Kotak utama transparan */
    [data-testid="stMainBlockContainer"] {
        background-color: rgba(255, 255, 255, 0.85);
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        backdrop-filter: blur(8px);
    }

    /* Sidebar dengan gradasi lembut */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #4F8BF9 0%, #6fa8ff 100%);
        color: white;
    }
    [data-testid="stSidebar"] * {
        color: white !important;
    }

    /* Judul */
    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #1E40AF;
        text-align: center;
        margin-bottom: 0.2em;
        text-shadow: 2px 2px 4px rgba(79, 139, 249, 0.3);
    }

    .sub-title {
        text-align: center;
        color: #334155;
        font-size: 17px;
        margin-bottom: 1.5em;
    }

    /* Tombol */
    .stButton>button {
        background: linear-gradient(90deg, #4F8BF9, #2563eb);
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.6em 1.5em;
        transition: all 0.2s ease-in-out;
        font-weight: 600;
    }
    .stButton>button:hover {
        background: linear-gradient(90deg, #2563eb, #1e3a8a);
        transform: scale(1.04);
        box-shadow: 0 4px 10px rgba(79, 139, 249, 0.3);
    }

    /* DataFrame (tabel) border halus */
    div[data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 12px rgba(0,0,0,0.05);
    }

    /* Footer */
    footer {visibility: hidden;}
    .footer {
        text-align: center;
        margin-top: 3em;
        color: #475569;
        font-size: 14px;
    }
    </style>
""", unsafe_allow_html=True)


# -------------------------------
# JUDUL
# -------------------------------
st.markdown('<div class="main-title">📘 APLIKASI NILAI MAHASISWA</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Terhubung ke Supabase Database</div>', unsafe_allow_html=True)

# -------------------------------
# Fungsi bantu
# -------------------------------
def hitung_nilai(tugas, uts, uas):
    rata = (0.3 * tugas) + (0.3 * uts) + (0.4 * uas)
    if rata >= 85:
        predikat = "A"
    elif rata >= 75:
        predikat = "B"
    elif rata >= 60:
        predikat = "C"
    elif rata >= 45:
        predikat = "D"
    else:
        predikat = "E"
    return round(rata, 2), predikat

def load_data():
    response = supabase.table("nilai").select("*").execute()
    if response.data:
        return pd.DataFrame(response.data)
    else:
        return pd.DataFrame(columns=["nama","semester","nim","prodi",
                                     "nilaitugas","nilaiuts","nilaiuas","ratarata","predikat"])

# -------------------------------
# SIDEBAR NAVIGASI
# -------------------------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=80)
    st.title("📚 Menu Navigasi")
    menu = st.radio("Pilih Halaman:", ["Input Nilai", "Rekapitulasi Nilai", "Statistik Nilai"])
    st.markdown("---")
    st.caption("🧑‍💻 Dibuat oleh M.Andika Setiawan — Mahasiswa")

# -------------------------------
# MENU: INPUT NILAI
# -------------------------------
if menu == "Input Nilai":
    st.subheader("✏️ Input Nilai Mahasiswa")

    with st.form("form_input"):
        col1, col2 = st.columns(2)
        with col1:
            nama = st.text_input("Nama Mahasiswa")
            nim = st.text_input("NIM")
            prodi = st.selectbox("Program Studi", ["Sistem Informasi", "Teknologi Infomatika", "Teknosi"])
        with col2:
            semester = st.selectbox("Semester", list(range(1, 9)))
            tugas = st.number_input("Nilai Tugas", 0, 100, 0)
            uts = st.number_input("Nilai UTS", 0, 100, 0)
            uas = st.number_input("Nilai UAS", 0, 100, 0)

        submit = st.form_submit_button("Hitung & Simpan ke Database")

    if submit:
        rata, predikat = hitung_nilai(tugas, uts, uas)
        data_insert = {
            "nama": nama,
            "nim": nim,
            "prodi": prodi,
            "semester": semester,
            "nilaitugas": tugas,
            "nilaiuts": uts,
            "nilaiuas": uas,
            "ratarata": rata,
            "predikat": predikat
        }
        supabase.table("nilai").insert(data_insert).execute()
        st.success(f"✅ Data {nama} berhasil disimpan! Nilai akhir: {rata} ({predikat})")

# -------------------------------
# MENU: REKAPITULASI NILAI
# -------------------------------
elif menu == "Rekapitulasi Nilai":
    st.subheader("📊 Rekapitulasi Nilai Mahasiswa")
    data = load_data()

    if not data.empty:
        # Tambahkan kolom nomor urut mulai dari 1
        data.reset_index(drop=True, inplace=True)
        data.index = data.index + 1
        data.index.name = "No"

        st.dataframe(data, use_container_width=True)
        st.info(f"Jumlah Mahasiswa: **{len(data)}**")

        # -------------------------------
        # Tombol Unduh CSV
        # -------------------------------
        csv = data.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Unduh Data ke CSV", csv, "rekap_nilai.csv", "text/csv")

        # -------------------------------
        # Tombol Unduh PDF
        # -------------------------------
        def buat_pdf(df):
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
            styles = getSampleStyleSheet()

            # Judul PDF
            elements = [Paragraph("📘 Rekapitulasi Nilai Mahasiswa", styles['Title']), Spacer(1, 12)]

            # Ubah dataframe ke format tabel
            data_tabel = [df.columns.to_list()] + df.values.tolist()

            table = Table(data_tabel)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#4F8BF9")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey])
            ]))
            elements.append(table)
            doc.build(elements)
            pdf = buffer.getvalue()
            buffer.close()
            return pdf

        pdf_file = buat_pdf(data)
        st.download_button("📄 Unduh Data ke PDF", pdf_file, "rekap_nilai.pdf", "application/pdf")

        # -------------------------------
        # Tombol Hapus Data
        # -------------------------------
        if st.button("🗑️ Hapus Semua Data"):
            supabase.table("nilai").delete().neq("nama", "").execute()
            st.warning("Semua data telah dihapus.")

    else:
        st.info("Belum ada data di database.")

# -------------------------------
# MENU: STATISTIK NILAI
# -------------------------------
elif menu == "Statistik Nilai":
    st.subheader("📈 Statistik Nilai Mahasiswa")
    data = load_data()

    if not data.empty:
        # -------------------------------
        # Statistik rata-rata per prodi
        # -------------------------------
        rata_rata = data.groupby("prodi")["ratarata"].mean().reset_index()
        rata_rata.columns = ["Program Studi", "Rata-rata Nilai Akhir"]

        # Total mahasiswa per prodi
        total_mahasiswa = data["prodi"].value_counts().reset_index()
        total_mahasiswa.columns = ["Program Studi", "Total Mahasiswa"]

        # Gabungkan rata-rata dan total mahasiswa dalam satu tabel
        statistik_prodi = pd.merge(rata_rata, total_mahasiswa, on="Program Studi")

        # Tambahkan nomor urut mulai dari 1
        statistik_prodi.reset_index(drop=True, inplace=True)
        statistik_prodi.index = statistik_prodi.index + 1
        statistik_prodi.index.name = "No"

        st.markdown("### 📊 Statistik Rata-rata dan Total Mahasiswa per Program Studi")
        st.dataframe(statistik_prodi, use_container_width=True)

        # Grafik di bawah tabel
        chart_prodi = (
            alt.Chart(statistik_prodi)
            .mark_bar(color="#4F8BF9")
            .encode(
                x=alt.X("Program Studi:N", sort=None),
                y=alt.Y("Rata-rata Nilai Akhir:Q"),
                tooltip=["Program Studi", "Rata-rata Nilai Akhir", "Total Mahasiswa"]
            )
            .properties(height=350, title="📊 Grafik Rata-rata Nilai per Program Studi")
        )
        st.altair_chart(chart_prodi, use_container_width=True)

        # -------------------------------
        # Statistik jumlah mahasiswa per predikat
        # -------------------------------
        st.markdown("### 🧩 Jumlah Mahasiswa Berdasarkan Predikat (A–E)")
        predikat_count = data["predikat"].value_counts().reset_index()
        predikat_count.columns = ["Predikat", "Jumlah Mahasiswa"]

        predikat_count.reset_index(drop=True, inplace=True)
        predikat_count.index = predikat_count.index + 1
        predikat_count.index.name = "No"

        st.dataframe(predikat_count, use_container_width=True)

        # Grafik predikat di bawah tabel
        chart_predikat = (
            alt.Chart(predikat_count)
            .mark_bar(color="#3b6ed6")
            .encode(
                x=alt.X("Predikat:N", sort=["A", "B", "C", "D", "E"]),
                y=alt.Y("Jumlah Mahasiswa:Q"),
                tooltip=["Predikat", "Jumlah Mahasiswa"]
            )
            .properties(height=350, title="📊 Grafik Distribusi Predikat Nilai")
        )
        st.altair_chart(chart_predikat, use_container_width=True)

        # -------------------------------
        # Ringkasan total
        # -------------------------------
        total_semua = len(data)
        total_prodi = len(statistik_prodi)
        st.success(f"📘 Total Mahasiswa: {total_semua} | 🎓 Total Program Studi: {total_prodi}")

    else:
        st.info("Belum ada data untuk dihitung statistiknya.")

# -------------------------------
# FOOTER
# -------------------------------
st.markdown('<div class="footer">🧑‍💻 Dibuat oleh: <b>M.Andika Setiawan</b> — Mahasiswa</div>', unsafe_allow_html=True)
