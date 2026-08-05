from .schema import LayoutModel

def extract_epub_layout(file_bytes: bytes, version_id: str) -> LayoutModel:
    return LayoutModel(
        version_id=version_id,
        pages=[],
        applicable=False
    )
