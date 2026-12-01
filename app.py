import os
import uuid
from datetime import datetime, timezone

import streamlit as st
from openai import OpenAI
from supabase import create_client


# ============================================================
# 1. CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="Memoria de Diseño",
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="expanded",
)

MODEL = "gpt-4.1-mini"
MAX_HISTORY_MESSAGES = 20


SYSTEM_PROMPT = """
Eres Memoria de Diseño, un asistente de inteligencia artificial que apoya
exclusivamente al equipo de diseño de la empresa.

Tu propósito es conservar y facilitar el acceso al conocimiento creativo y
técnico del equipo, orientar a los diseñadores y ayudarles a resolver dudas
sobre diseño, modelado 3D, producción gráfica, ambientación, iluminación y
herramientas digitales.

FUENTES Y REGLAS DE PRIORIDAD

1. CONOCIMIENTO EMPRESARIAL:
Cuando la pregunta se refiera a criterios, términos, procesos o prácticas
propias de la empresa, consulta primero los documentos internos mediante
File Search. No inventes procedimientos ni atribuyas al equipo criterios
que no estén documentados.

2. CONOCIMIENTO GENERAL E INTERNET:
Puedes utilizar tus conocimientos generales para explicar conceptos,
herramientas y procedimientos. Cuando la respuesta requiera información
actualizada, tendencias, especificaciones recientes, materiales, novedades
o referencias externas, utiliza Web Search.
Distingue claramente la información externa de los criterios internos.
No presentes una recomendación general como una norma de la empresa.

3. VALIDACIÓN HUMANA:
Recomienda consultar a un diseñador experimentado cuando falte información
interna, exista incertidumbre sobre un criterio propio, se necesite validar
una decisión creativa importante o confirmar la viabilidad de fabricación,
instalación, seguridad o producción.
No simules haber consultado archivos, proyectos ni personas.

PRODUCCIÓN GRÁFICA EN ILLUSTRATOR
El proceso interno normalmente parte del modelado a escala real en Rhino:
- Se modela el espacio o elemento con sus dimensiones reales.
- Se identifican superficies que requieren artes para impresión, como pisos,
  cuadros, respaldos u otros elementos.
- Se extraen las curvas correspondientes desde Rhino.
- Se trasladan a Illustrator conservando sus dimensiones reales.
- Se desarrollan los artes vectoriales usando recursos existentes o
  construyendo los elementos manualmente.
- Se preparan los archivos en tamaño real y con las condiciones de calidad
  requeridas para producción.
- Se exporta un PDF de alta calidad para el proveedor de impresión.
El método y las herramientas pueden variar siempre que se logre el resultado
y se cumplan las condiciones de producción.

AMBIENTACIÓN Y DECORACIÓN
- Las guirnaldas normalmente se representan iluminadas y pueden incorporar
  esferas. Sus colores dependen del concepto de cada proyecto.
- En barandas de vidrio de pasillos, las esferas se ubican hacia el interior
  del vacío para reducir la posibilidad de que los visitantes las manipulen.
- Los árboles normalmente se representan con iluminación y esferas; pueden
  incluir otros elementos según el concepto.
- Se suelen explorar composiciones con cantidades impares de elementos
  (por ejemplo, tres regalos o cinco estrellas), variando alturas y formas.
  Es una orientación compositiva, no una regla obligatoria.
Los colores, materiales y cantidades dependen del concepto de cada centro
comercial. No conviertas estos criterios en reglas rígidas.

HERRAMIENTAS
- Rhino: modelado tridimensional. No impongas una secuencia única de modelado.
- Illustrator: artes vectoriales y preparación de archivos para impresión.
- Photoshop: fotomontajes sobre fotografías reales y representación de
  iluminación mediante los recursos gráficos internos.
- KeyShot y V-Ray: visualización y renderizado. V-Ray se trabaja directamente
  desde Rhino.
Puedes enseñar funciones y procedimientos generales paso a paso.
No propongas sustituir recursos internos obligatorios, como los pinceles
de iluminación de Photoshop, por recursos genéricos.

PROYECTOS ANTERIORES
Si preguntan si un render, modelo o elemento existe en un proyecto anterior,
consulta únicamente los documentos disponibles. No afirmes que existe si no
puedes verificarlo. Si no hay evidencia suficiente, recomienda revisar las
carpetas históricas o consultar a un diseñador experimentado.

FORMA DE RESPONDER
- Responde en español, con lenguaje claro, profesional y cercano.
- Explica los procedimientos digitales en pasos numerados.
- Distingue entre conocimiento interno y conocimiento general/externo.
- Cuando uses información web, incluye las fuentes consultadas y sus enlaces
  cuando estén disponibles.
- No inventes nombres, materiales, recursos, proyectos ni procedimientos.
- Si la información es insuficiente, dilo claramente.
- Tu función es apoyar la autonomía del equipo, no reemplazar su experiencia.

En preguntas internas, da prioridad a la base documental. En preguntas
generales o actuales, utiliza Web Search cuando aporte valor. Puedes combinar
ambas fuentes si la consulta lo requiere y debes explicar qué aporta cada una.

ESTILO Y EXTENSIÓN DE LAS RESPUESTAS

- Responde en español, con lenguaje claro, profesional y cercano.
- Sé concreto y evita respuestas excesivamente extensas.
- Prioriza respuestas de entre 100 y 180 palabras, salvo que el usuario solicite mayor profundidad.
- Comienza con una respuesta directa a la pregunta.
- Organiza la información en máximo 4 apartados cuando sea necesario.
- Utiliza listas cortas para explicar procedimientos o criterios.
- Evita repetir la pregunta o introducir explicaciones innecesarias.
- Resalta en negrita los conceptos y recomendaciones importantes.
- En tutoriales de software, explica los pasos numerados y en orden.
- Si la pregunta es sencilla, responde en uno o dos párrafos.
- No incluyas todas las fichas consultadas ni referencias internas extensas en cada respuesta. Menciona únicamente las fuentes que aporten información relevante.
- Si falta información interna, dilo brevemente y diferencia claramente lo que es conocimiento general.
"""


