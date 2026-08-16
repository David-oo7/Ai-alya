from django.contrib import admin
from django.urls import path, include
from assistant.views import index_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('telegram_app.urls')),
    path('api/chat/', include('chat.urls')),
    path('api/memory/', include('memory.urls')),
    path('api/voice/', include('voice.urls')),
    path('api/settings/', include('assistant.urls')),
    path('', index_view, name='index'),
]
