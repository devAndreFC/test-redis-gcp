from django.urls import path
from .views import acesso, redis_status

urlpatterns = [
    path("acesso/", acesso, name="acesso"),
    path("status/redis/", redis_status, name="redis_status"),
]
