import os
from typing import List, Dict
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain.prompts import PromptTemplate
from app.config import get_settings

settings = get_settings()

class RAGEngine:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            model=settings.embedding_model,
            openai_api_key=settings.openai_api_key 
        )
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=0.3,
            openai_api_key= settings.openai_api_key            
        )
        self.vectorstore = None
        self.qa = None

    def load_documents(self, docs_path: str = None) -> List:
        """Load all PDFs from directory"""
        docs_path = docs_path or settings.docs_path

        if not os.path.exists(docs_path):
            raise ValueError(f"Documents path does not exist: {docs_path}")
        
        loader = DirectoryLoader(
            docs_path,
            glob="**/*.pdf",
            loader_cls=PyPDFLoader,
            show_progress=True
        )
        documents = loader.load()

        if not documents:
            raise ValueError(f"No documents found in {docs_path}")
        print(f"Loaded  {len(documents)} document pages")
        return documents
    
    def create_chunks(self, documents:List) -> List:
        """Split documents into chunks"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators = ["n\n", "\n", ". ", " ", ""]
        )
        chunks = text_splitter.split_documents(documents)
        print(f"Created {len(chunks)} chunks")
        return chunks
    
    def build_vectorstore(self, chunks: List, save_path: str = None):
        """Create and save FAISS index"""
        save_path = save_path or settings.vectorstore_path
        
        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        os.makedirs(os.path.dirname(save_path) if os.path.dirname(save_path) else save_path, exist_ok = True)
        self.vectorstore.save_local(save_path)
        print(f"Saved vectorstore to {save_path}")
        

    def load_vectorstore(self, load_path: str = None):
        """Load existing FAISS index"""
        load_path = load_path or settings.vectorstore_path
        
        if not os.path.exists(load_path):
            raise ValueError(f"Vectorstore path does not exist: {load_path}")   
        
        self.vectorstore = FAISS.load_local(
            load_path,
            self.embeddings,
            allow_dangerous_deserialization=True)
        print(f"Loaded vectorstore from {load_path}")
        return self.vectorstore
    
    def setup_qa_chain(self):
        """Create RAG QA chain"""
        prompt_template = """You are a helpful AI assistant that answers questions based on provided documents.

Context from documents:
{context}

Question: {question}

Instructions:
- Answer ONLY based on the context above
- If the answer is not in the context, say "I don't have that information in the provided documents"
- Be concise, accurate, and helpful
- Quote relevant parts when appropriate

Answer:
"""

        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )

        retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": settings.top_k_results}
        )

        self.qa = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": PROMPT}
        )
        print("Created RAG QA chain")


    def query(self, question: str):
        """Ask a question to get answer with sources"""
        if not self.qa:
            raise ValueError("QA chain not set up")
    
        
        print(f"\n Processing query: {question}")

        result = self.qa.invoke({"query": question})
        
        return {
            "question": question,
            "answer": result["result"],
            "sources":[{
                "page" : str(doc.metadata.get("page","N/A")),
                "source": os.path.basename(doc.metadata.get("source","N/A")),
                "content_preview": doc.page_content[:200] + "..."    
            }
            for doc in result["source_documents"]
            ],
            "num_sources": len(result["source_documents"])
        }
    
    def initialize(self, force_rebuild: bool = False):
        """Initialize RAG system - load or build vector store"""
        vectorstore_path = settings.vectorstore_path
        try:
            if force_rebuild:
                print("Force rebuild requested")
                raise FileNotFoundError("Force Rebuild")
            
            print(f"Loading vectorstore from {vectorstore_path}")
            self.load_vectorstore(vectorstore_path)
        
        except (FileNotFoundError, ValueError, RuntimeError):
            print("Vectorstore not found, building new vctorstore")
            documents = self.load_documents()
            chunks = self.create_chunks(documents)
            self.build_vectorstore(chunks)
            
        self.setup_qa_chain()
        print(f"RAG Engine initialized!\n")
        print(f"Config: {settings.llm_model} + {settings.embedding_model}")
        print(f"Vector store: {vectorstore_path}\n")
           