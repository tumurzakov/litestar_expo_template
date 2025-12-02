"""Generate OpenAPI specification."""
import json
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from src.main import app

if __name__ == "__main__":
    openapi_schema = app.openapi_schema
    output_path = Path(__file__).parent / "openapi.json"
    
    with open(output_path, "w") as f:
        json.dump(openapi_schema.to_schema(), f, indent=2)
    
    print(f"OpenAPI specification generated at {output_path}")
