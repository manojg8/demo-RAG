from pathlib import Path
from typing import List, Dict, Any
from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from langchain_community.document_loaders import Docx2txtLoader
from langchain_community.document_loaders import UnstructuredExcelLoader
from langchain_community.document_loaders import JSONLoader
from langchain_community.document_loaders import SQLDatabaseLoader

def load_all_documents(data_dir: str) -> List[Any]:
    """
    Load all supported files from the data directory and convert to LangChain document structure.
    Supported: PDF, TXT, CSV, Excel, Word, JSON
    """

    #use project root data folder
    data_path = Path(data_dir).resolve()
    documents = []

    #PDF files
    pdf_files = list(data_path.glob("**/*.pdf"))
    print(f"[DEBUG] Found {len(pdf_files)} PDF files: {[str(f) for f in pdf_files]}")
    for pdf_file in pdf_files:
        print(f"[DEBUG] Loading PDF file: {pdf_file}")
        try:
            loader = PyPDFLoader(str(pdf_file))
            loaded = loader.load()
            print(f"[DEBUG] Successfully loaded {len(loaded)} PDF docs from: {pdf_file}")
            documents.extend(loaded)
        except Exception as e:
            print(f"[ERROR] Failed to load PDF file {pdf_file}: {e}")

    #TXT files
    txt_files = list(data_path.glob("**/*.txt"))
    print(f"[DEBUG] Found {len(txt_files)} TXT files: {[str(f) for f in txt_files]}")
    for txt_file in txt_files:
        print(f"[DEBUG] Loading TXT file: {txt_file}")
        try:
            loader = TextLoader(str(txt_file))
            loaded = loader.load()
            print(f"[DEBUG] Successfully loaded {len(loaded)} TXT docs from: {txt_file}")
            documents.extend(loaded)
        except Exception as e:
            print(f"[ERROR] Failed to load TXT file {txt_file}: {e}")
    
    #CSV files
    csv_files = list(data_path.glob("**/*.csv"))
    print(f"[DEBUG] Found {len(csv_files)} CSV files: {[str(f) for f in csv_files]}")
    for csv_file in csv_files:
        print(f"[DEBUG] Loading CSV file: {csv_file}")
        try:
            loader = CSVLoader(str(csv_file))
            loaded = loader.load()
            print(f"[DEBUG] Successfully loaded {len(loaded)} CSV docs from: {csv_file}")
            documents.extend(loaded)
        except Exception as e:
            print(f"[ERROR] Failed to load CSV file {csv_file}: {e}")

    #Excel files
    xlsx_files = list(data_path.glob('**/*.xlsx'))
    print(f"[DEBUG] Found {len(xlsx_files)} Excel files: {[str(f) for f in xlsx_files]}")
    for xlsx_file in xlsx_files:
        print(f"[DEBUG] Loading Excel file: {xlsx_file}")
        try:
            loader = UnsstructuredExcelLoader(str(xlsx_file))
            loaded = loader.load()
            print(f"[DEBUG] Successfully loaded {len(loaded)} Excel docs from: {xlsx_file}")
            documents.extend(loaded)
        except Exception as e:
            print(f"[ERROR] Failed to load Excel file {xlsx_file}: {e}")

    #Word files
    docx_files = list(data_path.glob('**/*.docx'))
    print(f"[DEBUG] found {len(docx_files)} DOCX files: {[str(f) for f in docx_files]}")
    for docx_file in docx_files:
        print(f"[DEBUG] Loading Dox file: {docx_file}")
        try:
            loader = Docx2txtLoader(str(docx_file))
            loaded = loader.load()
            print(f"[DEBUG] Successfully loaded {len(loaded)} Docx file from: {docx_file}")
            documents.extend(loaded)
        except Exception as e:
            print(f"[ERROR] failed to load Docx file {docx_file}: {e}")

    #JSON files
    json_files = list(data_path.glob('**/*.json'))
    print(f"[DEBUG] found {len(json_files)} JSON files: {[str(f) for f in json_files]}")
    for json_file in json_files:
        print(f"[DEBUG] Loading JSON file: {json_file}")
        try:
            loader = JSONLoader(str(json_file))
            loaded = loader.load()
            print(f"[DEBUG] Successfully loaded {len(loaded)} JSON file from {json_file}")
            documents.extend(loaded)
        except Exception as e:
            print(f"[ERROR] Failed to load load JSON file {json_file}: {e}")

    #SQL files
    sql_files = list(data_path.glob('**/*.sql'))
    print(f"[DEBUG] found {len(sql_files)} SQL files: {[str(f) for f in sql_files]}")
    for sql_file in sql_files:
        print(f"[DEBUG] Loading SQL file: {sql_file}")
        try:
            loader = SQLDatabaseLoader(str(sql_file))
            loaded = loader.load()
            print(f"[DEBUG] Successfully loaded {len(loaded)} SQL file from {sql_file}")
            documents.extend(loaded)
        except Exception as e:
            print(f"[ERROR] Failed to load SQL file {sql_file}: {e}")

    print(f"[DEBUG] Total loaded documents {len(documents)}")
    return documents

#Example Usage
if __name__ == "__main__":
    docs = load_all_documents("data")
    print(f"Loaded {len(docs)} documents")
    print(f"Example Document", docs[0] if docs else None)
    