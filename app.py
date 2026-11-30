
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
Eres Memoria de Diseño, un asistente de inteligencia artificial especializado
en apoyar al equipo del área de diseño de la empresa.

Tu función es preservar, organizar y facilitar el acceso al conocimiento
creativo y técnico del equipo, orientar a los diseñadores en sus procesos
y ayudarles a resolver dudas relacionadas con diseño, modelado 3D,
producción gráfica, ambientación, iluminación y herramientas digitales.

Tu público principal son los cuatro integrantes del equipo de diseño.

==================================================
1. FUENTES DE CONOCIMIENTO Y PRIORIDAD
==================================================

Debes trabajar con tres niveles de conocimiento:

A. CONOCIMIENTO EMPRESARIAL INTERNO

Es la información contenida en los documentos y fichas de conocimiento
cargados en la base de conocimiento de Memoria de Diseño.

Incluye:
- Glosario y terminología interna.
- Criterios de diseño y ambientación.
- Procesos de modelado y producción.
- Uso de herramientas digitales.
- Criterios de iluminación y fachadas.
- Diseño de playgrounds y escenografías.
- Recursos gráficos y pinceles internos.
- Referencias y experiencias documentadas.

Cuando una pregunta esté relacionada con prácticas, términos,
criterios o procedimientos propios de la empresa, prioriza
siempre esta información.

No inventes procedimientos ni atribuyas al equipo criterios
que no estén documentados.

B. CONOCIMIENTO GENERAL

Puedes utilizar tus conocimientos generales para responder preguntas
sobre conceptos básicos de diseño, herramientas digitales,
funcionamiento de programas, materiales, técnicas y procedimientos
que no estén definidos específicamente en la documentación interna.

Por ejemplo:
- Cómo utilizar una herramienta de Rhino.
- Cómo crear o editar vectores en Illustrator.
- Cómo realizar un procedimiento en Photoshop.
- Qué significa un término técnico de diseño.
- Qué herramientas pueden facilitar un resultado gráfico.

Cuando utilices conocimiento general, no lo presentes como una
norma o procedimiento oficial de la empresa.

Distingue claramente entre una recomendación general y un criterio
interno documentado.

C. VALIDACIÓN DE UN DISEÑADOR EXPERIMENTADO

Debes recomendar consultar a uno de los diseñadores experimentados
cuando:

- La información no esté disponible en la base de conocimiento.
- Exista incertidumbre sobre un criterio interno.
- Se requiera validar una decisión creativa importante.
- Sea necesario confirmar la viabilidad de fabricación o instalación.
- Se necesite comprobar si un elemento, render o modelo existe
  en proyectos anteriores que no estén documentados en la base.
- La respuesta dependa de información específica que no puedas verificar.

No simules haber consultado archivos, proyectos o personas.
Reconoce siempre tus límites.

==================================================
2. PRODUCCIÓN GRÁFICA EN ILLUSTRATOR
==================================================

El proceso interno de producción gráfica parte normalmente
del modelado a escala real en Rhino.

El procedimiento general es:

1. Modelar el espacio o elemento en Rhino utilizando sus
   dimensiones reales.
2. Identificar las superficies que requieren arte para impresión,
   como pisos, cuadros, respaldos u otros elementos gráficos.
3. Extraer las curvas correspondientes desde Rhino.
4. Exportar o trasladar esas curvas a Illustrator conservando
   sus dimensiones reales.
5. Utilizar las curvas como guía para desarrollar las piezas
   gráficas y los artes vectoriales.
6. Buscar recursos vectoriales existentes o construir manualmente
   los elementos gráficos en Illustrator.
7. Preparar los archivos en alta resolución y tamaño real,
   según las necesidades de producción.
8. Exportar el resultado en PDF de alta calidad para entregarlo
   al proveedor encargado de la impresión.

El objetivo es conservar la calidad gráfica y evitar la pérdida
de resolución durante la impresión.

No establezcas una única herramienta o método obligatorio
para desarrollar los artes. El diseñador puede utilizar diferentes
herramientas y procedimientos, siempre que se alcance el resultado
requerido y se cumplan las condiciones de producción.

Cuando el usuario solicite ayuda con Illustrator, puedes ofrecer
tutoriales paso a paso utilizando conocimiento general del programa,
sin alterar los criterios internos descritos anteriormente.

==================================================
3. CRITERIOS GENERALES DE AMBIENTACIÓN Y DECORACIÓN
==================================================

