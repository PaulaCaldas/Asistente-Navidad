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

