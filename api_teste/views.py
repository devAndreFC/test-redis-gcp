from django.http import JsonResponse
from django.core.cache import cache
from django.conf import settings
from django_redis import get_redis_connection
import logging

logger = logging.getLogger("api_teste")

def acesso(request):
    key = "global_access_count"
    ttl = settings.COUNTER_TTL_SECONDS
    try:
        count = cache.incr(key)
        if ttl:
            cache.touch(key, timeout=ttl)
    except ValueError:
        cache.add(key, 0, timeout=ttl)
        count = cache.incr(key)
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    ip = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR", "")
    logger.info("acesso contador=%s ip=%s", int(count), ip)
    return JsonResponse({"contador": int(count)})

def redis_status(request):
    try:
        conn = get_redis_connection("default")
        conn.ping()
        return JsonResponse({"connected": True})
    except Exception:
        return JsonResponse({"connected": False}, status=503)
