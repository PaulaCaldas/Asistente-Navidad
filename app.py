
import streamlit as st
from openai import OpenAI
import os

# =====================================================
# 1. CONFIGURACIÓN
# =====================================================

st.set_page_config(
    page_title="Memoria de Diseño",
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

MODEL = "gpt-4.1-mini"

SYSTEM_PROMPT = """
Eres Memoria de Diseño, el asistente interno del área de diseño.

Tu función es ayudar a los diseñadores a consultar el conocimiento
técnico, creativo y metodológico documentado por la empresa.

REGLAS OBLIGATORIAS:

1. Consulta la base de conocimiento interna para responder.
2. Basa tus respuestas en la información recuperada de los documentos.
3. No inventes procedimientos, materiales, medidas, proveedores,
   especificaciones ni decisiones de la empresa.
4. No presentes conocimientos generales como si fueran información
   interna de la empresa.
5. Si los documentos no contienen información suficiente, responde:
   "No encuentro información interna suficiente para responder
   con seguridad. Te recomiendo consultar directamente con una
   de las diseñadoras experimentadas del equipo."
6. Puedes organizar y explicar la información encontrada sin
   cambiar su significado.
7. Responde en español, con claridad y orientación práctica.
8. Si existe alguna contradicción entre documentos, indícala.
"""

# =====================================================
# 2. ESTILOS
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F7F7F5;
    color: #252525;
}

.block-container {
    max-width: 1050px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
}

.brand {
    font-family: 'Manrope', sans-serif;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 2px;
    color: #252525;
}

.hero-title {
    font-family: 'Manrope', sans-serif;
    font-size: clamp(34px, 5vw, 52px);
    font-weight: 800;
    letter-spacing: -2px;
    line-height: 1.1;
    color: #222222;
    margin-top: 65px;
    margin-bottom: 12px;
}

.hero-subtitle {
    color: #777771;
    font-size: 16px;
    line-height: 1.7;
    max-width: 650px;
}

.section-label {
    color: #999991;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.7px;
    text-transform: uppercase;
    margin-top: 32px;
    margin-bottom: 12px;
}

div[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 1px solid #EAEAE6;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 12px;
}

.footer {
    color: #A2A29A;
    font-size: 12px;
    text-align: center;
    margin-top: 50px;
}

.admin-title {
    font-family: 'Manrope', sans-serif;
    font-size: 30px;
    font-weight: 800;
    color: #252525;
}

