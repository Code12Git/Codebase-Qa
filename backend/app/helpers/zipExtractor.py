from pathlib import Path
import zipfile
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import TextLoader, DirectoryLoader


PROJECT_ROOT = Path(__file__).resolve().parents[2]
UPLOADS_DIR = PROJECT_ROOT / "data" / "uploads"
EXTRACTED_DIR = PROJECT_ROOT / "data" / "extracted"


UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)


class ZipExtractor:
    """
    Extract and load text content from ZIP files containing code/text files.
    """
    
    def extract(self, filename: str) -> List[Document]:
        """
        Extract ZIP and load all text/code files as Documents
        Args:
            filename: Name of the ZIP file in UPLOADS_DIR
        Returns:
            List of LangChain Document objects with text and metadata
        """
        zip_path = UPLOADS_DIR / filename
        print(f"[DEBUG] zip_path: {zip_path}, exists: {zip_path.exists()}, size: {zip_path.stat().st_size if zip_path.exists() else 'N/A'} bytes")
        print("Extracting ZIP from:", zip_path)
        extract_to = EXTRACTED_DIR / filename.replace('.zip', '')
        print("Extracting to:", extract_to)

        if not zip_path.exists():
            raise FileNotFoundError(f"File not found: {zip_path}")

        # Create extraction folder
        extract_to.mkdir(parents=True, exist_ok=True)

        # Extract ZIP
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            print(f"[DEBUG] Zip contains: {zip_ref.namelist()}")
            zip_ref.extractall(extract_to)

        print(f"ZIP extracted to: {extract_to}")
        print(f"[DEBUG] Extracted files:")
        import os
        for root, dirs, files in os.walk(extract_to):
            for file in files:
                print(f"  {os.path.join(root, file)}")

        docs = self._load_documents(extract_to)

        print(f"Loaded {len(docs)} documents from codebase")
        for doc in docs:
            print(f"[DEBUG] Loaded doc: {doc.metadata.get('file_path', doc.metadata.get('source', 'unknown'))}, lines: {doc.metadata.get('line_count', 'N/A')}")

        return docs
    
    def _load_documents(self, extract_path: Path) -> List[Document]:
        """
        Load all text/code files from extracted directory
        """
        file_extensions = [
            "py", "js", "jsx", "ts", "tsx",
            "java", "cpp", "c", "h", "hpp",
            "cs", "go", "rs", "rb", "php",
            "txt", "md", "json", "yaml", "yml",
            "html", "css", "sql", "sh"
        ]
        glob_pattern = "**/*.{" + ",".join(file_extensions) + "}"
        print("Glob pattern for loading documents:", glob_pattern)
        loader = DirectoryLoader(
            str(extract_path),
            glob=glob_pattern,
            loader_cls=TextLoader,
            loader_kwargs={
                'autodetect_encoding': True
            },
            show_progress=True,
            use_multithreading=True
        )
        print("DirectoryLoader initialized, loading documents...")
        try:
            docs = loader.load()
            for doc in docs:
                file_path = Path(doc.metadata['source'])
                relative_path = file_path.relative_to(extract_path)
                doc.metadata['file_path'] = str(relative_path)
                doc.metadata['file_name'] = file_path.name
                doc.metadata['file_type'] = file_path.suffix
                doc.metadata['line_count'] = len(doc.page_content.split('\n'))
            return docs
        except Exception as e:
            print(f"Error loading documents: {e}")
            return self._manual_load(extract_path, [f'.{ext}' for ext in file_extensions])
    
    def _manual_load(self, extract_path: Path, extensions: List[str]) -> List[Document]:
        """
        Fallback: Manually load files if DirectoryLoader fails
        """
        docs = []
        
        for ext in extensions:
            for file_path in extract_path.rglob(f"*{ext}"):
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    relative_path = file_path.relative_to(extract_path)
                    
                    doc = Document(
                        page_content=content,
                        metadata={
                            'source': str(file_path),
                            'file_path': str(relative_path),
                            'file_name': file_path.name,
                            'file_type': file_path.suffix,
                            'line_count': len(content.split('\n'))
                        }
                    )
                    docs.append(doc)
                    
                except Exception as e:
                    print(f"Skipping {file_path}: {e}")
                    continue
        
        return docs


zip_extractor = ZipExtractor()


if __name__ == "__main__":
    docs = zip_extractor.extract("codebase.zip")
    
    print("\nExtraction Summary:")
    print(f"Total documents: {len(docs)}")
    print(f"\nFirst document preview:")
    print(f"File: {docs[0].metadata['file_path']}")
    print(f"Lines: {docs[0].metadata['line_count']}")
    print(f"Content preview:\n{docs[0].page_content[:200]}...")