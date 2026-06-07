from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions, routers

from django.conf.urls import url, include

from ..account import views as account_views
from ..editor import views as editor_views

app_name = 'api'


schema_view = get_schema_view(
    openapi.Info(
        title='Booktype API',
        default_version='v1',
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

router = routers.DefaultRouter()
router.register(r'users', account_views.UserViewSet)
router.register(r'books', editor_views.BookViewSet)
router.register(r'languages', editor_views.LanguageViewSet)

# Wire up our API using automatic URL routing.
# Additionally, we include login URLs for the browsable API.
urlpatterns = [
    # swagger
    url(r'^$', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),

    # auth login/logout
    url(r'^auth/', include('rest_framework.urls', namespace='rest_framework')),

    url(r'^v1/', include('booktype.api.urls.v1', namespace='v1')),
]
