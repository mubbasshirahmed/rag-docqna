# diagnostic.py
import os
from pathlib import Path

print("="*60)
print("🔍 Diagnostic Check")
print("="*60 + "\n")

# Check 1: Directories
print("1. Directory Structure:")
print(f"   Current dir: {os.getcwd()}")
print(f"   data/documents exists: {Path('data/documents').exists()}")
print(f"   data/vectorstore exists: {Path('data/vectorstore').exists()}")

# Check 2: PDFs
print("\n2. PDF Files:")
pdf_files = list(Path('data/documents').glob('*.pdf')) if Path('data/documents').exists() else []
if pdf_files:
    for pdf in pdf_files:
        print(f"   ✅ {pdf.name}")
else:
    print("   ❌ No PDF files found")

# Check 3: Environment
print("\n3. Environment:")
print(f"   .env exists: {Path('.env').exists()}")
if Path('.env').exists():
    with open('.env') as f:
        for line in f:
            if 'OPENAI_API_KEY' in line:
                key = line.split('=')[1].strip()
                print(f"   ✅ API Key: {key[:10]}...{key[-4:]}")

# Check 4: Config
print("\n4. Configuration:")
try:
    from app.config import get_settings
    settings = get_settings()
    print(f"   ✅ Config loaded")
    print(f"   docs_path: {settings.docs_path}")
    print(f"   vectorstore_path: {settings.vectorstore_path}")
    print(f"   llm_model: {settings.llm_model}")
except Exception as e:
    print(f"   ❌ Config error: {e}")

# Check 5: Imports
print("\n5. Dependencies:")
try:
    import langchain
    print(f"   ✅ langchain: {langchain.__version__}")
except:
    print("   ❌ langchain not installed")

try:
    import langchain_openai
    print("   ✅ langchain_openai installed")
except:
    print("   ❌ langchain_openai not installed")

try:
    import faiss
    print("   ✅ faiss installed")
except:
    print("   ❌ faiss not installed")

print("\n" + "="*60)