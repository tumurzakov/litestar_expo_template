"""Main application entry point."""
import os
import logging
import traceback
from litestar import Litestar, get, Request, Response
from litestar.exceptions import HTTPException
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import SwaggerRenderPlugin
from litestar.logging import LoggingConfig
from litestar.middleware import AbstractMiddleware
from litestar.types import ASGIApp, Message, Scope, Receive, Send
from dotenv import load_dotenv

from .api.company_routes import company_router

load_dotenv()

# Configure standard Python logging first
logging.basicConfig(
    level=logging.ERROR,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    force=True  # Override any existing configuration
)

# Configure logging
logging_config = LoggingConfig(
    root={
        "level": "INFO",
        "handlers": ["console"],
    },
    formatters={
        "standard": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    loggers={
        "litestar": {
            "level": "INFO",
            "handlers": ["console"],
        },
        "uvicorn": {
            "level": "ERROR",
            "handlers": ["console"],
        },
        "uvicorn.error": {
            "level": "ERROR",
            "handlers": ["console"],
        },
        "uvicorn.access": {
            "level": "INFO",
            "handlers": ["console"],
        },
        "src": {
            "level": "ERROR",
            "handlers": ["console"],
        },
    },
)

logger = logging.getLogger(__name__)


class ErrorLoggingMiddleware(AbstractMiddleware):
    """Middleware to log all exceptions."""
    
    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        try:
            await self.app(scope, receive, send)
        except Exception as exc:
            # Log the exception with full traceback
            import traceback
            error_msg = f"Exception occurred: {type(exc).__name__}: {str(exc)}"
            error_traceback = traceback.format_exc()
            logger.error(
                f"{error_msg}\nPath: {scope.get('path', 'unknown')}\nMethod: {scope.get('method', 'unknown')}\n{error_traceback}",
                exc_info=True,
                extra={
                    "path": scope.get("path", "unknown"),
                    "method": scope.get("method", "unknown"),
                }
            )
            # Also print to stderr for immediate visibility
            print(f"[ERROR] {error_msg}", file=__import__('sys').stderr, flush=True)
            print(f"[ERROR] Traceback:\n{error_traceback}", file=__import__('sys').stderr, flush=True)
            # Re-raise to let Litestar's exception handler deal with it
            raise


@get("/health")
async def health_check() -> dict:
    """Health check endpoint for Docker. Returns database information for testing."""
    database = os.getenv("MYSQL_DATABASE", "timcrm")
    return {
        "status": "healthy",
        "database": database,
        "is_test_database": database == os.getenv("MYSQL_DATABASE_TEST", "timcrm_test")
    }


def exception_handler(request: Request, exc: Exception) -> Response:
    """Global exception handler that logs all errors."""
    import traceback
    # Log the full exception with traceback
    error_msg = f"Unhandled exception: {type(exc).__name__}: {str(exc)}"
    error_traceback = traceback.format_exc()
    
    # Use both logger and print for maximum visibility
    logger.error(
        f"{error_msg}\nPath: {request.url.path}\nMethod: {request.method}\n{error_traceback}",
        exc_info=True,
        extra={
            "path": request.url.path,
            "method": request.method,
            "query_params": dict(request.query_params) if request.query_params else {},
        }
    )
    
    # Also print to stderr for immediate visibility in Docker logs
    print(f"[ERROR] {error_msg}", file=__import__('sys').stderr, flush=True)
    print(f"[ERROR] Path: {request.url.path}, Method: {request.method}", file=__import__('sys').stderr, flush=True)
    print(f"[ERROR] Traceback:\n{error_traceback}", file=__import__('sys').stderr, flush=True)
    
    # If it's an HTTPException, return it as-is
    if isinstance(exc, HTTPException):
        return Response(
            content={"detail": exc.detail},
            status_code=exc.status_code,
            media_type="application/json"
        )
    
    # For other exceptions, return 500
    return Response(
        content={"detail": "Internal Server Error"},
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        media_type="application/json"
    )


app = Litestar(
    route_handlers=[company_router, health_check],
    middleware=[ErrorLoggingMiddleware],
    exception_handlers={Exception: exception_handler},
    logging_config=logging_config,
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

