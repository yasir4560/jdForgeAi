import time
from tavily import TavilyClient
from requests import RequestException
from typing import Any

from app.core.config import settings


tavily_client = TavilyClient(
    api_key=settings.TAVILY_API_KEY
)


def web_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    last_error: RequestException | None = None

    for attempt in range(3):
        try:
            response = tavily_client.search(
                query=query,
                max_results=max_results,
            )
            return response["results"]
        except RequestException as error:
            last_error = error
            if attempt < 2:
                time.sleep(1)

    raise RuntimeError("Tavily search failed after three attempts") from last_error