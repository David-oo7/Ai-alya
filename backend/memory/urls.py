from django.urls import path
from .views import memory_list

urlpatterns = [
    path('', memory_list, name='memory-list'),
]
