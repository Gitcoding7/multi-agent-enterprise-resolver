import os
from typing import List
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document


def get_retriever():
    """Initializes an in-memory ChromaDB vector store with sample enterprise SOPs."""
    sample_sops = [
        Document(
            page_content="SOP-101: Password resets and IAM permission updates require user identity verification and manager approval before execution.",
            metadata={"source": "SOP-101", "category": "security"},
        ),
        Document(
            page_content="SOP-204: Standard workflow status checks, SLA timelines, and catalog request inquiries can be answered directly from internal runbooks.",
            metadata={"source": "SOP-204", "category": "general"},
        ),
        Document(
            page_content="SOP-309: Production API integration failures must be retried up to 3 times with exponential backoff before escalating to L2 ops.",
            metadata={"source": "SOP-309", "category": "operations"},
        ),
    ]

    embeddings = OpenAIEmbeddings(
        model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    )
    vectorstore = Chroma.from_documents(
        documents=sample_sops,
        embedding=embeddings,
        collection_name="enterprise_sops",
    )
    return vectorstore.as_retriever(search_kwargs={"k": 2})


def retrieve_sops(query: str) -> List[str]:
    retriever = get_retriever()
    docs = retriever.invoke(query)
    return [f"[{d.metadata.get('source', 'SOP')}] {d.page_content}" for d in docs]
