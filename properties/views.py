import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

from django.http import JsonResponse

from .providers.provider1 import Provider1
from .providers.provider2 import Provider2

logger = logging.getLogger(__name__)

# Registry of active providers — add or swap entries here to change integrations.
PROVIDERS: dict = {
    "Provider 1": Provider1(),
    "Provider 2": Provider2(),
}


def _fetch_from_provider(
    name: str, provider, address: str
) -> tuple[str, dict | None, str | None]:
    """Call a single provider and return (name, data, error)."""
    try:
        return name, provider.fetch(address), None
    except Exception as exc:
        logger.error("Error fetching from %s: %s", name, exc)
        return name, None, str(exc)


def property_view(request):
    address = request.GET.get("address")

    if not address:
        return JsonResponse({"error": "Address is required"}, status=400)

    results: dict = {}
    errors: dict = {}

    with ThreadPoolExecutor() as executor:
        futures = {
            executor.submit(_fetch_from_provider, name, provider, address): name
            for name, provider in PROVIDERS.items()
        }
        for future in as_completed(futures):
            name, data, error = future.result()
            if error:
                errors[name] = error
            else:
                results[name] = data

    return JsonResponse({"providers": results, "errors": errors})
