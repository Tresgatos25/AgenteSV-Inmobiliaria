import io
from datetime import date
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="AgenteSV · Inmobiliaria",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .hero-banner {
        background: linear-gradient(90deg, #0052cc 0%, #0066ff 100%);
        padding: 1.8rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .hero-banner h1 { margin: 0; font-size: 2rem; font-weight: 700; color: white; }
    .hero-banner p { margin: 0.4rem 0 0 0; font-size: 1rem; opacity: 0.92; color: white; }
    </style>
    """,
    unsafe_allow_html=True,
)

PLANTILLA_CSV = """codigo_propiedad,operacion,tipo_inmueble,zona_municipio,precio_usd,area_m2,habitaciones,banos,parqueos,estado_legal,disponibilidad,observaciones
INV-001,Alquiler,Apartamento,San Salvador (Escalón / San Benito),950,95,2,2,2,Solvente,Disponible,Incluye cuota de mantenimiento; no mascotas
INV-002,Venta,Casa,Santa Tecla,165000,180,3,2.5,2,En revisión CNR,Disponible,Requiere pintura exterior antes de entrega
INV-003,Alquiler,Local comercial,Antiguo Cuscatlán,1400,120,0,2,4,Solvente,Disponible,Ideal para oficina o comercio; sobre calle principal
"""

INSPECCION_COLS = [
    "Inmueble", "Asesor", "Zona", "Tipo", "Área / Ambiente",
    "Criticidad", "Estado", "Responsable", "Hallazgo observado",
    "Evidencia esperada", "Fecha compromiso",
]

if "inspecciones_df" not in st.session_state:
    st.session_state.inspecciones_df = pd.DataFrame(columns=INSPECCION_COLS)

if "inventario_df" not in st.session_state:
    st.session_state.inventario_df = pd.read_csv(io.StringIO(PLANTILLA_CSV))


def normalize_inspecciones(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=INSPECCION_COLS)
    out = df.copy()
    for col in INSPECCION_COLS:
        if col not in out.columns:
            out[col] = ""
    out["Criticidad"] = out["Criticidad"].fillna("Media").astype(str)
    out.loc[~out["Criticidad"].isin(["Alta", "Media", "Baja"]), "Criticidad"] = "Media"
    out["Estado"] = out["Estado"].fillna("Pendiente").astype(str)
    out.loc[~out["Estado"].isin(["Pendiente", "En proceso", "Cerrado"]), "Estado"] = "Pendiente"
    out["Fecha compromiso"] = (
        pd.to_datetime(out["Fecha compromiso"], errors="coerce")
        .dt.strftime("%Y-%m-%d")
        .fillna(date.today().isoformat())
    )
    return out[INSPECCION_COLS].reset_index(drop=True)


with st.sidebar:
    st.header("Configuración")
    fuentes = st.multiselect(
        "Fuentes / Base de conocimiento",
        options=[
            "Inventario de propiedades (CSV)",
            "Guía legal arrendamiento y compraventa",
            "Requisitos CNR y solvencias",
            "Políticas internas de la agencia",
        ],
        default=["Inventario de propiedades (CSV)"],
    )
    zona = st.selectbox(
        "Zona / Bloque",
        options=[
            "Todas",
            "San Salvador (Escalón / San Benito)",
            "Antiguo Cuscatlán",
            "Santa Tecla",
            "Nuevo Cuscatlán",
            "La Libertad / Costa",
            "Legal / Documental",
            "Estado físico",
        ],
    )
    tipo_inmueble = st.selectbox(
        "Tipo de inmueble",
        options=["Casa", "Apartamento", "Local comercial", "Oficina", "Bodega", "Terreno"],
    )
    modo = st.radio(
        "Modo de trabajo",
        options=[
            "Consulta comercial y legal",
            "Checklist pre-cierre (Due Diligence)",
            "Plan de cierre y ficha comercial",
            "Inspecciones y Cronograma de entrega",
        ],
        index=3,
    )
    st.caption(f"Fuentes activas: {len(fuentes)} · Inventario: {len(st.session_state.inventario_df)} filas")

st.markdown(
    """
    <div class="hero-banner">
        <h1>AgenteSV · Inmobiliaria</h1>
        <p>Inteligencia de apoyo para gestión, calificación e inspección de inmuebles</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if modo == "Inspecciones y Cronograma de entrega":
    st.subheader(f"Registro de inspecciones y cronograma de entrega — {tipo_inmueble}")

    df_curr = normalize_inspecciones(st.session_state.inspecciones_df)
    hoy = pd.Timestamp(date.today())
    vencidos = (
        int(((pd.to_datetime(df_curr["Fecha compromiso"]) < hoy) & (df_curr["Estado"] != "Cerrado")).sum())
        if not df_curr.empty
        else 0
    )
    cerrados = int((df_curr["Estado"] == "Cerrado").sum()) if not df_curr.empty else 0
    pct = round((cerrados / len(df_curr)) * 100, 1) if len(df_curr) else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Hallazgos", len(df_curr))
    k2.metric("Críticos (Alta)", int((df_curr["Criticidad"] == "Alta").sum()) if not df_curr.empty else 0)
    k3.metric("Vencidos", vencidos)
    k4.metric("Cierre", f"{pct}%")

    col_a, col_b = st.columns(2)
    nombre_inmueble = col_a.text_input(
        "Nombre del inmueble / Código (para el informe)",
        value=f"{tipo_inmueble} - Inspección de entrega",
    )
    nombre_asesor = col_b.text_input("Nombre del Asesor / Corredor", placeholder="Ej. Asesor inmobiliario")

    with st.expander("Importar inventario / Plantilla CSV", expanded=True):
        u_col, d_col = st.columns([3, 1], vertical_alignment="center")
        d_col.download_button(
            label="Descargar plantilla CSV",
            data=PLANTILLA_CSV.encode("utf-8"),
            file_name="plantilla_inventario_inmobiliario.csv",
            mime="text/csv",
            use_container_width=True,
        )
        archivo_subido = u_col.file_uploader(
            "Importar inventario (CSV)",
            type=["csv"],
            label_visibility="collapsed",
        )
        if archivo_subido is not None:
            file_key = f"{archivo_subido.name}_{archivo_subido.size}"
            if st.session_state.get("last_inv_key") != file_key:
                try:
                    df_imp = pd.read_csv(archivo_subido)
                    st.session_state.inventario_df = df_imp
                    st.session_state["last_inv_key"] = file_key
                    st.success(f"Inventario actualizado ({len(df_imp)} registros).")
                except Exception as e:
                    st.error(f"Error al leer el archivo: {e}")

    with st.form("form_hallazgo", clear_on_submit=True):
        c1, c2, c3 = st.columns([2, 1, 1])
        area_ambiente = c1.text_input(
            "Área / Ambiente",
            placeholder="Ej: Cocina, baño principal, techo, sistema eléctrico",
        )
        criticidad = c2.selectbox("Criticidad", options=["Alta", "Media", "Baja"], index=1)
        responsable = c3.text_input("Responsable", value="Propietario")
        hallazgo = st.text_area(
            "Hallazgo observado",
            placeholder="Ej: Filtración de agua en techo del cuarto principal.",
        )
        evidencia = st.text_input(
            "Evidencia de cierre esperada",
            placeholder="Ej: Fotografía de reparación y factura.",
        )
        fecha_compromiso = st.date_input("Fecha compromiso de cierre", value=date.today())

        if st.form_submit_button("Agregar hallazgo al cronograma"):
            if area_ambiente.strip() and hallazgo.strip():
                nuevo = pd.DataFrame([{
                    "Inmueble": nombre_inmueble,
                    "Asesor": nombre_asesor.strip(),
                    "Zona": zona,
                    "Tipo": tipo_inmueble,
                    "Área / Ambiente": area_ambiente.strip(),
                    "Criticidad": criticidad,
                    "Estado": "Pendiente",
                    "Responsable": responsable.strip() or "Propietario",
                    "Hallazgo observado": hallazgo.strip(),
                    "Evidencia esperada": evidencia.strip(),
                    "Fecha compromiso": fecha_compromiso.isoformat(),
                }])
                st.session_state.inspecciones_df = pd.concat([df_curr, nuevo], ignore_index=True)
                st.rerun()
            else:
                st.warning("Completa al menos el Área / Ambiente y el Hallazgo observado.")

    if not df_curr.empty:
        st.subheader("Cronograma de hallazgos registrados")
        edited = st.data_editor(
            df_curr,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Criticidad": st.column_config.SelectboxColumn("Criticidad", options=["Alta", "Media", "Baja"]),
                "Estado": st.column_config.SelectboxColumn("Estado", options=["Pendiente", "En proceso", "Cerrado"]),
            },
        )
        st.session_state.inspecciones_df = normalize_inspecciones(edited)

        csv_buffer = io.StringIO()
        st.session_state.inspecciones_df.to_csv(csv_buffer, index=False)
        st.download_button(
            label="Exportar reporte de inspección (CSV)",
            data=csv_buffer.getvalue().encode("utf-8"),
            file_name="reporte_inspeccion_inmueble.csv",
            mime="text/csv",
        )

elif modo == "Checklist pre-cierre (Due Diligence)":
    st.subheader(f"Checklist pre-cierre (Due Diligence) — {tipo_inmueble}")
    st.info("No ingreses números de DUI, NIT ni escrituras completas.")

    col_op, col_cod = st.columns([1, 2])
    operacion_dd = col_op.radio("Operación", ["Alquiler", "Venta"], horizontal=True)
    codigo_inmueble = col_cod.text_input(
        "Referencia / Código del inmueble",
        placeholder="Ej. INV-001 - Casa Santa Tecla",
    )

    if operacion_dd == "Alquiler":
        items = [
            ("Identidad del propietario validada", True),
            ("Poder legal vigente (si aplica apoderado)", False),
            ("Recibos de agua (ANDA) solventes", True),
            ("Recibos de energía eléctrica solventes", True),
            ("Cuota de mantenimiento / condominio al día", False),
            ("Constancia de ingresos o referencias del inquilino", True),
            ("Fiador / depósito en garantía acordado", True),
            ("Inventario de entrega y estado físico revisado", False),
        ]
    else:
        items = [
            ("Matrícula de propiedad verificada en CNR", True),
            ("Libre de gravámenes o hipotecas vigentes", True),
            ("Identidad del propietario validada", True),
            ("Poder legal vigente (si aplica apoderado)", False),
            ("Solvencia de Alcaldía municipal al día", True),
            ("Recibos de agua (ANDA) solventes", False),
            ("Recibos de energía eléctrica solventes", False),
            ("Cuota de mantenimiento / condominio al día", False),
            ("Precalificación bancaria o fondos comprobados", True),
            ("Borrador de promesa de venta / escritura revisado", False),
        ]

    cumplidos = []
    pendientes_crit = []
    pendientes_opc = []
    rows_csv = []

    for i, (label, req) in enumerate(items):
        ok = st.checkbox(f"{label} {'(Crítico)' if req else ''}", key=f"dd_{operacion_dd}_{i}")
        rows_csv.append({
            "Operación": operacion_dd,
            "Inmueble": codigo_inmueble or tipo_inmueble,
            "Requisito": label,
            "Crítico": "Sí" if req else "No",
            "Estado": "Cumplido" if ok else "Pendiente",
        })
        if ok:
            cumplidos.append(label)
        elif req:
            pendientes_crit.append(label)
        else:
            pendientes_opc.append(label)

    total = len(items)
    st.progress(len(cumplidos) / total, text=f"Avance: {len(cumplidos)}/{total} requisitos")

    if pendientes_crit:
        st.warning("Bloqueos críticos pendientes: " + ", ".join(pendientes_crit))
    else:
        st.success("Requisitos críticos cubiertos para avanzar al cierre.")

    col_wa, col_csv = st.columns(2)
    with col_wa:
        if st.button("Generar resumen para WhatsApp", type="primary", use_container_width=True):
            ref_txt = codigo_inmueble.strip() or f"{tipo_inmueble} ({zona})"
            msg = (
                f"📋 *Checklist Due Diligence ({operacion_dd})*\n"
                f"🏠 Inmueble: {ref_txt}\n"
                f"📊 Avance: {len(cumplidos)}/{total}\n\n"
                f"🚨 *Pendientes críticos:*\n"
                + ("\n".join(f"- {p}" for p in pendientes_crit) if pendientes_crit else "- Ninguno")
                + "\n\n"
                f"📌 *Otros pendientes:*\n"
                + ("\n".join(f"- {p}" for p in pendientes_opc) if pendientes_opc else "- Ninguno")
                + "\n\nQuedo atento para coordinar el siguiente paso."
            )
            st.code(msg, language=None)
    with col_csv:
        df_dd = pd.DataFrame(rows_csv)
        st.download_button(
            "Descargar checklist (CSV)",
            df_dd.to_csv(index=False).encode("utf-8"),
            f"due_diligence_{operacion_dd.lower()}.csv",
            "text/csv",
            use_container_width=True,
        )

elif modo == "Plan de cierre y ficha comercial":
    st.subheader(f"Plan de cierre y ficha comercial — {tipo_inmueble}")
    col1, col2 = st.columns(2)
    operacion = col1.selectbox("Operación", ["Alquiler", "Venta"])
    precio = col1.number_input("Precio (USD)", min_value=0, value=950, step=50)
    area = col1.number_input("Área (m²)", min_value=0, value=95, step=5)
    habitaciones = col2.number_input("Habitaciones", min_value=0, value=2, step=1)
    banos = col2.number_input("Baños", min_value=0.0, value=2.0, step=0.5)
    parqueos = col2.number_input("Parqueos", min_value=0, value=2, step=1)
    extra = st.text_area(
        "Detalles destacados / Observaciones",
        value="Incluye cuota de mantenimiento; excelente ubicación.",
    )

    if st.button("Generar ficha comercial", type="primary"):
        ficha = (
            f"🏠 {tipo_inmueble.upper()} EN {operacion.upper()} — {zona}\n"
            f"💰 Precio: ${precio:,.2f} USD\n"
            f"📐 Área: {area} m²\n"
            f"🛏️ Habitaciones: {habitaciones} | 🚿 Baños: {banos} | 🚗 Parqueos: {parqueos}\n"
            f"📝 Detalles: {extra}\n"
            f"📲 Agenda tu visita hoy mismo."
        )
        st.code(ficha, language=None)

else:
    st.subheader("Consulta comercial y legal")
    inv = st.session_state.inventario_df.copy()
    if "tipo_inmueble" in inv.columns:
        inv_f = inv[inv["tipo_inmueble"].astype(str).str.lower() == tipo_inmueble.lower()]
        if inv_f.empty:
            inv_f = inv
    else:
        inv_f = inv
    st.dataframe(inv_f, use_container_width=True)
    pregunta = st.text_input(
        "Consulta sobre inventario o trámites básicos:",
        placeholder="Ej: ¿Qué documentos pedir antes de alquilar un local?",
    )
    if pregunta:
        st.info("Contexto filtrado listo para conectar a tu API LLM (Groq/Gemini/OpenAI) sin exponer datos sensibles.")
