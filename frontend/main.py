
import os
import httpx
import streamlit as st


API_URL = os.getenv(
    "RAG_API_URL",
    "http://127.0.0.1:8000"
)

TOP_K = 5

st.set_page_config(
    page_title="VK Education RAG",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        [data-testid="stSidebar"] {
            border-right: 1px solid rgba(128,128,128,0.2);
        }

        .source-meta {
            color: #888;
            font-size: 0.85rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_sources" not in st.session_state:
    st.session_state.last_sources = []

def get_documents():
    response = httpx.get(
        f"{API_URL}/documents/",
        timeout=15.0,
    )
    response.raise_for_status()
    return response.json()


def ingest_document(url: str):
    response = httpx.post(
        f"{API_URL}/ingest/",
        json={"url": url},
        timeout=120.0,
    )
    response.raise_for_status()
    return response.json()


def ask_question(query: str):
    response = httpx.get(
        f"{API_URL}/ask/",
        params={
            "q": query,
            "top_k": TOP_K,
        },
        timeout=120.0,
    )
    response.raise_for_status()
    return response.json()


with st.sidebar:
    st.title("📚 VK Education RAG")

    st.caption("Интеллектуальный поиск по документам")

    st.divider()

    st.subheader("База знаний")

    # Проверяем подключение к Backend.
    try:
        health_response = httpx.get(
            f"{API_URL}/health",
            timeout=5.0,
        )
        health_response.raise_for_status()

        st.success("Backend подключён")

        documents = get_documents()

    except httpx.HTTPError:
        st.error("Backend недоступен")
        documents = []

    st.metric(
        "Документов в базе",
        len(documents),
    )

    st.divider()

    # Добавление документа.
    st.subheader("Добавить документ")

    with st.form("ingest_form"):
        document_url = st.text_input(
            "URL страницы",
            placeholder="https://example.com/article",
        )

        submitted = st.form_submit_button(
            "Загрузить документ",
            use_container_width=True,
        )

        if submitted:
            if not document_url.strip():
                st.warning("Введите URL документа.")

            else:
                try:
                    with st.spinner("Загружаем и индексируем документ..."):
                        result = ingest_document(document_url.strip())

                    st.success(
                        f"Документ добавлен: {result['title']}"
                    )

                    st.rerun()

                except httpx.HTTPStatusError as exc:
                    detail = exc.response.text
                    st.error(f"Ошибка загрузки: {detail}")

                except httpx.HTTPError as exc:
                    st.error(f"Ошибка соединения: {exc}")

    st.divider()

    # Список документов.
    st.subheader("Загруженные документы")

    if documents:
        for document in documents:
            with st.expander(document["title"]):
                st.caption(
                    f"ID: {document['id']}"
                )

                st.caption(
                    f"Добавлен: {document['created_at']}"
                )

                st.markdown(
                    f"[Открыть оригинал]({document['url']})"
                )
    else:
        st.info("Документов пока нет.")


st.title("AI Assistant")
st.caption(
    "Задавайте вопросы по загруженным документам. "
    "Ответы формируются с помощью Gemini."
)

chat_column, sources_column = st.columns(
    [0.62, 0.38],
    gap="large",
)


with chat_column:
    st.subheader("Диалог")

    # Отображаем историю сообщений.
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Поле ввода вопроса.
    query = st.chat_input(
        "Задайте вопрос по документам..."
    )

    if query:
        st.session_state.messages.append({
            "role": "user",
            "content": query,
        })

        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner("Ищу информацию и формирую ответ..."):
                try:
                    result = ask_question(query)

                    answer = result["answer"]
                    sources = result["sources"]

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                    })

                    st.session_state.last_sources = sources

                except httpx.HTTPStatusError as exc:
                    error_message = (
                        f"Ошибка API: {exc.response.text}"
                    )

                    st.error(error_message)

                except httpx.HTTPError as exc:
                    st.error(
                        f"Не удалось связаться с Backend: {exc}"
                    )

                except (KeyError, ValueError) as exc:
                    st.error(
                        f"Некорректный ответ Backend: {exc}"
                    )

        st.rerun()

with sources_column:
    st.subheader("Источники")

    sources = st.session_state.last_sources

    if sources:
        st.caption(
            f"Найдено фрагментов: {len(sources)}"
        )

        for index, source in enumerate(sources, start=1):
            with st.container(border=True):
                st.markdown(
                    f"**{index}. {source['title']}**"
                )

                st.caption(
                    f"Similarity: {source['similarity']:.3f} "
                    f"· Chunk: {source['chunk_index']}"
                )

                st.markdown(
                    source["text"]
                )

                st.markdown(
                    f"[Открыть документ ↗]({source['url']})"
                )

    else:
        st.info(
            "Источники появятся здесь после первого вопроса."
        )

    st.divider()

    st.caption(
        "Поиск: BAAI/bge-m3 + ChromaDB"
    )
    st.caption(
        "Генерация: Gemini"
    )
