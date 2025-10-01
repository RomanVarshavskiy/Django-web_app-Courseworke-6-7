from django.urls import path, include

from sendmsg.apps import SendmsgConfig
from sendmsg.views import example_view

# from sendmsg.views import home, ProductCreateView, ProductListView, ProductDetailView, ProductUpdateView, \
#     ProductDeleteView

app_name = SendmsgConfig.name

urlpatterns = [
    path("sendmsg/example_view", example_view, name="example_view"),
    # path("catalog/products_list/", ProductListView.as_view(), name="products_list"),
    # path("catalog/product_create/", ProductCreateView.as_view(), name="product_create"),
    # path("catalog/product_detail/<int:pk>/", ProductDetailView.as_view(), name="product_detail"),
    # path("catalog/product_update/<int:pk>/", ProductUpdateView.as_view(), name="product_update"),
    # path("catalog/product_delete/<int:pk>/", ProductDeleteView.as_view(), name="product_delete"),
]
