"""Main application entry point."""
import os
from litestar import Litestar, get
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import SwaggerRenderPlugin
from dotenv import load_dotenv

from .api.company_routes import company_router

load_dotenv()


@get("/health")
async def health_check() -> dict:
    """Health check endpoint for Docker."""
    return {"status": "healthy"}


app = Litestar(
    route_handlers=[company_router, health_check],
    openapi_config=OpenAPIConfig(
        title="TimCRM API",
        version="1.0.0",
        description="TimCRM RESTful API for managing companies",
        tags=[
            {
                "name": "companies",
                "description": "Operations related to company management"
            }
        ],
        use_handler_docstrings=True,
        render_plugins=[SwaggerRenderPlugin()]
    )
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)

