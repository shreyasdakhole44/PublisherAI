from abc import ABC, abstractmethod
from typing import List, Tuple
from models import RawBlock

class BaseExtractor(ABC):
    @abstractmethod
    def extract(self, file_bytes: bytes, filename: str) -> Tuple[List[RawBlock], List[str]]:
        """
        Extracts RawBlocks from the given file bytes.
        
        Args:
            file_bytes: The binary content of the file.
            filename: The original name of the file (useful for source spans).
            
        Returns:
            A tuple of (List of RawBlock, List of extraction warnings).
        """
        pass
