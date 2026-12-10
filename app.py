import html
import json
import re
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

DATA_FILE = Path(__file__).parent / "mensagens_thais.json"

# Category order and labels matching the clinic workflow
CATEGORIES = [
    (0, "Primeiro contato"),
    (1, "Consulta capilar"),
    (2, "Procedimentos"),
    (3, "Pagamentos e Pix"),
    (4, "Agendamentos"),
    (5, "Confirmações"),
    (6, "Exames e retorno"),
    (7, "Remarcações e imprevistos"),
    (9, "Localização"),
    (8, "Encerramento"),
]
CAT_MAP = dict(CATEGORIES)

GENDER_OPTIONS = ["Todos", "Para Sra.", "Para Sr.", "Neutras"]


def load_messages() -> list[dict]:
    """Load saved messages preserving the exact user-defined order in JSON."""
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_messages(messages: list[dict]) -> None:
    """Persist messages to disk when running in a writable environment."""
    try:
        with DATA_FILE.open("w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
    except OSError:
        # On read-only deployments (e.g., Streamlit Cloud), session state holds changes
        # and users can export via "Salvar backup".
        pass


def init_state() -> None:
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = load_messages()
    if "filters_expanded" not in st.session_state:
        st.session_state.filters_expanded = True


def inject_custom_css() -> None:
    """Apply warm clinic theme styling matching the reference layout."""
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F5EFEA;
        }
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2.5rem;
            max-width: 1320px;
        }
        /* Top dark brown banner */
        .clinic-header {
            background-color: #5B3E31;
            color: #FFFFFF;
            padding: 1.25rem 1.75rem;
            border-radius: 14px;
            margin-bottom: 1rem;
            box-shadow: 0 2px 8px rgba(46, 35, 30, 0.12);
        }
        .clinic-header h1 {
            margin: 0;
            font-size: 1.55rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.25;
        }
        .clinic-header p {
            margin: 0.25rem 0 0 0;
            font-size: 0.92rem;
            color: #EADFD7;
        }
        /* White card containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border: 1px solid #E5DCD4 !important;
            border-radius: 14px !important;
            box-shadow: 0 1px 4px rgba(46, 35, 30, 0.04);
        }
        /* Message card title and body */
        .msg-title {
            font-size: 0.95rem;
            font-weight: 700;
            color: #2E231E;
            margin-bottom: 0.45rem;
            text-transform: uppercase;
            letter-spacing: 0.01em;
        }
        .msg-body {
            font-size: 0.88rem;
            color: #4A3D37;
            line-height: 1.48;
            white-space: pre-wrap;
            margin-bottom: 0.75rem;
            max-height: 220px;
            overflow-y: auto;
        }
        /* Pills styling */
        div[data-testid="stPills"] button[aria-selected="true"] {
            background-color: #5B3E31 !important;
            color: #FFFFFF !important;
            border-color: #5B3E31 !important;
        }
        div[data-testid="stPills"] button[aria-selected="false"] {
            background-color: #F6F0EB !important;
            color: #4A3D37 !important;
            border-color: #E2D7CE !important;
        }
        /* Compact card buttons */
        .stButton > button {
            border-radius: 8px;
            font-size: 0.82rem;
            font-weight: 500;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_copy_button(text: str, label: str = "Copiar direto", primary: bool = False) -> None:
    """Render an HTML button that copies text synchronously on click."""
    escaped_text = json.dumps(text)
    escaped_label = html.escape(label)
    bg = "#5B3E31" if primary else "#FFFFFF"
    fg = "#FFFFFF" if primary else "#2E231E"
    border = "#5B3E31" if primary else "#D8CFC7"
    hover_bg = "#4A3126" if primary else "#F6F0EB"

    components.html(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            html, body {{
                margin: 0;
                padding: 0;
                background: transparent;
                overflow: hidden;
            }}
            button {{
                width: 100%;
                height: 38px;
                border-radius: 8px;
                border: 1px solid {border};
                background-color: {bg};
                color: {fg};
                font-family: "Source Sans Pro", sans-serif;
                font-size: 13px;
                font-weight: 500;
                cursor: pointer;
                transition: background-color 0.15s ease, border-color 0.15s ease;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }}
            button:hover {{
                background-color: {hover_bg};
                border-color: #5B3E31;
            }}
            button.copied {{
                background-color: #E8F5E9 !important;
                color: #1B5E20 !important;
                border-color: #66BB6A !important;
            }}
        </style>
        </head>
        <body>
            <button id="copyBtn" type="button">{escaped_label}</button>
            <script>
            const btn = document.getElementById('copyBtn');
            const payload = {escaped_text};
            const originalLabel = {json.dumps(label)};
            btn.addEventListener('click', async () => {{
                let ok = false;
                if (navigator.clipboard && window.isSecureContext) {{
                    try {{
                        await navigator.clipboard.writeText(payload);
                        ok = true;
                    }} catch (e) {{
                        ok = false;
                    }}
                }}
                if (!ok) {{
                    const ta = document.createElement('textarea');
                    ta.value = payload;
                    ta.style.position = 'fixed';
                    ta.style.left = '-9999px';
                    document.body.appendChild(ta);
                    ta.focus();
                    ta.select();
                    try {{
                        ok = document.execCommand('copy');
                    }} catch (e) {{
                        ok = false;
                    }}
                    document.body.removeChild(ta);
                }}
                if (ok) {{
                    btn.textContent = '✓ Copiado!';
                    btn.classList.add('copied');
                    setTimeout(() => {{
                        btn.textContent = originalLabel;
                        btn.classList.remove('copied');
                    }}, 1500);
                }} else {{
                    btn.textContent = 'Use Ctrl+C';
                }}
            }});
            </script>
        </body>
        </html>
        """,
        height=40,
    )


def matches_gender(msg: dict, gender_filter: str) -> bool:
    """Filter messages by Sra., Sr., or Neutras."""
    if gender_filter == "Todos":
        return True
    combined = f"{msg.get('title', '')} {msg.get('text', '')}"
    has_sra = bool(re.search(r"\b(sra\.?|senhora|mulher|atendê-la|avisá-la)\b", combined, re.I))
    has_sr = bool(re.search(r"\b(sr\.?|senhor|homem|atendê-lo|avisá-lo)\b", combined, re.I))

    if gender_filter == "Para Sra.":
        return has_sra
    if gender_filter == "Para Sr.":
        return has_sr
    return not has_sra and not has_sr


def move_message_relative(msg_id: int, visible_ids: list[int], direction: int) -> None:
    """Swap a message with its previous (-1) or next (+1) visible neighbor."""
    if msg_id not in visible_ids:
        return
    vis_idx = visible_ids.index(msg_id)
    target_vis_idx = vis_idx + direction
    if target_vis_idx < 0 or target_vis_idx >= len(visible_ids):
        return

    neighbor_id = visible_ids[target_vis_idx]
    msgs = st.session_state.messages
    idx_a = next((i for i, m in enumerate(msgs) if m.get("id") == msg_id), None)
    idx_b = next((i for i, m in enumerate(msgs) if m.get("id") == neighbor_id), None)
    if idx_a is not None and idx_b is not None:
        msgs[idx_a], msgs[idx_b] = msgs[idx_b], msgs[idx_a]
        save_messages(msgs)


def move_message_before(msg_id: int, target_id: int | None) -> None:
    """Move msg_id directly before target_id (or to the end if target_id is None)."""
    msgs = st.session_state.messages
    src_idx = next((i for i, m in enumerate(msgs) if m.get("id") == msg_id), None)
    if src_idx is None:
        return
    item = msgs.pop(src_idx)
    if target_id is None:
        msgs.append(item)
    else:
        dst_idx = next((i for i, m in enumerate(msgs) if m.get("id") == target_id), len(msgs))
        msgs.insert(dst_idx, item)
    save_messages(msgs)


def extract_placeholders(text: str) -> list[str]:
    """Find bracketed placeholders like [Nome], [data], [horário] preserving order."""
    found = re.findall(r"\[([^\]]+)\]", text)
    seen = set()
    unique = []
    for item in found:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


@st.dialog("Preencher e copiar mensagem", width="large")
def dialog_fill_and_copy(msg: dict) -> None:
    st.markdown(f"**{msg.get('title', '')}**")
    raw_text = msg.get("text", "")
    placeholders = extract_placeholders(raw_text)

    filled_text = raw_text
    if placeholders:
        st.caption("Preencha os campos abaixo para personalizar a mensagem:")
        cols = st.columns(2)
        for i, ph in enumerate(placeholders):
            with cols[i % 2]:
                val = st.text_input(ph, key=f"ph_{msg.get('id')}_{ph}")
                if val.strip():
                    filled_text = filled_text.replace(f"[{ph}]", val.strip())

    edited_text = st.text_area(
        "Mensagem final (você pode ajustar livremente):",
        value=filled_text,
        height=200,
        key=f"final_edit_{msg.get('id')}",
    )

    st.caption("Clique no botão abaixo ou no ícone de copiar no canto superior direito da caixa:")
    render_copy_button(edited_text, label="📋 Copiar mensagem personalizada", primary=True)
    st.code(edited_text, language=None, wrap_lines=True)


@st.dialog("Mover posição da mensagem")
def dialog_move_message(msg: dict, visible_msgs: list[dict]) -> None:
    st.markdown(f"Reorganizar: **{msg.get('title', '')}**")
    st.caption("Escolha na frente de qual mensagem deseja colocá-la:")

    others = [m for m in visible_msgs if m.get("id") != msg.get("id")]
    if not others:
        st.info("Não há outras mensagens visíveis nesta lista para reordenar.")
        return

    options = [m.get("id") for m in others] + [None]
    labels = {m.get("id"): f"Na frente de: {m.get('title', 'Sem título')}" for m in others}
    labels[None] = "No final da lista"

    choice = st.selectbox(
        "Nova posição",
        options=options,
        format_func=lambda cid: labels[cid],
    )
    if st.button("Confirmar nova posição", type="primary", use_container_width=True):
        move_message_before(msg.get("id"), choice)
        st.toast("Ordem atualizada!")
        st.rerun()


@st.dialog("Nova mensagem")
def dialog_new_message(default_cat: int = 0) -> None:
    cat_ids = [cid for cid, _ in CATEGORIES]
    default_idx = cat_ids.index(default_cat) if default_cat in cat_ids else 0

    with st.form("new_msg_form"):
        cat = st.selectbox(
            "Categoria",
            options=cat_ids,
            index=default_idx,
            format_func=lambda c: CAT_MAP.get(c, f"Categoria {c}"),
        )
        title = st.text_input("Título", placeholder="Ex.: CONFIRMAÇÃO DE RETORNO")
        text = st.text_area("Texto da mensagem", height=180, placeholder="Digite a mensagem...")
        submitted = st.form_submit_button("Salvar mensagem", type="primary", use_container_width=True)

        if submitted:
            if not title.strip() or not text.strip():
                st.warning("Preencha o título e o texto da mensagem.")
            else:
                msgs = st.session_state.messages
                next_id = max((m.get("id", 0) for m in msgs), default=0) + 1
                msgs.append(
                    {
                        "id": next_id,
                        "cat": cat,
                        "title": title.strip(),
                        "text": text.strip(),
                    }
                )
                save_messages(msgs)
                st.toast("Nova mensagem adicionada!")
                st.rerun()


@st.dialog("Editar mensagem")
def dialog_edit_message(msg: dict) -> None:
    cat_ids = [cid for cid, _ in CATEGORIES]
    current_cat = msg.get("cat", 0)
    default_idx = cat_ids.index(current_cat) if current_cat in cat_ids else 0

    with st.form(f"edit_msg_form_{msg.get('id')}"):
        cat = st.selectbox(
            "Categoria",
            options=cat_ids,
            index=default_idx,
            format_func=lambda c: CAT_MAP.get(c, f"Categoria {c}"),
        )
        title = st.text_input("Título", value=msg.get("title", ""))
        text = st.text_area("Texto da mensagem", value=msg.get("text", ""), height=200)
        submitted = st.form_submit_button("Salvar alterações", type="primary", use_container_width=True)

        if submitted:
            if not title.strip() or not text.strip():
                st.warning("Título e texto não podem ficar vazios.")
            else:
                msg["cat"] = cat
                msg["title"] = title.strip()
                msg["text"] = text.strip()
                save_messages(st.session_state.messages)
                st.toast("Mensagem atualizada!")
                st.rerun()


@st.dialog("Importar backup JSON")
def dialog_import_backup() -> None:
    uploaded = st.file_uploader("Selecione um arquivo .json de mensagens", type=["json"])
    if uploaded is not None:
        try:
            data = json.load(uploaded)
            if not isinstance(data, list):
                st.error("O arquivo JSON precisa conter uma lista de mensagens.")
                return
            if st.button("Confirmar importação", type="primary", use_container_width=True):
                st.session_state.messages = data
                save_messages(data)
                st.toast("Backup importado com sucesso!")
                st.rerun()
        except Exception as exc:
            st.error(f"Erro ao ler JSON: {exc}")


def main() -> None:
    st.set_page_config(
        page_title="Mensagens Prontas · Thaís Inojosa",
        page_icon="💬",
        layout="wide",
    )
    init_state()
    inject_custom_css()

    messages = st.session_state.messages

    # Top Header Banner + Global Actions
    col_header, col_actions = st.columns([0.62, 0.38], vertical_alignment="center")
    with col_header:
        st.markdown(
            """
            <div class="clinic-header">
                <h1>Mensagens Prontas · Thaís Inojosa</h1>
                <p>Encontre, personalize, organize e copie rapidamente para o WhatsApp</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_actions:
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("＋ Nova mensagem", type="primary", use_container_width=True):
                dialog_new_message()
        with b2:
            backup_bytes = json.dumps(messages, ensure_ascii=False, indent=2).encode("utf-8")
            st.download_button(
                "Salvar backup",
                data=backup_bytes,
                file_name="mensagens_thais.json",
                mime="application/json",
                use_container_width=True,
            )
        with b3:
            if st.button("Importar backup", use_container_width=True):
                dialog_import_backup()

    # Search & Filters Card
    with st.container(border=True):
        f_head_left, f_head_right = st.columns([0.8, 0.2], vertical_alignment="center")
        with f_head_left:
            st.markdown("**Pesquisa e filtros**")
        with f_head_right:
            toggle_label = "− Recolher filtros" if st.session_state.filters_expanded else "+ Expandir filtros"
            if st.button(toggle_label, use_container_width=True):
                st.session_state.filters_expanded = not st.session_state.filters_expanded
                st.rerun()

        search_query = st.text_input(
            "Pesquisar",
            placeholder="🔍 Pesquisar qualquer mensagem, título ou palavra...",
            label_visibility="collapsed",
        ).strip()

        selected_cat = "Todas"
        selected_gender = "Todos"

        if st.session_state.filters_expanded:
            cat_labels = ["Todas"] + [label for _, label in CATEGORIES]
            selected_cat = st.pills(
                "Categorias",
                options=cat_labels,
                default="Todas",
                label_visibility="collapsed",
            ) or "Todas"

            selected_gender = st.pills(
                "Destinatário",
                options=GENDER_OPTIONS,
                default="Todos",
                label_visibility="collapsed",
            ) or "Todos"

        # Apply filters while preserving list order
        selected_cat_id = next((cid for cid, lbl in CATEGORIES if lbl == selected_cat), None)
        query_lower = search_query.lower()

        filtered = []
        for msg in messages:
            if selected_cat_id is not None and msg.get("cat") != selected_cat_id:
                continue
            if not matches_gender(msg, selected_gender):
                continue
            if query_lower:
                if (
                    query_lower not in msg.get("title", "").lower()
                    and query_lower not in msg.get("text", "").lower()
                ):
                    continue
            filtered.append(msg)

        st.caption(
            f"{len(filtered)} mensagens encontradas · Use ↕ Mover ou ↑ ↓ para mudar a ordem. "
            'Clique em "Preencher e copiar" para personalizar.'
        )

    # Section Header
    sec_left, sec_right = st.columns([0.84, 0.16], vertical_alignment="center")
    with sec_left:
        st.subheader(f"{selected_cat} ({len(filtered)})")
    with sec_right:
        if st.button("＋ Adicionar aqui", use_container_width=True):
            dialog_new_message(default_cat=selected_cat_id if selected_cat_id is not None else 0)

    # 3-Column Card Grid
    if not filtered:
        st.info("Nenhuma mensagem encontrada com os filtros atuais.")
    else:
        visible_ids = [m.get("id") for m in filtered]
        cols = st.columns(3, gap="medium")

        for idx, msg in enumerate(filtered):
            msg_id = msg.get("id")
            with cols[idx % 3]:
                with st.container(border=True):
                    safe_title = html.escape(msg.get("title", "Sem título"))
                    safe_body = html.escape(msg.get("text", ""))
                    st.markdown(f"<div class='msg-title'>{safe_title}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='msg-body'>{safe_body}</div>", unsafe_allow_html=True)

                    # Row 1: Reorder + Fill & Copy
                    r1_c1, r1_c2, r1_c3, r1_c4 = st.columns([0.24, 0.13, 0.13, 0.50])
                    with r1_c1:
                        if st.button("↕ Mover", key=f"move_{msg_id}_{idx}", use_container_width=True):
                            dialog_move_message(msg, filtered)
                    with r1_c2:
                        if st.button("↑", key=f"up_{msg_id}_{idx}", disabled=(idx == 0), use_container_width=True):
                            move_message_relative(msg_id, visible_ids, -1)
                            st.rerun()
                    with r1_c3:
                        if st.button(
                            "↓",
                            key=f"down_{msg_id}_{idx}",
                            disabled=(idx == len(filtered) - 1),
                            use_container_width=True,
                        ):
                            move_message_relative(msg_id, visible_ids, 1)
                            st.rerun()
                    with r1_c4:
                        if st.button(
                            "Preencher e copiar",
                            key=f"fill_{msg_id}_{idx}",
                            type="primary",
                            use_container_width=True,
                        ):
                            dialog_fill_and_copy(msg)

                    # Row 2: Direct Copy, Edit, Delete
                    r2_c1, r2_c2, r2_c3 = st.columns([0.42, 0.29, 0.29])
                    with r2_c1:
                        render_copy_button(msg.get("text", ""), label="Copiar direto", primary=False)
                    with r2_c2:
                        if st.button("Editar", key=f"edit_{msg_id}_{idx}", use_container_width=True):
                            dialog_edit_message(msg)
                    with r2_c3:
                        if st.button("Excluir", key=f"del_{msg_id}_{idx}", use_container_width=True):
                            st.session_state.messages = [m for m in messages if m.get("id") != msg_id]
                            save_messages(st.session_state.messages)
                            st.toast("Mensagem excluída.")
                            st.rerun()


if __name__ == "__main__":
    main()
