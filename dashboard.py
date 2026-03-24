import io
import pandas as pd
import streamlit as st
import plotly.express as px
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors


# =========================
# Hilfsfunktionen
# =========================
def make_unique_columns(columns):
    seen = {}
    new_cols = []

    for col in columns:
        col = str(col).strip()

        if col in seen:
            seen[col] += 1
            new_cols.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 0
            new_cols.append(col)

    return new_cols


def generate_smart_summary(df, x_col, y_col):
    summary = []

    mean = df[y_col].mean()
    max_val = df[y_col].max()
    min_val = df[y_col].min()

    try:
        sorted_df = df.sort_values(by=x_col)
        first = sorted_df[y_col].iloc[0]
        last = sorted_df[y_col].iloc[-1]

        if last > first:
            trend = "steigend"
        elif last < first:
            trend = "fallend"
        else:
            trend = "stabil"
    except Exception:
        trend = "nicht eindeutig bestimmbar"

    std = df[y_col].std()
    upper = mean + 2 * std
    lower = mean - 2 * std

    outliers = df[(df[y_col] > upper) | (df[y_col] < lower)]

    if "Datei" in df.columns:
        best_file = df.groupby("Datei")[y_col].mean().idxmax()
        worst_file = df.groupby("Datei")[y_col].mean().idxmin()
    else:
        best_file = "nicht verfügbar"
        worst_file = "nicht verfügbar"

    summary.append(f"Der Durchschnittswert liegt bei {mean:.2f}.")
    summary.append(f"Der Gesamttrend ist {trend}.")
    summary.append(f"Der höchste Wert beträgt {max_val:.2f}, der niedrigste {min_val:.2f}.")

    if len(outliers) > 0:
        summary.append(f"Es wurden {len(outliers)} Ausreißer erkannt.")
    else:
        summary.append("Es wurden keine signifikanten Ausreißer erkannt.")

    if best_file != "nicht verfügbar":
        summary.append(f"Beste Datei: {best_file}.")
        summary.append(f"Schwächste Datei: {worst_file}.")

    return summary, trend


def create_pdf(dataframe: pd.DataFrame, x_name: str, y_name: str, trend_text: str) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    anzahl = len(dataframe)
    durchschnitt = dataframe[y_name].mean()
    maximum = dataframe[y_name].max()
    minimum = dataframe[y_name].min()
    summe = dataframe[y_name].sum()

    c.setFillColor(colors.HexColor("#0F172A"))
    c.rect(0, height - 80, width, 80, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(40, height - 48, "Business Excel Report")

    c.setFont("Helvetica", 10)
    c.drawString(40, height - 65, "Automatisch erstellt mit Streamlit + Python")

    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, height - 120, "Auswahl")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 145, f"X-Achse: {x_name}")
    c.drawString(40, height - 165, f"Y-Achse: {y_name}")

    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, height - 210, "Kennzahlen")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 235, f"Anzahl Werte: {anzahl}")
    c.drawString(40, height - 255, f"Durchschnitt: {durchschnitt:.2f}")
    c.drawString(40, height - 275, f"Maximum: {maximum:.2f}")
    c.drawString(40, height - 295, f"Minimum: {minimum:.2f}")
    c.drawString(40, height - 315, f"Summe: {summe:.2f}")

    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, height - 365, "Kurzbewertung")

    text = c.beginText(40, height - 390)
    text.setFont("Helvetica", 11)
    text.textLine(f"Es wurden {anzahl} Datenpunkte analysiert.")
    text.textLine(f"Die Kennzahl {y_name} hat einen Durchschnitt von {durchschnitt:.2f}.")
    text.textLine(f"Der Maximalwert beträgt {maximum:.2f}, der Minimalwert {minimum:.2f}.")
    text.textLine(f"Der erkannte Gesamttrend ist {trend_text}.")
    c.drawText(text)

    c.line(40, 35, width - 40, 35)
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.grey)
    c.drawString(40, 20, "SaaS Reporting Dashboard")
    c.drawRightString(width - 40, 20, "Seite 1")

    c.save()
    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data