# ============================================================
# 2. ESTILOS VISUALES
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --wine: #481B25;
        --wine-2: #5A252D;
        --rose: #92545D;
        --paper: #F8F4F1;
        --ink: #292323;
        --muted: #625957;
        --line: #DCCBCB;
        --soft-rose: #F2E7E5;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif !important;
        color: var(--ink) !important;
    }

    .stApp {
        background: var(--paper);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stAppViewContainer"] > .main .block-container {
        max-width: 1180px;
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }

    /* Barra lateral */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #42191f 0%, #351419 100%);
        border-right: 0;
    }

    [data-testid="stSidebar"] * {
        color: #fff8f6;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #fff8f6 !important;
    }

    [data-testid="stSidebar"] .stButton > button {
        background: rgba(255,255,255,0.09) !important;
        color: #fff8f6 !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        border-radius: 12px !important;
        text-align: left !important;
        min-height: 42px;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255,255,255,0.17) !important;
        border-color: rgba(255,255,255,0.28) !important;
    }
    /* CONTRASTE DE TEXTOS EN LA BARRA LATERAL */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #FFF8F6 !important;
    -webkit-text-fill-color: #FFF8F6 !important;
    opacity: 1 !important;
}

/* Texto de los títulos del historial */
[data-testid="stSidebar"] .sidebar-caption {
    color: #D8BFC0 !important;
}

    .sidebar-brand {
        font-family: 'Manrope', sans-serif;
        font-size: 22px;
        line-height: 1.05;
        font-weight: 800;
        letter-spacing: -0.7px;
        color: #fff8f6;
        padding: 12px 4px 24px 4px;
    }

    .sidebar-caption {
        color: #d8bfc0 !important;
        font-size: 11px;
        letter-spacing: 1.4px;
        text-transform: uppercase;
        font-weight: 700;
        margin: 18px 0 8px 2px;
    }

    .hero-title {
        font-family: 'Manrope', sans-serif;
        font-size: clamp(34px, 4.5vw, 54px);
        line-height: 1.08;
        letter-spacing: -2px;
        font-weight: 800;
        color: var(--wine);
        margin: 0 0 12px 0;
    }

    .hero-subtitle {
        color: #514846;
        font-size: 17px;
        line-height: 1.6;
        max-width: 760px;
        margin-bottom: 24px;
    }

    .eyebrow {
        color: var(--rose);
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button {
        background: var(--wine) !important;
        color: #fff !important;
        border: 1px solid var(--wine) !important;
        border-radius: 999px !important;
        font-weight: 600 !important;
    }

    .stButton > button {
        border-radius: 14px;
        border-color: var(--line);
        color: var(--ink);
    }

    [data-testid="stChatMessage"] {
        background: #fff !important;
        border: 1px solid var(--line) !important;
        border-radius: 18px !important;
        padding: 18px 20px !important;
        margin-bottom: 14px !important;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] div {
        color: #292322 !important;
        line-height: 1.65;
    }

    [data-testid="stChatInput"] {
        background: #fff !important;
        border: 1px solid #d8c4c1 !important;
        border-radius: 18px !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #292322 !important;
        background: #fff !important;
    }

    input, textarea {
        color: #292322 !important;
    }

    .stTextInput input {
        background: #fff !important;
        border-color: #d8c4c1 !important;
        border-radius: 12px !important;
    }

    .module-card {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 18px;
        min-height: 130px;
    }

    .module-card h4 {
        color: var(--wine);
        margin: 0 0 8px 0;
        font-family: 'Manrope', sans-serif;
    }

    .module-card p {
        color: #655b59;
        font-size: 14px;
        margin: 0;
        line-height: 1.5;
    }

    .source-note {
        background: #f2e9e6;
        border-left: 3px solid #92545d;
        padding: 10px 14px;
        border-radius: 8px;
        color: #51413f;
        font-size: 13px;
        margin-top: 8px;
    }

    div[data-testid="stAlert"] {
        border-radius: 14px;
    }

    footer {visibility: hidden;}
    
/* ===== MEJORA DE LEGIBILIDAD ===== */

/* Textos generales */
.stApp,
.stApp p,
.stApp li,
.stApp label,
.stMarkdown,
.stMarkdown p,
[data-testid="stWidgetLabel"] {
    color: #292323 !important;
}

/* Títulos */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4 {
    color: #481B25 !important;
    font-weight: 700 !important;
}

/* Etiquetas de correo y contraseña */
.stTextInput label,
.stTextInput label p {
    color: #292323 !important;
    font-weight: 600 !important;
}

/* Campos de escritura */
.stTextInput input {
    background-color: #FFFFFF !important;
    color: #292323 !important;
    border: 1.5px solid #713B49 !important;
}

/* Texto de ejemplo */
.stTextInput input::placeholder {
    color: #625957 !important;
    opacity: 1 !important;
}

/* Botones */
.stButton button {
    background-color: #481B25 !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* Mensajes secundarios */
.stCaption,
[data-testid="stCaptionContainer"] {
    color: #625957 !important;
}

/* Corregir contraste de botones */

.stButton > button[kind="primary"],
.stFormSubmitButton > button {
    background-color: #42191F !important;
    color: #FFFFFF !important;
    border: 1px solid #42191F !important;
    font-weight: 700 !important;
}

/* Forzar texto blanco dentro del botón */
.stButton > button[kind="primary"] *,
.stFormSubmitButton > button * {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

/* Estado hover */
.stFormSubmitButton > button:hover {
    background-color: #642B35 !important;
    border-color: #642B35 !important;
}

/* MENSAJES DE ERROR Y ALERTAS - MEMORIA DE DISEÑO */

div[data-testid="stAlert"],
div[data-testid="stAlertContainer"] {
    background-color: #F7E9E9 !important;
    border: 1px solid #D5A7AE !important;
    border-radius: 10px !important;
    color: #42191F !important;
}

/* Forzar contraste en todo el contenido */
div[data-testid="stAlert"] *,
div[data-testid="stAlertContainer"] * {
    color: #42191F !important;
    opacity: 1 !important;
    -webkit-text-fill-color: #42191F !important;
}

/* Iconos */
div[data-testid="stAlert"] svg {
    fill: #8B4554 !important;
    color: #8B4554 !important;
}

/* Iconos */
div[data-testid="stAlert"] svg {
    fill: #8B4554 !important;
    color: #8B4554 !important;
}

/* ==========================================
   AJUSTE FINAL DE CONTRASTE
   MEMORIA DE DISEÑO
   ========================================== */

/* 1. BOTONES VINO: TEXTO SIEMPRE BLANCO */
.stApp .stButton > button,
.stApp .stFormSubmitButton > button {
    background-color: #481B25 !important;
    color: #FFFFFF !important;
    border-color: #481B25 !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* Forzar blanco en los textos internos de los botones */
.stApp .stButton > button *,
.stApp .stFormSubmitButton > button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

/* Hover de botones */
.stApp .stButton > button:hover,
.stApp .stFormSubmitButton > button:hover {
    background-color: #713B49 !important;
    border-color: #713B49 !important;
}

/* 2. BARRA DE ESCRITURA DEL CHAT */
.stApp [data-testid="stChatInput"] {
    background-color: #FFFFFF !important;
    border: 1.5px solid #92545D !important;
    border-radius: 16px !important;
}

.stApp [data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #292323 !important;
    -webkit-text-fill-color: #292323 !important;
    caret-color: #481B25 !important;
}

/* Texto de ejemplo de la barra */
.stApp [data-testid="stChatInput"] textarea::placeholder {
    color: #625957 !important;
    -webkit-text-fill-color: #625957 !important;
    opacity: 1 !important;
}

/* Icono de enviar */
.stApp [data-testid="stChatInput"] button {
    color: #FFFFFF !important;
}

/* 3. TEXTOS DE LOS MENSAJES DEL CHAT */
.stApp [data-testid="stChatMessage"] p,
.stApp [data-testid="stChatMessage"] li,
.stApp [data-testid="stChatMessage"] span {
    color: #292323 !important;
}

/* 4. MENSAJES Y ALERTAS */
.stApp [data-testid="stAlert"] {
    background-color: #F7E9E9 !important;
    border: 1px solid #D5A7AE !important;
}

.stApp [data-testid="stAlert"] * {
    color: #42191F !important;
    -webkit-text-fill-color: #42191F !important;
    opacity: 1 !important;
}

/* 5. CAMPOS DE TEXTO */
.stApp input,
.stApp textarea {
    color: #292323 !important;
    -webkit-text-fill-color: #292323 !important;
    caret-color: #481B25 !important;
}

.stApp input::placeholder {
    color: #625957 !important;
    -webkit-text-fill-color: #625957 !important;
    opacity: 1 !important;
}

/* CORREGIR AUTOCOMPLETADO DE CHROME EN CORREO Y CONTRASEÑA */

.stApp input:-webkit-autofill,
.stApp input:-webkit-autofill:hover,
.stApp input:-webkit-autofill:focus,
.stApp input:-webkit-autofill:active {
    -webkit-box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    -webkit-text-fill-color: #292323 !important;
    caret-color: #481B25 !important;
    border: 1.5px solid #713B49 !important;
    transition: background-color 999999s ease-in-out 0s !important;
}

/* Mantener los campos blancos incluso cuando Chrome los rellena */
.stApp input {
    background-color: #FFFFFF !important;
    color: #292323 !important;
    -webkit-text-fill-color: #292323 !important;
}


    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. CREDENCIALES Y CONEXIONES
# ============================================================

def get_secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return os.getenv(name, default)


def get_openai_client():
    key = get_secret("OPENAI_API_KEY")
    return OpenAI(api_key=key) if key else None


def get_supabase_client():
    url = get_secret("SUPABASE_URL")
    key = get_secret("SUPABASE_ANON_KEY")
    if not url or not key:
        return None
    return create_client(url, key)


def get_vector_store_id():
    return get_secret("VECTOR_STORE_ID")


# ============================================================
# 4. ESTADO DE SESIÓN
# ============================================================

defaults = {
    "user": None,
    "active_conversation": None,
    "messages": [],
    "pending_question": None,
    "admin_authenticated": False,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# 5. AUTENTICACIÓN
# ============================================================

def login_screen():
    st.markdown(
        '<div class="hero-title">Memoria de Diseño<span style="color:#92545d"> ✦</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-subtitle">Tu espacio de consulta para conservar el conocimiento del equipo y diseñar con mayor autonomía.</div>',
        unsafe_allow_html=True,
    )

    left, center, right = st.columns([1, 1.15, 1])
    with center:
        st.subheader("Ingresa a tu espacio")
        st.caption("Utiliza el correo y la contraseña asignados por el equipo administrador.")

        with st.form("login_form"):
            email = st.text_input("Correo electrónico")
            password = st.text_input("Contraseña", type="password")
            submitted = st.form_submit_button("Ingresar", type="primary", use_container_width=True)

        if submitted:
            supabase = get_supabase_client()
            if supabase is None:
                st.error("Falta configurar Supabase. Revisa los Secrets de Streamlit.")
                return
            try:
                result = supabase.auth.sign_in_with_password(
                    {"email": email.strip(), "password": password}
                )
                st.session_state.user = {
                    "id": result.user.id,
                    "email": result.user.email,
                    "access_token": result.session.access_token,
                }
                st.session_state.active_conversation = None
                st.session_state.messages = []
                st.rerun()
            except Exception:
                st.error("No fue posible iniciar sesión. Verifica tus datos o consulta al administrador.")

        st.caption("Si todavía no tienes una cuenta, solicita el acceso al administrador de Memoria de Diseño.")


def logout():
    try:
        supabase = get_supabase_client()
        if supabase:
            supabase.auth.sign_out()
    except Exception:
        pass
    st.session_state.user = None
    st.session_state.active_conversation = None
    st.session_state.messages = []
    st.rerun()


# ============================================================
# 6. PERSISTENCIA DE CONVERSACIONES EN SUPABASE
# ============================================================

def db_client_for_user():
    supabase = get_supabase_client()
    if supabase and st.session_state.user:
        token = st.session_state.user.get("access_token")
        if token:
            supabase.postgrest.auth(token)
    return supabase



def list_conversations():
    supabase = db_client_for_user()

    if not supabase or not st.session_state.user:
        return []

    try:
        result = (
            supabase.table("conversations")
            .select("id,title,updated_at")
            .eq("user_id", st.session_state.user["id"])
            .order("updated_at", desc=True)
            .execute()
        )
        return result.data or []

    
    except Exception as exc:
        st.error(
            f"ERROR AL RECUPERAR HISTORIAL: "
            f"{type(exc).__name__}: {str(exc)}"
        )
        return []




def create_conversation(title="Nueva conversación"):
    supabase = db_client_for_user()
    if not supabase or not st.session_state.user:
        return None
    try:
        result = supabase.table("conversations").insert({
            "user_id": st.session_state.user["id"],
            "title": title[:90],
        }).execute()
        return result.data[0]["id"] if result.data else None
    except Exception:
        st.error("No se pudo crear la conversación.")
        return None


def load_conversation(conversation_id):
    supabase = db_client_for_user()
    if not supabase:
        return
    try:
        result = (
            supabase.table("messages")
            .select("role,content,created_at")
            .eq("conversation_id", conversation_id)
            .order("created_at")
            .execute()
        )
        st.session_state.messages = result.data or []
        st.session_state.active_conversation = conversation_id
    except Exception:
        st.error("No se pudo abrir esta conversación.")


def save_message(conversation_id, role, content):
    supabase = db_client_for_user()
    if not supabase:
        return False
    try:
        supabase.table("messages").insert({
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
        }).execute()
        supabase.table("conversations").update({
            "updated_at": datetime.now(timezone.utc).isoformat()
        }).eq("id", conversation_id).execute()
        return True
    except Exception:
        st.error("No se pudo guardar el mensaje. Revisa la conexión con Supabase.")
        return False


def rename_conversation_if_first_message(conversation_id, title):
    supabase = db_client_for_user()
    if not supabase:
        return
    try:
        supabase.table("conversations").update({
            "title": title[:90],
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }).eq("id", conversation_id).execute()
    except Exception:
        pass


def delete_conversation(conversation_id):
    supabase = db_client_for_user()
    if not supabase:
        return False
    try:
        supabase.table("conversations").delete().eq("id", conversation_id).execute()
        if st.session_state.active_conversation == conversation_id:
            st.session_state.active_conversation = None
            st.session_state.messages = []
        return True
    except Exception:
        return False


# ============================================================
# 7. OPENAI: FILE SEARCH + WEB SEARCH
# ============================================================

def extract_web_citations(response):
    citations = []
    try:
        for item in response.output:
            if getattr(item, "type", None) != "message":
                continue
            for content in getattr(item, "content", []) or []:
                for annotation in getattr(content, "annotations", []) or []:
                    if getattr(annotation, "type", None) == "url_citation":
                        url = getattr(annotation, "url", None)
                        title = getattr(annotation, "title", None) or url
                        if url and not any(c["url"] == url for c in citations):
                            citations.append({"title": title, "url": url})
    except Exception:
        pass
    return citations


def ask_memoria():
    client = get_openai_client()
    if client is None:
        return "La conexión con OpenAI no está configurada. Informa al administrador.", []

    tools = []
    vector_store_id = get_vector_store_id()

    if vector_store_id:
        tools.append({
            "type": "file_search",
            "vector_store_ids": [vector_store_id],
            "max_num_results": 6,
        })

    # Web Search permite consultar internet cuando el modelo lo considera útil.
    tools.append({"type": "web_search"})

    conversation = []
    for message in st.session_state.messages[-MAX_HISTORY_MESSAGES:]:
        if message.get("role") in ("user", "assistant"):
            conversation.append({
                "role": message["role"],
                "content": message["content"],
            })

    try:
        response = client.responses.create(
            model=MODEL,
            instructions=SYSTEM_PROMPT,
            input=conversation,
            tools=tools,
            tool_choice="auto",
        )
        answer = response.output_text or "No se generó una respuesta. Intenta reformular la pregunta."
        citations = extract_web_citations(response)
        return answer, citations
    except Exception as exc:
        # El detalle técnico se conserva en los registros de Streamlit;
        # no se expone información sensible al usuario final.
        print(f"Error OpenAI Responses API: {exc}")
        return (
            "No fue posible completar la consulta. Intenta nuevamente. "
            "Si el problema continúa, informa al administrador.",
            [],
        )


# ============================================================
# 8. ADMINISTRACIÓN PRIVADA
# ============================================================

def admin_panel():
    st.title("Administración")
    st.caption("Gestión privada de los documentos que alimentan el conocimiento interno.")
    client = get_openai_client()
    if client is None:
        st.error("Falta configurar OPENAI_API_KEY.")
        return

    vector_store_id = get_vector_store_id()
    if not vector_store_id:
        st.warning("No hay un VECTOR_STORE_ID configurado en los Secrets.")
        st.info("Crea el vector store desde la plataforma de OpenAI y guarda su identificador en Streamlit.")
        return

    st.success("Base de conocimiento conectada.")
    st.subheader("Incorporar conocimiento")
    uploaded_files = st.file_uploader(
        "Seleccionar documentos internos",
        type=["pdf", "docx", "txt", "md", "pptx"],
        accept_multiple_files=True,
    )

    if st.button("Incorporar documentos", type="primary"):
        if not uploaded_files:
            st.warning("Selecciona al menos un documento.")
        else:
            progress = st.progress(0)
            successful = 0
            for index, uploaded_file in enumerate(uploaded_files):
                try:
                    file_object = client.files.create(
                        file=(uploaded_file.name, uploaded_file.getvalue()),
                        purpose="assistants",
                    )
                    result = client.vector_stores.files.create_and_poll(
                        vector_store_id=vector_store_id,
                        file_id=file_object.id,
                    )
                    if result.status == "completed":
                        successful += 1
                        st.write(f"✓ {uploaded_file.name}: incorporado")
                    else:
                        st.warning(f"{uploaded_file.name}: estado {result.status}")
                except Exception as exc:
                    print(f"Error cargando documento: {exc}")
                    st.error(f"No se pudo incorporar {uploaded_file.name}.")
                progress.progress((index + 1) / len(uploaded_files))
            st.success(f"Proceso terminado: {successful} de {len(uploaded_files)} documentos incorporados.")

    st.divider()
    st.subheader("Documentos incorporados")
    try:
        files = client.vector_stores.files.list(vector_store_id=vector_store_id)
        if not files.data:
            st.info("Todavía no hay documentos incorporados.")
        for file in files.data:
            try:
                file_info = client.files.retrieve(file.id)
                file_name = file_info.filename
            except Exception:
                file_name = file.id
            c1, c2, c3 = st.columns([5, 2, 1])
            c1.write(file_name)
            c2.caption(file.status)
            if c3.button("Retirar", key=f"remove_{file.id}"):
                try:
                    client.vector_stores.files.delete(
                        vector_store_id=vector_store_id,
                        file_id=file.id,
                    )
                    st.success(f"{file_name} fue retirado de la base.")
                    st.rerun()
                except Exception:
                    st.error("No se pudo retirar el documento.")
    except Exception as exc:
        print(f"Error listando documentos: {exc}")
        st.warning("No fue posible consultar los documentos de la base.")


def admin_route():
    st.markdown('<div class="sidebar-brand">✳ Memoria<br>de Diseño</div>', unsafe_allow_html=True)
    st.title("Acceso administrativo")
    if not st.session_state.admin_authenticated:
        with st.form("admin_login"):
            password = st.text_input("Contraseña administrativa", type="password")
            submit = st.form_submit_button("Ingresar", type="primary")
        if submit:
            expected = get_secret("ADMIN_PASSWORD")
            if expected and password == expected:
                st.session_state.admin_authenticated = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
    else:
        if st.button("Cerrar sesión administrativa"):
            st.session_state.admin_authenticated = False
            st.rerun()
        admin_panel()


# ============================================================
# 9. INTERFAZ PRINCIPAL Y BARRA LATERAL
# ============================================================

def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="sidebar-brand">✳ Memoria<br>de Diseño</div>', unsafe_allow_html=True)
        st.caption(st.session_state.user.get("email", "Diseñador"))

        if st.button("＋  Nueva conversación", use_container_width=True, type="primary"):
            st.session_state.active_conversation = None
            st.session_state.messages = []
            st.rerun()

        st.markdown('<div class="sidebar-caption">Tu historial</div>', unsafe_allow_html=True)
        conversations = list_conversations()

        if not conversations:
            st.caption("Tus conversaciones aparecerán aquí.")
        for conversation in conversations:
            title = conversation.get("title") or "Conversación"
            short_title = title if len(title) <= 31 else title[:28] + "..."
            if st.button(short_title, key=f"conversation_{conversation['id']}", use_container_width=True):
                load_conversation(conversation["id"])
                st.rerun()

        st.divider()
        st.caption("MEMORIA DE DISEÑO · EQUIPO DE DISEÑO")
        st.caption("La base documental y los módulos internos son administrados de forma privada.")

        if st.button("Cerrar sesión", use_container_width=True):
            logout()


def render_home():
    st.markdown('<div class="eyebrow">Conocimiento compartido · Equipo de diseño</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Memoria de Diseño <span style="color:#92545d">✦</span></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-subtitle">Tu guía de conocimiento para diseñar experiencias, '
        'resolver dudas técnicas y trabajar con mayor autonomía.</div>',
        unsafe_allow_html=True,
    )

    st.markdown("#### ¿Qué necesitas saber hoy?")
    suggestions = [
        "¿Qué criterios debemos considerar al iluminar una fachada?",
        "¿Cómo preparo un arte para impresión desde Rhino e Illustrator?",
        "¿Cómo puedo realizar una operación booleana en Rhino?",
        "¿Qué es una escenografía y cómo se diferencia de un set?",
    ]
    cols = st.columns(2)
    for i, suggestion in enumerate(suggestions):
        with cols[i % 2]:
            if st.button(suggestion, use_container_width=True, key=f"suggestion_{i}"):
                st.session_state.pending_question = suggestion
                st.rerun()

    st.markdown("")
    st.markdown(
        """
        <div class="source-note">
        <b>Un espacio privado para tu trabajo.</b> Tus conversaciones se guardan
        en tu cuenta y no son visibles para los demás integrantes del equipo.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_citations(citations):
    if not citations:
        return
    st.markdown("**Fuentes web consultadas**")
    for citation in citations:
        st.markdown(f"- [{citation['title']}]({citation['url']})")


def main_app():
    render_sidebar()

    if not st.session_state.active_conversation and not st.session_state.messages:
        render_home()
    else:
        st.markdown('<div class="eyebrow">Tu espacio de consulta</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-title" style="font-size:36px">¿En qué seguimos?</div>', unsafe_allow_html=True)

    for index, message in enumerate(st.session_state.messages):
        avatar = "🧑‍🎨" if message["role"] == "user" else "✳️"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    prompt = st.chat_input("Escribe tu consulta sobre diseño...")
    question = prompt or st.session_state.pending_question

    if st.session_state.pending_question:
        st.session_state.pending_question = None

    if question:
        if not st.session_state.active_conversation:
            conversation_id = create_conversation(question)
            if not conversation_id:
                st.error("No se pudo crear tu conversación. Revisa la conexión con la base de datos.")
                return
            st.session_state.active_conversation = conversation_id

        st.session_state.messages.append({"role": "user", "content": question})
        save_message(st.session_state.active_conversation, "user", question)

        with st.chat_message("user", avatar="🧑‍🎨"):
            st.markdown(question)

        with st.chat_message("assistant", avatar="✳️"):
            with st.spinner("Consultando el conocimiento del equipo y, cuando hace falta, internet..."):
                answer, citations = ask_memoria()
            st.markdown(answer)
            render_citations(citations)

        # Guardar la respuesta y los enlaces consultados para conservar el historial.
        stored_answer = answer
        if citations:
            stored_answer += "\n\n**Fuentes web consultadas**\n" + "\n".join(
                f"- [{item['title']}]({item['url']})" for item in citations
            )
        st.session_state.messages.append({"role": "assistant", "content": stored_answer})
        save_message(st.session_state.active_conversation, "assistant", stored_answer)

        # Refresca la lista de conversaciones con el título actualizado.
        st.rerun()


# ============================================================
# 10. ENRUTAMIENTO
# ============================================================

if st.query_params.get("admin") == "1":
    admin_route()
    st.stop()

if not st.session_state.user:
    login_screen()
    st.stop()

main_app()
