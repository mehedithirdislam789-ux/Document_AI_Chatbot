import streamlit as st

from api_client import call


st.set_page_config(
    page_title="Document AI",
    page_icon="📚",
    layout="wide"
)


st.markdown(
    """
    <style>

    .stApp {
        background: radial-gradient(
            ellipse at top right,
            #252044,
            #0b1020 65%
        );
    }

    [data-testid="stSidebar"] {
        background: #15182b;
        border-right: 1px solid #34304f;
    }

    [data-testid="stChatMessage"] {
        background: #1c2238;
        border: 1px solid #34304f;
        border-radius: 16px;
        padding: 12px;
    }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid #615a91;
    }

    h1 {
        color: #d5ceff;
    }

    </style>
    """,
    unsafe_allow_html=True
)


lang = st.sidebar.selectbox(
    "Language / Sprache",
    ["en", "de"],
    format_func=lambda value: (
        "English" if value == "en" else "Deutsch"
    )
)


def t(en, de):

    return de if lang == "de" else en


st.title("Document AI")

st.caption(
    t(
        "Your documents. Your knowledge.",
        "Ihre Dokumente. Ihr Wissen."
    )
)


try:

    docs = call("GET", "/documents")

    chats = call("GET", "/conversations")

    with st.sidebar:

        st.header(
            t("Documents", "Dokumente")
        )

        files = st.file_uploader(
            t("Upload PDFs", "PDFs hochladen"),
            type="pdf",
            accept_multiple_files=True
        )

        if st.button(
            t("Process PDFs", "PDFs verarbeiten"),
            disabled=not files
        ):

            for file in files:

                try:

                    with st.spinner(
                        t(
                            f"Processing {file.name}",
                            f"{file.name} wird verarbeitet"
                        )
                    ):

                        result = call(
                            "POST",
                            "/documents/upload",
                            files={
                                "file": (
                                    file.name,
                                    file.getvalue(),
                                    "application/pdf"
                                )
                            }
                        )

                    st.success(
                        f"{file.name}: "
                        f"{result['chunks']} chunks"
                    )

                except Exception as error:

                    st.error(
                        f"{file.name}: {error}"
                    )

            docs = call("GET", "/documents")

        names = {
            document["id"]: document["name"]
            for document in docs
        }

        st.caption(
            t(
                f"Available documents: {len(docs)}",
                f"Verfügbare Dokumente: {len(docs)}"
            )
        )

        scope = st.radio(
            t("Search scope", "Suchbereich"),
            ["all", "selected"],
            format_func=lambda value: (
                t("All documents", "Alle Dokumente")
                if value == "all"
                else t(
                    "Selected documents",
                    "Ausgewählte Dokumente"
                )
            )
        )

        selected = []

        if scope == "selected":

            selected = st.multiselect(
                t(
                    "Select documents",
                    "Dokumente auswählen"
                ),
                list(names),
                format_func=names.get
            )

        if docs:

            st.divider()

            st.subheader(
                t(
                    "Document management",
                    "Dokumentenverwaltung"
                )
            )

            target = st.selectbox(
                t("Manage document", "Dokument verwalten"),
                list(names),
                format_func=names.get
            )

            confirm_delete = st.checkbox(
                t(
                    "Confirm document deletion",
                    "Dokumentlöschung bestätigen"
                )
            )

            if st.button(
                t("Delete document", "Dokument löschen"),
                disabled=not confirm_delete
            ):

                call(
                    "DELETE",
                    "/documents/" + target
                )

                st.rerun()

        st.divider()

        st.header(
            t("Chat history", "Chatverlauf")
        )

        titles = {
            conversation["id"]: conversation["title"]
            for conversation in chats
        }

        if "next_cid" in st.session_state:

            st.session_state["cid"] = (
                st.session_state.pop("next_cid")
            )

        if st.session_state.get("cid") not in titles:

            st.session_state["cid"] = None

        if st.button(
            t("New chat", "Neuer Chat")
        ):

            st.session_state["cid"] = None

        cid = st.selectbox(
            t("Conversation", "Unterhaltung"),
            [None] + list(titles),
            format_func=lambda value: titles.get(
                value,
                t("New chat", "Neuer Chat")
            ),
            key="cid"
        )

        if cid:

            confirm_chat_delete = st.checkbox(
                t(
                    "Confirm chat deletion",
                    "Chatlöschung bestätigen"
                )
            )

            if st.button(
                t("Delete chat", "Chat löschen"),
                disabled=not confirm_chat_delete
            ):

                call(
                    "DELETE",
                    "/conversations/" + cid
                )

                st.session_state["next_cid"] = None

                st.rerun()

    messages = (
        call(
            "GET",
            f"/conversations/{cid}/messages"
        )
        if cid
        else []
    )

    if not messages:

        st.info(
            t(
                "Upload a PDF and ask a question.",
                "Laden Sie ein PDF hoch und stellen Sie eine Frage."
            )
        )

    for message in messages:

        with st.chat_message(message["role"]):

            st.write(message["content"])

            for source in message["sources"]:

                with st.expander(
                    f'{source["document"]} · '
                    f'{t("Page", "Seite")} '
                    f'{source["page"]}'
                ):

                    st.write(source["excerpt"])

    question = st.chat_input(
        t(
            "Ask your documents...",
            "Fragen Sie Ihre Dokumente..."
        ),
        disabled=(
            not docs
            or (scope == "selected" and not selected)
        )
    )

    if question:

        with st.chat_message("user"):

            st.write(question)

        with st.spinner(
            t(
                "Searching documents and generating answer...",
                "Dokumente werden durchsucht..."
            )
        ):

            result = call(
                "POST",
                "/chat/ask",
                json={
                    "question": question,
                    "document_ids": (
                        None
                        if scope == "all"
                        else selected
                    ),
                    "conversation_id": cid,
                    "language": lang
                }
            )

        st.session_state["next_cid"] = (
            result["conversation_id"]
        )

        st.rerun()


except Exception as error:

    st.error(str(error))