# =========================
# Seiten-Setup
# =========================
st.set_page_config(
    page_title="InsightFlow Dashboard",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
    .main {
        padding-top: 1rem;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 28px;
        border-radius: 18px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.18);
    }

    .hero-title {
        font-size: 32px;
        font-weight: 700;
        margin-bottom: 6px;
    }

    .hero-subtitle {
        font-size: 15px;
        opacity: 0.88;
    }

    .section-title {
        font-size: 20px;
        font-weight: 700;
        margin-top: 10px;
        margin-bottom: 12px;
    }

    .insight-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 16px;
        border-radius: 14px;
        margin-bottom: 12px;
    }

    .insight-title {
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 8px;
        color: #0f172a;
    }

    .small-note {
        color: #64748b;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-card">
    <div class="hero-title">InsightFlow Reporting Suite</div>
    <div class="hero-subtitle">
        Lade Excel-Dateien hoch, analysiere Kennzahlen, visualisiere Trends und exportiere Berichte in einem modernen Dashboard.
    </div>
</div>
""", unsafe_allow_html=True)


# =========================
# Upload
# =========================
uploaded_files = st.file_uploader(
    "Excel-Dateien hochladen",
    type=["xlsx"],
    accept_multiple_files=True
)

if not uploaded_files:
    st.info("Bitte lade eine oder mehrere Excel-Dateien hoch, um das Dashboard zu starten.")
    st.stop()

dataframes = []
common_columns = None

for file in uploaded_files:
    try:
        df = pd.read_excel(file)
        df.columns = make_unique_columns(df.columns)

        if df.empty:
            st.warning(f"Die Datei '{file.name}' ist leer und wurde übersprungen.")
            continue

        if "Datei" in df.columns:
            df.rename(columns={"Datei": "Datei_original"}, inplace=True)

        df["Datei"] = file.name
        dataframes.append(df)

        current_columns = set(df.columns.tolist())
        if common_columns is None:
            common_columns = current_columns
        else:
            common_columns = common_columns.intersection(current_columns)

    except Exception as e:
        st.error(f"Fehler beim Einlesen von {file.name}: {e}")
        st.stop()

if not dataframes:
    st.error("Keine gültigen Excel-Dateien vorhanden.")
    st.stop()

gesamt_df = pd.concat(dataframes, ignore_index=True)

common_columns = list(common_columns) if common_columns else []
selectable_columns = [col for col in common_columns if col not in ["Datei", "Datei_original"]]

if len(selectable_columns) < 2:
    st.error("Es müssen mindestens zwei gemeinsame Spalten vorhanden sein.")
    st.stop()


# =========================
# Sidebar
# =========================
st.sidebar.title("Konfiguration")
st.sidebar.caption("Definiere die Datenansicht deines Reports")

x_col = st.sidebar.selectbox(
    "X-Achse",
    options=selectable_columns
)

numeric_columns = [
    col for col in selectable_columns
    if pd.api.types.is_numeric_dtype(gesamt_df[col])
]

if not numeric_columns:
    st.error("Keine gemeinsame numerische Spalte für die Y-Achse gefunden.")
    st.stop()

y_col = st.sidebar.selectbox(
    "Y-Achse",
    options=numeric_columns
)

color_options = ["Keine", "Datei"] + [col for col in selectable_columns if col not in [x_col, y_col]]
color_choice = st.sidebar.selectbox(
    "Farbe / Gruppierung",
    options=color_options
)

dateien = gesamt_df["Datei"].dropna().unique().tolist()
ausgewaehlte_dateien = st.sidebar.multiselect(
    "Dateien filtern",
    options=dateien,
    default=dateien
)

filtered_df = gesamt_df[gesamt_df["Datei"].isin(ausgewaehlte_dateien)].copy()

if filtered_df.empty:
    st.warning("Keine Daten nach Filterung vorhanden.")
    st.stop()

relevante_spalten = [x_col, y_col]
if color_choice != "Keine":
    relevante_spalten.append(color_choice)

filtered_df = filtered_df.dropna(subset=relevante_spalten)

if filtered_df.empty:
    st.warning("Nach Entfernen leerer Werte sind keine Daten mehr vorhanden.")
    st.stop()


# =========================
# Kennzahlen
# =========================
anzahl = len(filtered_df)
durchschnitt = filtered_df[y_col].mean()
maximum = filtered_df[y_col].max()
minimum = filtered_df[y_col].min()
summe = filtered_df[y_col].sum()

st.markdown('<div class="section-title">Executive Overview</div>', unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Anzahl Werte", f"{anzahl}")
m2.metric("Durchschnitt", f"{durchschnitt:.2f}")
m3.metric("Maximum", f"{maximum:.2f}")
m4.metric("Minimum", f"{minimum:.2f}")


# =========================
# Chart + Daten
# =========================
left, right = st.columns([1.55, 1])

with left:
    st.markdown('<div class="section-title">Interaktive Visualisierung</div>', unsafe_allow_html=True)

    color_arg = None if color_choice == "Keine" else color_choice

    fig = px.line(
        filtered_df,
        x=x_col,
        y=y_col,
        color=color_arg,
        markers=True,
        title=f"{y_col} nach {x_col}"
    )

    fig.update_layout(
        template="plotly_white",
        height=500,
        title_font_size=20,
        legend_title_text="Gruppierung",
        margin=dict(l=10, r=10, t=60, b=10)
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown('<div class="section-title">Datenübersicht</div>', unsafe_allow_html=True)

    anzeige_spalten = ["Datei", x_col, y_col]
    if color_choice != "Keine" and color_choice not in anzeige_spalten:
        anzeige_spalten.append(color_choice)
    anzeige_spalten = list(dict.fromkeys(anzeige_spalten))

    st.dataframe(filtered_df[anzeige_spalten], use_container_width=True, height=500)


# =========================
# KI-Zusammenfassung
# =========================
st.markdown('<div class="section-title">AI Insights</div>', unsafe_allow_html=True)

summary, trend = generate_smart_summary(filtered_df, x_col, y_col)

c1, c2 = st.columns(2)

with c1:
    st.markdown("""
    <div class="insight-box">
        <div class="insight-title">Automatische Analyse</div>
    """, unsafe_allow_html=True)

    for line in summary[:3]:
        st.write(f"• {line}")

    st.markdown("</div>", unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="insight-box">
        <div class="insight-title">Auffälligkeiten & Bewertung</div>
    """, unsafe_allow_html=True)

    for line in summary[3:]:
        st.write(f"• {line}")

    st.markdown("</div>", unsafe_allow_html=True)


# =========================
# Exportbereich
# =========================
st.markdown('<div class="section-title">Exports</div>', unsafe_allow_html=True)
st.markdown('<div class="small-note">Lade die bereinigten Daten oder einen PDF-Bericht herunter.</div>', unsafe_allow_html=True)

d1, d2 = st.columns(2)

with d1:
    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="CSV herunterladen",
        data=csv,
        file_name="gefilterte_daten.csv",
        mime="text/csv",
        use_container_width=True
    )

with d2:
    pdf_bytes = create_pdf(filtered_df, x_col, y_col, trend)
    st.download_button(
        label="PDF-Bericht herunterladen",
        data=pdf_bytes,
        file_name="insightflow_report.pdf",
        mime="application/pdf",
        use_container_width=True
    )