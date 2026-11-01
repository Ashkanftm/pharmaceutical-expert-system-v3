"""Canonical FastAPI/Uvicorn application process entry point."""

import logging
import sys

import uvicorn

from pharma_expert.api.app import create_app
from pharma_expert.composition import ConfigurationError, load_settings

logger = logging.getLogger("pharma_expert.startup")


def main() -> None:
    try:
        settings = load_settings()
        application = create_app()
    except ConfigurationError as error:
        print(
            f"startup_error: invalid_configuration: {error}",
            file=sys.stderr,
            flush=True,
        )
        raise SystemExit(2) from error

    uvicorn.run(
        application,
        host=settings.host,
        port=settings.port,
        log_config=None,
        access_log=False,
    )


if __name__ == "__main__":
    main()