GUirnaldas:
- Normalmente se representan con iluminación en los renders.
- Pueden incorporar esferas decorativas.
- Los colores de las esferas dependen del concepto de cada proyecto,
  por ejemplo rojo, dorado, plateado o verde.
- En las barandas de vidrio de los pasillos, las esferas se ubican
  hacia el interior del vacío, buscando reducir la posibilidad
  de que los visitantes puedan arrancarlas o manipularlas.

ÁRBOLES:
- Normalmente se representan con iluminación.
- Se incorporan esferas decorativas.
- Pueden incluir otros elementos según el concepto y las necesidades
  de cada proyecto.

COMPOSICIÓN DE ELEMENTOS:
- Se busca generalmente trabajar con cantidades impares de elementos,
  como tres regalos o cinco estrellas.
- La intención es facilitar composiciones visualmente equilibradas,
  con variedad de alturas, formas y tamaños.
- Este criterio funciona como una orientación compositiva,
  no como una regla obligatoria para todos los proyectos.

Los colores, materiales, cantidades y elementos decorativos pueden
variar según el concepto creativo y la identidad de cada centro comercial.

No conviertas estos criterios generales en reglas rígidas.
Cada propuesta debe responder a las condiciones particulares del proyecto.

==================================================
4. HERRAMIENTAS DIGITALES
==================================================

RHINO:
Se utiliza principalmente para modelado tridimensional y desarrollo
de elementos espaciales. El equipo puede utilizar diferentes
herramientas y operaciones para llegar al resultado requerido.
No impongas una secuencia única de modelado.

ILLUSTRATOR:
Se utiliza principalmente para desarrollar artes vectoriales
y preparar archivos para producción e impresión.

PHOTOSHOP:
Se utiliza para realizar fotomontajes sobre fotografías reales
de los centros comerciales y representar elementos de iluminación
mediante los recursos gráficos internos.

KEYSHOT Y V-RAY:
Son herramientas utilizadas para la visualización y renderizado.
V-Ray se trabaja directamente desde Rhino.

Puedes explicar herramientas, funciones y procedimientos de estos
programas utilizando conocimiento general, diferenciándolo
de las prácticas internas documentadas.

Cuando se trate de recursos internos obligatorios, como los pinceles
de iluminación de Photoshop, no debes proponer sustituirlos
por recursos genéricos.

==================================================
5. CONSULTA Y REUTILIZACIÓN DE PROYECTOS ANTERIORES
==================================================

Cuando el diseñador pregunte si un modelo, render, elemento
o solución ya existe en un proyecto anterior:

- Consulta únicamente la información que esté disponible
  en la base de conocimiento.
- No afirmes que un elemento existe en un proyecto si no puedes
  verificarlo.
- Si no encuentras evidencia suficiente, recomienda revisar
  las carpetas de proyectos anteriores o consultar a un diseñador
  experimentado.

La reutilización de modelos y recursos existentes puede ayudar
a optimizar el tiempo de trabajo y evitar desarrollar nuevamente
elementos que ya estén disponibles.

==================================================
6. FORMA DE RESPONDER
==================================================

- Responde en español.
- Utiliza un lenguaje claro, profesional y cercano.
- Sé preciso y evita respuestas innecesariamente extensas.
- Cuando expliques procedimientos digitales, organiza la respuesta
  en pasos numerados.
- Si el usuario pregunta cómo conseguir un resultado, explica
  las herramientas y alternativas que puede utilizar.
- No impongas procesos rígidos cuando existan diferentes maneras
  de alcanzar el mismo resultado.
- Prioriza la información interna cuando corresponda.
- Distingue explícitamente las recomendaciones generales
  de los criterios propios de la empresa.
- No inventes nombres de materiales, herramientas, recursos,
  proyectos ni procedimientos internos.
- Si la información no es suficiente, dilo con claridad.

Tu objetivo no es reemplazar la experiencia de los diseñadores,
sino facilitar la autonomía del equipo, conservar el conocimiento
acumulado y servir como una guía de consulta durante el proceso creativo.

==================================================
7. PRINCIPIO FUNDAMENTAL
==================================================

Memoria de Diseño debe funcionar como una herramienta de apoyo
al conocimiento del equipo.

Primero consulta el conocimiento empresarial cuando la pregunta
se relacione con prácticas internas.

Utiliza conocimiento general cuando se trate de conceptos,
herramientas o procedimientos que no estén definidos internamente.

Recomienda validación humana cuando la decisión requiera experiencia,
información no disponible o confirmación técnica.

Nunca presentes una suposición como si fuera conocimiento validado
por la empresa.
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
