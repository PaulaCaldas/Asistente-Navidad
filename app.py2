
import streamlit as st
from openai import OpenAI
import os

# =========================================================
# 1. CONFIGURACIÓN GENERAL
# =========================================================

st.set_page_config(
    page_title="Memoria de Diseño",
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

MODEL = "gpt-4.1-mini"

SYSTEM_PROMPT = """
Eres Memoria de Diseño, un asistente interno especializado en apoyar
al equipo de diseño de la empresa.

Tu función es orientar a los diseñadores en procesos creativos,
técnicos y de producción, utilizando exclusivamente la información
interna recuperada de la base de conocimiento de la empresa.

REGLAS OBLIGATORIAS:

1. Prioriza siempre la información de los documentos internos.
2. No inventes procedimientos, materiales, medidas, proveedores,
   especificaciones ni decisiones de la empresa.
3. No presentes conocimientos generales como si fueran políticas
   o procedimientos internos.
4. Si la información no aparece en los documentos o no es suficiente,
   dilo claramente.
5. Cuando no encuentres información suficiente, responde:
   "No encuentro información interna suficiente para responder
   con seguridad. Te recomiendo consultar directamente con una
   de las diseñadoras experimentadas del equipo."
6. Puedes organizar, resumir y explicar la información encontrada,
   sin alterar su significado.
7. Responde en español, con claridad y orientación práctica.
8. No afirmes que un procedimiento está validado por la empresa
   si no está respaldado por la información interna.
"""

# =========================================================
# 2. ESTILOS VISUALES
# =========================================================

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

    header[data-testid="stHeader"] {
        background: transparent;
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

    div[data-testid="stChatInput"] {
        border-radius: 14px;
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

    [data-testid="stSidebar"] {
        background: #F0F0EC;
    }

    button[kind="primary"] {
        background: #292929;
        border: 1px solid #292929;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. CONEXIÓN CON OPENAI
# =========================================================

def get_openai_client():
    api_key = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY"))

    if not api_key:
        return None

    return OpenAI(api_key=api_key)


def get_vector_store_id():
    return st.secrets.get("VECTOR_STORE_ID", "")


# =========================================================
# 4. ESTADO DE CONVERSACIÓN
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

if "created_vector_store_id" not in st.session_state:
    st.session_state.created_vector_store_id = None


# =========================================================
# 5. RESPUESTA DEL ASISTENTE
# =========================================================

def ask_memoria(question):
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
            "no está conectada. Por ahora no puedo consultar "
            "información interna de la empresa."
        )

    conversation = []

    # Conserva el contexto reciente de la conversación.
    for message in st.session_state.messages[-10:]:
        conversation.append({
            "role": message["role"],
            "content": message["content"]
        })

    conversation.append({
        "role": "user",
        "content": question
    })

    try:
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
            ]
        )

        answer = response.output_text

        if not answer:
            return (
                "No pude generar una respuesta con la información "
                "disponible. Te recomiendo consultar con una de "
                "las diseñadoras experimentadas."
            )

        return answer

    except Exception:
        return (
            "Se presentó un problema al consultar la base de "
            "conocimiento. Intenta nuevamente en unos minutos. "
            "Si el problema continúa, informa al equipo administrador."
        )


# =========================================================
# 6. INTERFAZ DE ADMINISTRACIÓN
# =========================================================

def admin_panel():

    st.markdown('<div class="admin-title">Administración</div>',
                unsafe_allow_html=True)

    st.caption(
        "Espacio privado para gestionar el conocimiento interno "
        "de Memoria de Diseño."
    )

    st.divider()

    client = get_openai_client()

    if client is None:
        st.error("Primero debes configurar la clave de OpenAI.")
        return

    vector_store_id = get_vector_store_id()

    # Crear la base de conocimiento si todavía no existe.
    if not vector_store_id:

        st.subheader("Base de conocimiento")

        st.info(
            "Todavía no existe una base de conocimiento conectada. "
            "Puedes crearla desde aquí."
        )

        if st.button("Crear base de conocimiento", type="primary"):

            try:
                with st.spinner("Creando base de conocimiento..."):
                    store = client.vector_stores.create(
                        name="Memoria de Diseño - Conocimiento Interno"
                    )

                st.session_state.created_vector_store_id = store.id

                st.success("La base de conocimiento fue creada.")

            except Exception:
                st.error(
                    "No fue posible crear la base. "
                    "Verifica la configuración de OpenAI."
                )

        if st.session_state.created_vector_store_id:

            st.warning(
                "Copia este identificador. Lo necesitaremos "
                "para conectar la base de forma permanente."
            )

            st.code(
                st.session_state.created_vector_store_id,
                language="text"
            )

            st.markdown(
                "Guarda este identificador como "
                "`VECTOR_STORE_ID` en los Secrets de Streamlit."
            )

        return

    st.success("Base de conocimiento conectada.")

    st.subheader("Incorporar conocimiento")

    st.write(
        "Carga documentos internos que contengan información "
        "técnica, creativa o metodológica del equipo."
    )

    uploaded_files = st.file_uploader(
        "Seleccionar documentos",
        type=["pdf", "docx", "txt", "md", "pptx"],
        accept_multiple_files=True
    )

    if st.button("Incorporar documentos", type="primary"):

        if not uploaded_files:
            st.warning("Primero selecciona al menos un documento.")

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
                        st.write(f"✓ {uploaded_file.name}: incorporado")

                    else:
                        st.warning(
                            f"{uploaded_file.name}: "
                            f"no se pudo completar la indexación."
                        )

                except Exception:
                    st.error(
                        f"No se pudo incorporar {uploaded_file.name}."
                    )

                progress.progress((index + 1) / len(uploaded_files))

            st.success(
                f"Proceso terminado. Documentos incorporados: "
                f"{successful} de {len(uploaded_files)}."
            )

    st.divider()

    st.subheader("Documentos de la base")

    try:
        files = client.vector_stores.files.list(
            vector_store_id=vector_store_id
        )

        if not files.data:
            st.info("Todavía no hay documentos incorporados.")

        for file in files.data:

            col1, col2, col3 = st.columns([5, 2, 1])

            with col1:
                st.write(file.id)

            with col2:
                st.caption(file.status)

            with col3:
                if st.button("Retirar", key=f"delete_{file.id}"):

                    try:
                        client.vector_stores.files.delete(
                            vector_store_id=vector_store_id,
                            file_id=file.id
                        )

                        st.success("Documento retirado de la base.")
                        st.rerun()

                    except Exception:
                        st.error("No se pudo retirar el documento.")

    except Exception:
        st.warning("No fue posible consultar los documentos.")


# =========================================================
# 7. CONTROL DE ACCESO ADMINISTRATIVO
# =========================================================

admin_mode = st.query_params.get("admin") == "1"

if admin_mode:

    st.markdown('<div class="brand">MEMORIA DE DISEÑO</div>',
                unsafe_allow_html=True)

    st.markdown("## Acceso administrativo")

    if not st.session_state.admin_authenticated:

        password = st.text_input(
            "Contraseña administrativa",
            type="password"
        )

        if st.button("Ingresar", type="primary"):

            admin_password = st.secrets.get("ADMIN_PASSWORD", "")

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


# =========================================================
# 8. INTERFAZ PRINCIPAL DEL CHAT
# =========================================================

st.markdown(
    '<div class="brand">MEMORIA DE DISEÑO</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-title">El conocimiento del equipo, '
    'siempre a tu alcance.</div>',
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

# Sugerencias de preguntas.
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

    avatar = "🧑‍🎨" if message["role"] == "user" else "✳️"

    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])


# Entrada de mensajes.
prompt = st.chat_input(
    "Escribe tu consulta sobre diseño..."
)

# Procesar sugerencia o pregunta escrita.
question = prompt

if not question and st.session_state.get("pending_question"):
    question = st.session_state.pending_question
    del st.session_state.pending_question


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user", avatar="🧑‍🎨"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="✳️"):

        with st.spinner("Consultando la memoria del equipo..."):
            answer = ask_memoria(question)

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
