from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('painel/', include('painel.urls')),
    path('conta/', include('conta.urls')),
    path('', include('frontend.urls')),
    path('lista-de-compras/', include('lista_compras.urls')),
    path('meu-cardapio/', include('cardapio.urls')),
    
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )