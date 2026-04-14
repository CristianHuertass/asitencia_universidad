"""
CAPA DE INTERFAZ — app.py
Responsabilidad: UI con Streamlit. Sin lógica de negocio.
 
Ejecutar:
    streamlit run app.py
"""
 
import streamlit as st
from datetime import date
 
from services import db_service as db
from services import pin_service as ps
 
# ─── Configuración ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Asistencia Universitaria",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)
 
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
 
    .header {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 60%, #0f172a 100%);
        padding: 1.8rem 2.2rem; border-radius: 16px;
        color: white; margin-bottom: 1.5rem;
    }
    .header h1 { font-size: 1.75rem; margin: 0; font-weight: 700; letter-spacing: -.3px; }
    .header p  { margin: .3rem 0 0; opacity: .6; font-size: .88rem; }
 
    .card-ok   { background:#052e16; color:#86efac; border-left:4px solid #22c55e;
                 padding:1rem 1.2rem; border-radius:0 10px 10px 0; margin:.6rem 0; }
    .card-err  { background:#2d0a0a; color:#fca5a5; border-left:4px solid #ef4444;
                 padding:1rem 1.2rem; border-radius:0 10px 10px 0; margin:.6rem 0; }
    .card-info { background:#0c1f3d; color:#93c5fd; border-left:4px solid #3b82f6;
                 padding:1rem 1.2rem; border-radius:0 10px 10px 0; margin:.6rem 0; }
    .card-warn { background:#2d1b00; color:#fcd34d; border-left:4px solid #f59e0b;
                 padding:1rem 1.2rem; border-radius:0 10px 10px 0; margin:.6rem 0; }
 
    .stat { background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px;
            padding:1rem 1.4rem; text-align:center; }
    .stat .v { font-size:2.2rem; font-weight:700; color:#0f172a; }
    .stat .l { font-size:.8rem; color:#64748b; margin-top:.15rem; }
 
    /* Teclado numérico */
    div[data-testid="column"] button { font-size: 1.4rem !important; font-weight: 600 !important; }
</style>
""", unsafe_allow_html=True)
 
db.init_db()
 
# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header">
    <h1>🎓 Sistema de Asistencia Universitaria</h1>
    <p>Autenticación por PIN seguro · bcrypt · SQLite · Arquitectura en Capas</p>
</div>
""", unsafe_allow_html=True)
 
# ─── Pestañas ─────────────────────────────────────────────────────────────────
tab_reg, tab_asis, tab_rep, tab_admin = st.tabs([
    "📋 Registro",
    "✅ Marcar Asistencia",
    "📊 Reportes",
    "⚙️ Administración",
])
 
 
# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — REGISTRO
# ══════════════════════════════════════════════════════════════════════════════
with tab_reg:
    st.subheader("Registrar nuevo estudiante")
    st.caption(f"El PIN debe ser numérico de {ps.PIN_LONGITUD} dígitos.")
 
    col_f, col_i = st.columns([1, 1], gap="large")
 
    with col_f:
        with st.form("form_registro", clear_on_submit=True):
            nombre  = st.text_input("Nombre completo *", placeholder="Ej: Laura Martínez Gómez")
            codigo  = st.text_input("Código universitario *", placeholder="Ej: 2024-EST-001")
            carrera = st.text_input("Carrera", placeholder="Ej: Ingeniería de Sistemas")
 
            st.markdown("---")
            st.markdown(f"**PIN de {ps.PIN_LONGITUD} dígitos** *(se almacena cifrado, nunca en texto plano)*")
            pin    = st.text_input("Crear PIN *",      type="password", max_chars=ps.PIN_LONGITUD,
                                   placeholder="······")
            pin2   = st.text_input("Confirmar PIN *",  type="password", max_chars=ps.PIN_LONGITUD,
                                   placeholder="······")
 
            submitted = st.form_submit_button("✅ Registrar estudiante", use_container_width=True)
 
        if submitted:
            errores = []
            if not nombre.strip():  errores.append("El nombre es obligatorio.")
            if not codigo.strip():  errores.append("El código es obligatorio.")
            if not pin:             errores.append("El PIN es obligatorio.")
 
            valido, msg_pin = ps.validar_pin(pin)
            if pin and not valido:
                errores.append(msg_pin)
            if pin and pin2 and pin != pin2:
                errores.append("Los PINs no coinciden.")
 
            if errores:
                for e in errores:
                    st.error(e)
            elif db.existe_codigo(codigo.strip()):
                st.markdown(f'<div class="card-err">❌ El código <strong>{codigo}</strong> ya está registrado.</div>',
                            unsafe_allow_html=True)
            else:
                with st.spinner("Cifrando PIN y guardando..."):
                    pin_hash = ps.hashear_pin(pin)
                    nuevo_id = db.registrar_estudiante(nombre.strip(), codigo.strip(),
                                                       carrera.strip(), pin_hash)
                st.markdown(f"""
                <div class="card-ok">
                    ✅ <strong>{nombre}</strong> registrado exitosamente.<br>
                    🎫 Código: <code>{codigo}</code> · ID: <code>{nuevo_id}</code>
                </div>""", unsafe_allow_html=True)
                
 
    with col_i:
        st.markdown("#### ℹ️ ¿Cómo funciona el PIN?")
        st.markdown("""
        El PIN **nunca se almacena en texto plano**. Al registrarlo, se cifra
        con **bcrypt** (el mismo estándar usado para contraseñas bancarias).
 
        Al marcar asistencia, el sistema compara el PIN ingresado
        contra el hash almacenado — sin necesidad de descifrarlo.
 
        **Reglas del PIN:**
        - Exactamente 6 dígitos numéricos
        - No puede tener todos los dígitos iguales
        - El estudiante debe memorizarlo
 
        **¿Olvidé mi PIN?** Un administrador puede eliminar y volver a registrar
        al estudiante desde la pestaña de Administración.
        """)
 
        st.markdown("---")
        st.markdown("#### 👥 Estudiantes registrados")
        total = len(db.obtener_todos_estudiantes())
        st.markdown(f'<div class="stat"><div class="v">{total}</div><div class="l">Estudiantes en el sistema</div></div>',
                    unsafe_allow_html=True)
 
 
# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — MARCAR ASISTENCIA
# ══════════════════════════════════════════════════════════════════════════════
with tab_asis:
    st.subheader("Marcar asistencia")
    st.caption("El estudiante ingresa su código y PIN para registrar su asistencia.")
 
    col_a, col_b = st.columns([1, 1], gap="large")
 
    with col_a:
        with st.form("form_asistencia", clear_on_submit=True):
            cod_input = st.text_input("Código universitario", placeholder="Ej: 2024-EST-001")
            pin_input = st.text_input("PIN", type="password", max_chars=ps.PIN_LONGITUD,
                                      placeholder="······")
            marcar = st.form_submit_button("🖐 Marcar asistencia", use_container_width=True)
 
    with col_b:
        if marcar:
            if not cod_input or not pin_input:
                st.markdown('<div class="card-err">❌ Debes ingresar código y PIN.</div>',
                            unsafe_allow_html=True)
            else:
                with st.spinner("Verificando..."):
                    estudiante = db.obtener_estudiante_por_codigo(cod_input.strip())
                    resultado  = ps.autenticar_estudiante(cod_input.strip(), pin_input, estudiante)
 
                if resultado.autenticado:
                    ya = db.ya_marco_hoy(resultado.estudiante_id)
                    if ya:
                        st.markdown(f"""
                        <div class="card-warn">
                            ⚠️ <strong>{resultado.nombre}</strong> ya registró asistencia hoy.<br>
                            <small>Código: {resultado.codigo}</small>
                        </div>""", unsafe_allow_html=True)
                    else:
                        ts = db.registrar_asistencia(resultado.estudiante_id)
                        st.markdown(f"""
                        <div class="card-ok">
                            ✅ <strong>¡Asistencia registrada!</strong><br>
                            👤 {resultado.nombre}<br>
                            🎫 Código: <code>{resultado.codigo}</code><br>
                            🕐 Hora: <strong>{ts}</strong>
                        </div>""", unsafe_allow_html=True)
                            
                else:
                    st.markdown(f'<div class="card-err">{resultado.mensaje}</div>',
                                unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="card-info">
                🖐 Ingresa tu código y PIN para marcar tu asistencia de hoy.<br>
                <small>Solo se permite un registro por día por estudiante.</small>
            </div>""", unsafe_allow_html=True)
 
 
# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — REPORTES
# ══════════════════════════════════════════════════════════════════════════════
with tab_rep:
    st.subheader("Reportes de asistencia")
 
    sub1, sub2 = st.tabs(["📅 Por fecha", "📈 Resumen por estudiante"])
 
    with sub1:
        col_d, col_t = st.columns([2, 1])
        with col_d:
            fecha_sel = st.date_input("Fecha", value=date.today())
        with col_t:
            ver_todo = st.checkbox("Ver historial completo")
 
        logs = db.obtener_logs(fecha=None if ver_todo else str(fecha_sel))
 
        if logs:
            estudiantes_totales = len(db.obtener_todos_estudiantes())
            unicos = len(set(r["codigo"] for r in logs))
            pct    = round(unicos / estudiantes_totales * 100, 1) if estudiantes_totales else 0
 
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f'<div class="stat"><div class="v">{len(logs)}</div><div class="l">Registros</div></div>',
                            unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="stat"><div class="v">{unicos}</div><div class="l">Estudiantes únicos</div></div>',
                            unsafe_allow_html=True)
            with c3:
                st.markdown(f'<div class="stat"><div class="v">{pct}%</div><div class="l">% Asistencia</div></div>',
                            unsafe_allow_html=True)
 
            st.markdown("<br>", unsafe_allow_html=True)
            st.dataframe(
                [{"Nombre": r["nombre"], "Código": r["codigo"],
                  "Carrera": r["carrera"], "Fecha/Hora": r["timestamp"],
                  "Método": r["metodo"]} for r in logs],
                use_container_width=True, hide_index=True,
            )
        else:
            st.info("No hay registros para la fecha seleccionada.")
 
    with sub2:
        resumen = db.conteo_asistencia_por_estudiante()
        if resumen:
            st.dataframe(
                [{"Nombre": r["nombre"], "Código": r["codigo"],
                  "Carrera": r["carrera"], "Total asistencias": r["total"]}
                 for r in resumen],
                use_container_width=True, hide_index=True,
            )
        else:
            st.info("Aún no hay datos de asistencia.")
 
 
# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — ADMINISTRACIÓN
# ══════════════════════════════════════════════════════════════════════════════
with tab_admin:
    st.subheader("⚙️ Administración de estudiantes")
    st.caption("Desde aquí puedes consultar y eliminar estudiantes del sistema.")
 
    estudiantes = db.obtener_todos_estudiantes()
 
    if not estudiantes:
        st.info("No hay estudiantes registrados.")
    else:
        st.dataframe(
            [{"ID": e["id"], "Nombre": e["nombre"], "Código": e["codigo"],
              "Carrera": e["carrera"], "Registrado": e["creado_en"]}
             for e in estudiantes],
            use_container_width=True, hide_index=True,
        )
 
        st.markdown("---")
        st.markdown("#### 🗑️ Eliminar estudiante")
        st.warning("⚠️ Eliminar un estudiante borra también todos sus registros de asistencia.")
 
        opciones = {f"{e['nombre']} ({e['codigo']})": e["id"] for e in estudiantes}
        seleccion = st.selectbox("Selecciona el estudiante a eliminar", list(opciones.keys()))
 
        if st.button("🗑️ Eliminar estudiante seleccionado", type="primary"):
            db.eliminar_estudiante(opciones[seleccion])
            st.success(f"✅ {seleccion} eliminado correctamente.")
            st.rerun()
 
# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("🎓 Sistema de Asistencia · PIN + bcrypt · SQLite · Streamlit · Sin compiladores")