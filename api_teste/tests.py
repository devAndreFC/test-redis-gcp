from django.test import TestCase, Client, override_settings
from django.core.cache import cache
import time

class AcessoTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client()

    @override_settings(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": "test",
                "TIMEOUT": None,
            }
        },
    )
    def test_global_counter_increments(self):
        url = "/api/v1/acesso/"
        cache.delete("global_access_count")
        res1 = self.client.get(url, HTTP_X_FORWARDED_FOR="5.6.7.8")
        self.assertEqual(res1.status_code, 200)
        self.assertEqual(res1.json()["contador"], 1)
        res2 = self.client.get(url, HTTP_X_FORWARDED_FOR="5.6.7.8")
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(res2.json()["contador"], 2)

    @override_settings(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": "test",
                "TIMEOUT": None,
            }
        },
        COUNTER_TTL_SECONDS=1,
    )
    def test_counter_expires_after_ttl(self):
        url = "/api/v1/acesso/"
        cache.delete("global_access_count")
        res1 = self.client.get(url, HTTP_X_FORWARDED_FOR="1.2.3.4")
        self.assertEqual(res1.status_code, 200)
        self.assertEqual(res1.json()["contador"], 1)
        time.sleep(1.2)
        res2 = self.client.get(url, HTTP_X_FORWARDED_FOR="1.2.3.4")
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(res2.json()["contador"], 1)

    @override_settings(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": "test",
                "TIMEOUT": None,
            }
        },
    )
    def test_redis_status_failure_with_non_redis_backend(self):
        url = "/api/v1/status/redis/"
        res = self.client.get(url)
        self.assertEqual(res.status_code, 503)
        self.assertEqual(res.json()["connected"], False)
