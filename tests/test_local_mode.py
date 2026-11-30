import unittest

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from config import Settings
from rag_engine import RAGEngine


class FixedEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [[1.0, 0.0] for _ in texts]

    def embed_query(self, text):
        return [1.0, 0.0]


class LocalModeTests(unittest.TestCase):
    def test_ai_mode_uses_the_llm_for_answers(self):
        settings = Settings(
            base_url="https://example.test/v1",
            api_key="test-key",
            model_name="test-model",
        )
        engine = RAGEngine(
            settings=settings,
            embeddings=FixedEmbeddings(),
            llm=FakeListChatModel(responses=["Generated answer"]),
            use_ai=True,
        )
        engine.build_vector_store(
            [Document(page_content="Document context.", metadata={"source": "sample.txt"})]
        )

        answer, _ = engine.ask("What does the document say?")

        self.assertEqual(answer, "Generated answer")

    def test_local_mode_returns_retrieved_passages_without_ai_credentials(self):
        settings = Settings(base_url="", api_key="", model_name="")
        engine = RAGEngine(
            settings=settings,
            embeddings=FixedEmbeddings(),
            use_ai=False,
        )
        engine.build_vector_store(
            [
                Document(
                    page_content="The local search result is here.",
                    metadata={"source": "sample.txt"},
                )
            ]
        )

        answer, sources = engine.ask("Where is the local search result?")

        self.assertIn("not AI-generated", answer)
        self.assertIn("The local search result is here.", answer)
        self.assertEqual(len(sources), 1)
        self.assertIsNone(engine.llm)
        self.assertIsNone(engine.chain)


if __name__ == "__main__":
    unittest.main()
