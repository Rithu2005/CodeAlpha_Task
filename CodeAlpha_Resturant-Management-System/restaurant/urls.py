from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    TableViewSet,
    MenuItemViewSet,
    OrderViewSet,
    ReservationViewSet
)
from .views import InventoryViewSet


router = DefaultRouter()
router.register(r'tables', TableViewSet)
router.register(r'menu', MenuItemViewSet)
router.register(r'orders', OrderViewSet)
router.register(r'reservations', ReservationViewSet)
router.register(r'inventory', InventoryViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
