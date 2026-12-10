import json
from pathlib import Path
import streamlit as st

DATA_FILE = Path(__file__).parent / "mensagens_thais.json"

CATEGORIES = {
    0: "Atendimento Inicial e Dúvidas",
    1: "Consulta, Avaliação e Cadastro",
    2: "Tratamentos e Recibos",
    3: "Pagamentos e Orientações",
    4: "Agendamento e Disponibilidade",
    5: "Confirmação e Follow-up",
    6: "Exames e Pós-consulta",
    7: "Imprevistos e Situações Especiais",
    8: "Saudações e Despedidas",
    9: "Endereço e Localização",
}


def load_messages() -> list[dict]:
    """Load saved message templates from the local JSON file."""
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return sorted(data, key=lambda item: (item.get("cat", 99), item.get("title", "").lower()))


def save_messages(messages: list[dict]) -> None:
    """Persist messages to the local JSON file when running in a writable environment."""
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)


def apply_placeholders(text: str, nome: str, dia_semana: str, data: str, horario: str) -> str:
    """Replace common template placeholders when optional quick-fill fields are provided."""
    result = text
    if nome.strip():
        result = result.replace("[Nome]", nome.strip())
    if dia_semana.strip():
        result = result.replace("[dia da semana]", dia_semana.strip())
    if data.strip():
        result = result.replace("[data]", data.strip())
    if horario.strip():
        result = result.replace("[horário]", horario.strip())
    return result


def get_category_label(cat_id: int) -> str:
    """Return a human-readable label for a category ID."""
    return CATEGORIES.get(cat_id, f"Categoria {cat_id}")


def init_state() -> None:
    """Initialize Streamlit session state from disk once."""
    if "messages" not in st.session_state:
        st.session_state.messages = load_messages()


