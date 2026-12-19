import hashlib
import tempfile
from pathlib import Path

import pymupdf
import streamlit as st

from app.core.config import load_settings
from app.ingestion.pdf_loader import load_pdf
from app.pipeline.rag import answer_question
from app.processing.chunking import DocumentChunk, chunk_documents


def _load_uploaded_pdf(file_name: str, file_content: bytes) -> list[DocumentChunk]:
    with tempfile.TemporaryDirectory() as temporary_directory:
        pdf_path = Path(temporary_directory) / Path(file_name).name
        pdf_path.write_bytes(file_content)
        pages = load_pdf(str(pdf_path))
    return chunk_documents(pages)


def main() -> None:
    settings = load_settings()
    st.set_page_config(page_title="مساعد PDF", page_icon="📄")
    st.title("مساعد PDF — RAG")
    st.write("ارفع ملف PDF واسأله عن محتواه. ستظهر صفحات المصادر مع كل إجابة.")
    provider_names = {
        "offline": "استخراج محلي",
        "ollama": "Ollama محلي",
        "openai": "OpenAI",
    }
    st.caption(f"مزود الإجابات: {provider_names[settings.llm_provider]}")
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            st.warning("أضف OPENAI_API_KEY في ملف .env لاستخدام OpenAI.")
        elif not settings.openai_allow_pdf_context:
            st.warning(
                "OpenAI محدد، لكن إرسال مقاطع PDF معطل. "
                "فعّل OPENAI_ALLOW_PDF_CONTEXT=true إذا كنت توافق على ذلك."
            )

    uploaded_file = st.file_uploader("اختر ملف PDF", type=["pdf"])
    if uploaded_file is None:
        st.info("ارفع ملف PDF قابلًا لاستخراج النص للبدء.")
        return

    file_content = uploaded_file.getvalue()
    max_size = settings.max_upload_size_mb * 1024 * 1024
    if len(file_content) > max_size:
        st.error(f"حجم الملف يتجاوز الحد المسموح ({settings.max_upload_size_mb} MB).")
        return

    document_hash = hashlib.sha256(file_content).hexdigest()
    if st.session_state.get("document_hash") != document_hash:
        st.session_state["chunks"] = []
        st.session_state["messages"] = []
        try:
            with st.spinner("جارٍ قراءة الملف وتجهيزه..."):
                chunks = _load_uploaded_pdf(uploaded_file.name, file_content)
        except (ValueError, pymupdf.FileDataError) as error:
            st.error(f"تعذرت قراءة ملف PDF: {error}")
            return

        if not chunks:
            st.error(
                "لم أجد نصًا قابلًا للاستخراج. قد يكون الملف ممسوحًا ضوئيًا؛ "
                "دعم OCR غير مفعّل حاليًا."
            )
            return

        st.session_state["document_hash"] = document_hash
        st.session_state["chunks"] = chunks
        st.session_state["messages"] = []
        st.success(f"تم تجهيز {len(chunks)} مقطعًا من {uploaded_file.name}.")

    for message in st.session_state.get("messages", []):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                for source in message["sources"]:
                    with st.expander(
                        f"{source['source']} — الصفحة {source['page']} "
                        f"(درجة المطابقة {source['score']:.2f})"
                    ):
                        st.write(source["text"])

    question = st.chat_input("اكتب سؤالك عن المستند")
    if question:
        st.session_state["messages"].append(
            {"role": "user", "content": question}
        )
        with st.chat_message("user"):
            st.markdown(question)

        try:
            result = answer_question(question, st.session_state["chunks"])
        except RuntimeError as error:
            st.error(str(error))
            return

        with st.chat_message("assistant"):
            st.markdown(result["answer"])
            if not result["used_llm"] and result["sources"]:
                st.caption(
                    "إجابة استخراجية من المقاطع المطابقة. لإجابات مولّدة، "
                    "اختر Ollama أو OpenAI كما هو موضح في README."
                )
            for source in result["sources"]:
                with st.expander(
                    f"{source['source']} — الصفحة {source['page']} "
                    f"(درجة المطابقة {source['score']:.2f})"
                ):
                    st.write(source["text"])

        st.session_state["messages"].append(
            {
                "role": "assistant",
                "content": result["answer"],
                "sources": result["sources"],
            }
        )


if __name__ == "__main__":
    main()