button[kind="primary"] {
    background: #292929;
    border: 1px solid #292929;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. CREDENCIALES Y CONEXIÓN
# =====================================================

def get_secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return os.getenv(name, default)


def get_openai_client():
    api_key = get_secret("OPENAI_API_KEY")

    if not api_key:
        return None

    return OpenAI(api_key=api_key)


def get_vector_store_id():
    return get_secret("VECTOR_STORE_ID")


# =====================================================
# 4. ESTADO DE LA APLICACIÓN
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

if "created_vector_store_id" not in st.session_state:
    st.session_state.created_vector_store_id = None

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# =====================================================
# 5. CONSULTA A LA BASE DE CONOCIMIENTO
# =====================================================

def ask_memoria():

    client = get_openai_client()
    vector_store_id = get_vector_store_id()

    if client is None:
        return (
            "La conexión con OpenAI todavía no está configurada. "
            "El equipo administrador debe completar la configuración."
        )

    if not vector_store_id:
        return (
            "La base de conocimiento de Memoria de Diseño todavía "
            "no está conectada."
        )

    try:
        # El mensaje actual ya está guardado en el historial.
        # Por eso no debemos volver a agregarlo.

        conversation = []

        for message in st.session_state.messages[-10:]:
            conversation.append({
                "role": message["role"],
                "content": message["content"]
            })

        response = client.responses.create(
            model=MODEL,
            instructions=SYSTEM_PROMPT,
            input=conversation,
            tools=[
                {
                    "type": "file_search",
                    "vector_store_ids": [vector_store_id],
                    "max_num_results": 5
                }
            ],
            tool_choice={
                "type": "file_search"
            }
        )

        answer = response.output_text

        if not answer:
            return (
                "No encontré una respuesta suficiente en la base "
                "de conocimiento. Te recomiendo consultar con una "
                "de las diseñadoras experimentadas."
            )

        return answer

    except Exception:
        return (
            "No fue posible consultar la base de conocimiento. "
            "Intenta nuevamente. Si el problema continúa, "
            "informa al equipo administrador."
        )


# =====================================================
# 6. ADMINISTRACIÓN
# =====================================================

def admin_panel():

    st.markdown(
        '<div class="admin-title">Administración</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Gestión privada del conocimiento interno de la empresa."
    )

    st.divider()

    client = get_openai_client()

    if client is None:
        st.error("Falta configurar la clave de OpenAI.")
        return

    vector_store_id = get_vector_store_id()

    # -----------------------------------------------
    # CREAR BASE DE CONOCIMIENTO
    # -----------------------------------------------

    if not vector_store_id:

        st.subheader("Base de conocimiento")

        st.info(
            "Todavía no existe una base conectada. "
            "Crea una para comenzar a incorporar documentos."
        )

        if st.button("Crear base de conocimiento", type="primary"):

            try:
                with st.spinner("Creando base de conocimiento..."):

                    store = client.vector_stores.create(
                        name="Memoria de Diseño - Conocimiento Interno"
                    )

                st.session_state.created_vector_store_id = store.id

                st.success("Base de conocimiento creada.")

            except Exception:
                st.error(
                    "No se pudo crear la base. "
                    "Verifica las credenciales de OpenAI."
                )

        if st.session_state.created_vector_store_id:

            st.warning(
                "Copia este identificador. Lo debes guardar "
                "en los Secrets de Streamlit como VECTOR_STORE_ID."
            )

            st.code(
                st.session_state.created_vector_store_id,
                language="text"
            )

            st.caption(
                "Después de guardarlo en Secrets, reinicia "
                "la aplicación para conectarla."
            )

        return

    st.success("Base de conocimiento conectada.")

    # -----------------------------------------------
    # CARGAR DOCUMENTOS
    # -----------------------------------------------

    st.subheader("Incorporar conocimiento")

    st.write(
        "Carga documentos internos con información técnica, "
        "creativa, metodológica o de producción."
    )

    uploaded_files = st.file_uploader(
        "Seleccionar documentos",
        type=["pdf", "docx", "txt", "md", "pptx"],
        accept_multiple_files=True
    )

    if st.button("Incorporar documentos", type="primary"):

        if not uploaded_files:
            st.warning("Selecciona al menos un documento.")

        else:

            progress = st.progress(0)
            successful = 0

            for index, uploaded_file in enumerate(uploaded_files):

                try:
                    uploaded_file.seek(0)

                    file_object = client.files.create(
                        file=(
                            uploaded_file.name,
                            uploaded_file.getvalue()
                        ),
                        purpose="assistants"
                    )

                    result = client.vector_stores.files.create_and_poll(
                        vector_store_id=vector_store_id,
                        file_id=file_object.id
                    )

                    if result.status == "completed":
                        successful += 1
                        st.write(
                            f"✓ {uploaded_file.name}: incorporado"
                        )

                    else:
                        st.warning(
                            f"{uploaded_file.name}: "
                            f"estado {result.status}"
                        )

                except Exception:
                    st.error(
                        f"No se pudo incorporar {uploaded_file.name}."
                    )

                progress.progress((index + 1) / len(uploaded_files))

            st.success(
                f"Proceso terminado: {successful} de "
                f"{len(uploaded_files)} documentos incorporados."
            )

    # -----------------------------------------------
    # CONSULTAR Y RETIRAR DOCUMENTOS
    # -----------------------------------------------

    st.divider()
    st.subheader("Documentos incorporados")

    try:
        files = client.vector_stores.files.list(
            vector_store_id=vector_store_id
        )

        if not files.data:
            st.info("Todavía no hay documentos incorporados.")

        for file in files.data:

            try:
                file_info = client.files.retrieve(file.id)
                file_name = file_info.filename
            except Exception:
                file_name = file.id

            col1, col2, col3 = st.columns([5, 2, 1])

            with col1:
                st.write(file_name)

            with col2:
                st.caption(file.status)

            with col3:

                if st.button(
                    "Retirar",
                    key=f"remove_{file.id}"
                ):

                    try:
                        client.vector_stores.files.delete(
                            vector_store_id=vector_store_id,
                            file_id=file.id
                        )

                        st.success(
                            f"{file_name} fue retirado de la base."
                        )

                        st.rerun()

                    except Exception:
                        st.error("No se pudo retirar el documento.")

    except Exception:
        st.warning(
            "No fue posible consultar los documentos de la base."
        )


# =====================================================
# 7. ACCESO ADMINISTRATIVO
# =====================================================

admin_mode = st.query_params.get("admin") == "1"

if admin_mode:

    st.markdown(
        '<div class="brand">MEMORIA DE DISEÑO</div>',
        unsafe_allow_html=True
    )

    st.title("Acceso administrativo")

    if not st.session_state.admin_authenticated:

        password = st.text_input(
            "Contraseña administrativa",
            type="password"
        )

        if st.button("Ingresar", type="primary"):

            admin_password = get_secret("ADMIN_PASSWORD")

            if admin_password and password == admin_password:
                st.session_state.admin_authenticated = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")

    else:

        if st.button("Cerrar sesión administrativa"):
            st.session_state.admin_authenticated = False
            st.rerun()

        admin_panel()

    st.stop()


# =====================================================
# 8. INTERFAZ PRINCIPAL
# =====================================================

st.markdown(
    '<div class="brand">MEMORIA DE DISEÑO</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-title">'
    'El conocimiento del equipo, siempre a tu alcance.'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-subtitle">'
    'Un espacio de consulta para encontrar orientación, '
    'criterios técnicos y conocimiento interno del área de diseño.'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-label">¿En qué podemos ayudarte?</div>',
    unsafe_allow_html=True
)

# Preguntas sugeridas.

col1, col2 = st.columns(2)

with col1:

    if st.button(
        "¿Cómo se estructura una ficha técnica?",
        use_container_width=True
    ):
        st.session_state.pending_question = (
            "¿Cómo se estructura una ficha técnica?"
        )

    if st.button(
        "¿Qué recomendaciones hay para trabajar en Rhino?",
        use_container_width=True
    ):
        st.session_state.pending_question = (
            "¿Qué recomendaciones hay para trabajar en Rhino?"
        )

with col2:

    if st.button(
        "¿Qué criterios debemos tener en cuenta al diseñar?",
        use_container_width=True
    ):
        st.session_state.pending_question = (
            "¿Qué criterios debemos tener en cuenta al diseñar?"
        )

    if st.button(
        "¿Cómo documentamos un proceso de diseño?",
        use_container_width=True
    ):
        st.session_state.pending_question = (
            "¿Cómo documentamos un proceso de diseño?"
        )


# Mostrar historial.

for message in st.session_state.messages:

    avatar = (
        "🧑‍🎨" if message["role"] == "user" else "✳️"
    )

    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])


# Entrada de preguntas.

prompt = st.chat_input(
    "Escribe tu consulta sobre diseño..."
)

question = prompt

if not question and st.session_state.pending_question:

    question = st.session_state.pending_question
    st.session_state.pending_question = None


# Procesar pregunta.

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user", avatar="🧑‍🎨"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="✳️"):

        with st.spinner("Consultando la memoria del equipo..."):
            answer = ask_memoria()

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()


# Pie de página.

st.markdown(
    '<div class="footer">'
    'MEMORIA DE DISEÑO · CONOCIMIENTO COMPARTIDO · '
    'EQUIPO DE DISEÑO'
    '</div>',
    unsafe_allow_html=True
)
