import streamlit as st
import pandas as pd
import io
from datetime import date

# --- Configuración de la página ---
st.set_page_config(
    page_title="AgenteSV · Inmobiliaria",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Estilos personalizados (estilo AgenteSV) ---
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
    .hero-banner h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
        color: white;
    }
    .hero-banner p {
        margin: 0.4rem 0 0 0;
        font-size: 1rem;
        opacity: 0.92;
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Datos base de ejemplo para plantilla CSV ---
PLANTILLA_CSV = """codigo_propiedad,operacion,tipo_inmueble,zona_municipio,precio_usd,area_m2,habitaciones,banos,parqueos,estado_legal,disponibilidad,observaciones
INV-001,Alquiler,Apartamento,Colonia Escalón,950,95,2,2,2,Solvente,Disponible,Incluye cuota de mantenimiento; no mascotas
INV-002,Venta,Casa,Santa Tecla,165000,180,3,2.5,2,En revisión CNR,Disponible,Requiere pintura exterior antes de entrega
INV-003,Alquiler,Local comercial,Antiguo Cuscatlán,1400,120,0,2,4,Solvente,Disponible,Ideal para oficina o comercio; sobre calle principal
"""

# --- Estado en sesión para guardar hallazgos de inspección ---
if "inspecciones" not in st.session_state:
    st.session_state.inspecciones = []

# --- Panel lateral (Configuración) ---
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
        options=[
            "Casa",
            "Apartamento",
            "Local comercial",
            "Oficina",
            "Bodega",
            "Terreno",
        ],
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

    st.caption(f"Fuentes activas: {len(fuentes)}")

# --- Banner principal ---
st.markdown(
    """
    <div class="hero-banner">
        <h1>AgenteSV · Inmobiliaria</h1>
        <p>Inteligencia de apoyo para gestión, calificación e inspección de inmuebles</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Lógica según el modo seleccionado ---
if modo == "Inspecciones y Cronograma de entrega":
    st.subheader(f"Registro de inspecciones y cronograma de entrega — {tipo_inmueble}")

    col_a, col_b = st.columns(2)
    with col_a:
        nombre_inmueble = st.text_input(
            "Nombre del inmueble / Código (para el informe)",
            value=f"{tipo_inmueble} - Inspección de entrega",
        )
    with col_b:
        nombre_asesor = st.text_input(
            "Nombre del Asesor / Corredor",
            value="Ricardo Saravia",
        )

    col_up, col_dl = st.columns([3, 1])
    with col_up:
        archivo_subido = st.file_uploader(
            "Importar inspección o inventario (CSV)",
            type=["csv"],
        )
        if archivo_subido is not None:
            try:
                df_imp = pd.read_csv(archivo_subido)
                st.success(f"Archivo cargado correctamente ({len(df_imp)} registros).")
                with st.expander("Ver datos importados"):
                    st.dataframe(df_imp, use_container_width=True)
            except Exception as e:
                st.error(f"Error al leer el archivo: {e}")

    with col_dl:
        st.write("")
        st.write("")
        st.download_button(
            label="Descargar plantilla CSV",
            data=PLANTILLA_CSV.encode("utf-8"),
            file_name="plantilla_inventario_inmobiliario.csv",
            mime="text/csv",
        )

    st.markdown("---")

    # Formulario de registro de hallazgo
    with st.form("form_hallazgo", clear_on_submit=True):
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            area_ambiente = st.text_input(
                "Área / Ambiente",
                placeholder="Ej: Cocina, baño principal, techo, sistema eléctrico",
            )
        with c2:
            criticidad = st.selectbox(
                "Criticidad",
                options=["Alta", "Media", "Baja"],
                index=1,
            )
        with c3:
            responsable = st.text_input(
                "Responsable",
                value="Propietario",
            )

        hallazgo = st.text_area(
            "Hallazgo observado",
            placeholder="Ej: Filtración de agua en techo del cuarto principal y tomacorriente sin energía en cocina.",
        )

        evidencia = st.text_input(
            "Evidencia de cierre esperada",
            placeholder="Ej: Fotografía de reparación, factura de impermeabilización y prueba eléctrica.",
        )

        fecha_compromiso = st.date_input(
            "Fecha compromiso de cierre",
            value=date.today(),
        )

        enviado = st.form_submit_button("Agregar hallazgo al cronograma")
        if enviado:
            if area_ambiente.strip() and hallazgo.strip():
                st.session_state.inspecciones.append(
                    {
                        "Inmueble": nombre_inmueble,
                        "Asesor": nombre_asesor,
                        "Zona": zona,
                        "Tipo": tipo_inmueble,
                        "Área / Ambiente": area_ambiente.strip(),
                        "Criticidad": criticidad,
                        "Responsable": responsable.strip(),
                        "Hallazgo observado": hallazgo.strip(),
                        "Evidencia esperada": evidencia.strip(),
                        "Fecha compromiso": str(fecha_compromiso),
                    }
                )
                st.success("Hallazgo agregado al registro.")
            else:
                st.warning("Completa al menos el Área / Ambiente y el Hallazgo observado.")

    # Tabla de hallazgos registrados
    if st.session_state.inspecciones:
        st.subheader("Cronograma de hallazgos registrados")
        df_hallazgos = pd.DataFrame(st.session_state.inspecciones)
        st.dataframe(df_hallazgos, use_container_width=True)

        csv_buffer = io.StringIO()
        df_hallazgos.to_csv(csv_buffer, index=False)
        st.download_button(
            label="Exportar reporte de inspección (CSV)",
            data=csv_buffer.getvalue().encode("utf-8"),
            file_name="reporte_inspeccion_inmueble.csv",
            mime="text/csv",
        )

elif modo == "Checklist pre-cierre (Due Diligence)":
    st.subheader(f"Checklist pre-cierre (Due Diligence) — {tipo_inmueble}")
    st.info("Marca el estado documental antes de cerrar un trato. No ingreses números de DUI, NIT ni escrituras completas.")

    st.markdown("#### 1. Documentación legal")
    c1, c2 = st.columns(2)
    with c1:
        st.checkbox("Matrícula de propiedad verificada en CNR")
        st.checkbox("Libre de gravámenes o hipotecas vigentes")
    with c2:
        st.checkbox("Identidad del propietario validada")
        st.checkbox("Poder legal vigente (si aplica apoderado)")

    st.markdown("#### 2. Solvencias y servicios")
    c3, c4 = st.columns(2)
    with c3:
        st.checkbox("Solvencia de Alcaldía municipal al día")
        st.checkbox("Recibos de agua (ANDA) solventes")
    with c4:
        st.checkbox("Recibos de energía eléctrica solventes")
        st.checkbox("Cuota de mantenimiento / condominio al día")

    st.markdown("#### 3. Calificación del cliente")
    c5, c6 = st.columns(2)
    with c5:
        st.checkbox("Constancia de ingresos o precalificación bancaria")
    with c6:
        st.checkbox("Fiador / depósito en garantía acordado")

elif modo == "Plan de cierre y ficha comercial":
    st.subheader(f"Plan de cierre y ficha comercial — {tipo_inmueble}")
    st.write("Genera una ficha rápida lista para compartir por WhatsApp o redes sociales.")

    col1, col2 = st.columns(2)
    with col1:
        operacion = st.selectbox("Operación", ["Alquiler", "Venta"])
        precio = st.number_input("Precio (USD)", min_value=0, value=950, step=50)
        area = st.number_input("Área (m²)", min_value=0, value=95, step=5)
    with col2:
        habitaciones = st.number_input("Habitaciones", min_value=0, value=2, step=1)
        banos = st.number_input("Baños", min_value=0.0, value=2.0, step=0.5)
        parqueos = st.number_input("Parqueos", min_value=0, value=2, step=1)

    extra = st.text_area("Detalles destacados / Observaciones", value="Incluye cuota de mantenimiento; excelente ubicación.")

    if st.button("Generar ficha comercial"):
        ficha = f"""🏠 **{tipo_inmueble.upper()} EN {operacion.upper()} — {zona}**
💰 **Precio:** ${precio:,.2f} USD
📐 **Área:** {area} m²
🛏️ **Habitaciones:** {habitaciones} | 🚿 **Baños:** {banos} | 🚗 **Parqueos:** {parqueos}
📝 **Detalles:** {extra}

📲 *Agenda tu visita hoy mismo.*"""
        st.markdown(ficha)

else:
    st.subheader("Consulta comercial y legal")
    pregunta = st.text_input(
        "Escribe tu consulta sobre el inventario o trámites básicos:",
        placeholder="Ej: ¿Qué documentos debo pedir antes de alquilar un local comercial?",
    )
    if pregunta:
        st.info(
            "Este espacio está listo para conectarse a tu API de LLM (OpenAI, Gemini o Groq) "
            "usando el CSV de inventario como contexto."
        )