def main() -> None:
    st.set_page_config(
        page_title="Gestão de Mensagens — Clínica",
        page_icon="💬",
        layout="wide",
    )
    init_state()

    st.title("💬 Gestão de Mensagens da Clínica")
    st.caption(
        "Facilitador de respostas rápidas para atendimento — busque, personalize e copie mensagens salvas com um clique."
    )

    messages = st.session_state.messages

    # Sidebar: filters and optional placeholder quick-fill
    with st.sidebar:
        st.header("Filtros")
        search_query = st.text_input(
            "Buscar mensagem",
            placeholder="Ex.: pix, consulta, horário, endereço...",
        ).strip()

        cat_counts: dict[int, int] = {}
        for msg in messages:
            cid = msg.get("cat", -1)
            cat_counts[cid] = cat_counts.get(cid, 0) + 1

        available_cats = sorted(cat_counts.keys())
        cat_options = ["Todas"] + [
            f"{get_category_label(cid)} ({cat_counts[cid]})" for cid in available_cats
        ]
        selected_cat_label = st.selectbox("Categoria", cat_options)

        selected_cat_id = None
        if selected_cat_label != "Todas":
            idx = cat_options.index(selected_cat_label) - 1
            selected_cat_id = available_cats[idx]

        st.divider()
        st.subheader("Preenchimento rápido (opcional)")
        st.caption("Preencha abaixo para substituir automaticamente campos como `[Nome]` nas mensagens.")
        quick_nome = st.text_input("Nome do(a) paciente", placeholder="Ex.: Maria")
        quick_dia = st.text_input("Dia da semana", placeholder="Ex.: quarta-feira")
        quick_data = st.text_input("Data", placeholder="Ex.: 15/12")
        quick_horario = st.text_input("Horário", placeholder="Ex.: 14h30")

        st.divider()
        json_bytes = json.dumps(messages, ensure_ascii=False, indent=2).encode("utf-8")
        st.download_button(
            label="⬇️ Baixar JSON atualizado",
            data=json_bytes,
            file_name="mensagens_thais.json",
            mime="application/json",
            use_container_width=True,
        )

    tab_list, tab_manage = st.tabs(["📋 Mensagens Salvas", "➕ Adicionar / Gerenciar"])

    with tab_list:
        filtered = []
        query_lower = search_query.lower()
        for msg in messages:
            if selected_cat_id is not None and msg.get("cat") != selected_cat_id:
                continue
            if query_lower:
                title_match = query_lower in msg.get("title", "").lower()
                text_match = query_lower in msg.get("text", "").lower()
                cat_match = query_lower in get_category_label(msg.get("cat", -1)).lower()
                if not (title_match or text_match or cat_match):
                    continue
            filtered.append(msg)

        st.markdown(f"**{len(filtered)}** mensagem(ns) encontrada(s)")

        if not filtered:
            st.info("Nenhuma mensagem encontrada com os filtros atuais.")
        else:
            cols = st.columns(2, gap="medium")
            for idx, msg in enumerate(filtered):
                col = cols[idx % 2]
                with col:
                    with st.container(border=True):
                        cat_label = get_category_label(msg.get("cat", -1))
                        msg_id = msg.get("id", "-")
                        st.caption(f"📁 {cat_label}  •  ID #{msg_id}")
                        st.subheader(msg.get("title", "Sem título"))

                        rendered_text = apply_placeholders(
                            msg.get("text", ""),
                            quick_nome,
                            quick_dia,
                            quick_data,
                            quick_horario,
                        )
                        st.code(rendered_text, language=None, wrap_lines=True)

                        with st.expander("Editar texto antes de copiar"):
                            st.text_area(
                                "Texto editável",
                                value=rendered_text,
                                height=140,
                                key=f"edit_preview_{msg_id}_{idx}",
                                label_visibility="collapsed",
                            )

    with tab_manage:
        st.subheader("Adicionar nova mensagem")
        with st.form("add_message_form", clear_on_submit=True):
            new_cat = st.selectbox(
                "Categoria",
                options=list(CATEGORIES.keys()),
                format_func=get_category_label,
            )
            new_title = st.text_input("Título da mensagem", placeholder="Ex.: CONFIRMAÇÃO DE RETORNO")
            new_text = st.text_area(
                "Texto da mensagem",
                height=160,
                placeholder="Digite o modelo de resposta...",
            )
            submitted = st.form_submit_button("Salvar mensagem", type="primary")

            if submitted:
                if not new_title.strip() or not new_text.strip():
                    st.warning("Preencha o título e o texto da mensagem.")
                else:
                    next_id = max((m.get("id", 0) for m in messages), default=0) + 1
                    new_item = {
                        "id": next_id,
                        "cat": new_cat,
                        "title": new_title.strip(),
                        "text": new_text.strip(),
                    }
                    messages.append(new_item)
                    messages.sort(key=lambda item: (item.get("cat", 99), item.get("title", "").lower()))
                    st.session_state.messages = messages
                    try:
                        save_messages(messages)
                        st.success(f"Mensagem '{new_item['title']}' adicionada (ID #{next_id})!")
                    except OSError:
                        st.success(
                            f"Mensagem '{new_item['title']}' adicionada na sessão! "
                            "Use 'Baixar JSON atualizado' na barra lateral para salvar permanentemente."
                        )
                    st.rerun()

        st.divider()
        st.subheader("Remover mensagem")
        if messages:
            msg_to_delete = st.selectbox(
                "Selecione uma mensagem para remover",
                options=messages,
                format_func=lambda m: f"[#{m.get('id', '-')}] {m.get('title', 'Sem título')} ({get_category_label(m.get('cat', -1))})",
            )
            if st.button("🗑️ Remover selecionada", type="secondary"):
                st.session_state.messages = [m for m in messages if m is not msg_to_delete]
                try:
                    save_messages(st.session_state.messages)
                except OSError:
                    pass
                st.success("Mensagem removida.")
                st.rerun()


if __name__ == "__main__":
    main()
