import json
import os
from typing import Dict, Any


class DatabaseConfig:
    """Load database configuration from db_config.json file.

    Note: The JSON config file remains in app/config/ directory.
    """

    def __init__(self, config_file: str = "app/config/db_config.json"):
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load database configuration from JSON file."""
        if not os.path.exists(self.config_file):
            raise FileNotFoundError(
                f"Database config file '{self.config_file}' not found. "
                "Please create it with the required database credentials."
            )
        
        try:
            with open(self.config_file, 'r') as f:
                config = json.load(f)
            return config
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in {self.config_file}: {e}")
    
    @property
    def host(self) -> str:
        return self.config.get('host', 'localhost')
    
    @property
    def port(self) -> int:
        return self.config.get('port', 5432)
    
    @property
    def user(self) -> str:
        return self.config.get('user', 'postgres')
    
    @property
    def password(self) -> str:
        return self.config.get('password', '')
    
    @property
    def database(self) -> str:
        return self.config.get('database', 'postgres')
    
    def get_connection_string(self, database: str = None) -> str:
        """Get PostgreSQL connection string."""
        db = database or self.database
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{db}"
    
    def get_admin_connection_string(self) -> str:
        """Get connection string to default postgres database (for admin operations)."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/postgres"

