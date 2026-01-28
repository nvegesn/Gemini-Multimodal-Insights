
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import pandas as pd

class IDataWarehouse(ABC):
    """Interface for data warehouse operations."""
    
    @abstractmethod
    def create_connection(self) -> None:
        pass

    @abstractmethod
    def create_dataset(self) -> None:
        pass

    @abstractmethod
    def load_table(self, table_name: str, uri: List[str], schema: str = None) -> None:
        pass

    @abstractmethod
    def execute_query(self, query: str) -> pd.DataFrame:
        pass
        
    @abstractmethod
    def CREATE_MODEL(self, model_name: str, connection_name: str, endpoint: str) -> None:
         pass

class IGenerativeModel(ABC):
    """Interface for generative model operations."""
    
    @abstractmethod
    def generate_content(self, content: List[Any]) -> str:
        pass

class IReportGenerator(ABC):
    """Interface for report generation and visualization."""
    
    @abstractmethod
    def generate_report(self, data: pd.DataFrame) -> None:
        pass
        
    @abstractmethod
    def display_html(self, html_content: str) -> None:
        pass
