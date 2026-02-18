from rest_framework import viewsets
from .models import Table, MenuItem, Order, Reservation
from .serializers import (
    TableSerializer,
    MenuItemSerializer,
    OrderSerializer,
    ReservationSerializer
)

from .models import Inventory
from .serializers import InventorySerializer

from rest_framework.response import Response
from rest_framework import status
from django.db import transaction



class TableViewSet(viewsets.ModelViewSet):
    queryset = Table.objects.all()
    serializer_class = TableSerializer


class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        menu_item = MenuItem.objects.get(id=request.data.get("menu_item"))
        inventory = Inventory.objects.get(item_name=menu_item.name)

        quantity_ordered = int(request.data.get("quantity"))

        if inventory.quantity < quantity_ordered:
            return Response(
                {"error": "Not enough inventory available"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Reduce inventory
        inventory.quantity -= quantity_ordered
        inventory.save()

        return super().create(request, *args, **kwargs)


class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer

    def create(self, request, *args, **kwargs):
        table = Table.objects.get(id=request.data.get("table"))

        if not table.is_available:
            return Response(
                {"error": "Table is not available"},
                status=status.HTTP_400_BAD_REQUEST
            )

        table.is_available = False
        table.save()

        return super().create(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        reservation = self.get_object()
        table = reservation.table

        table.is_available = True
        table.save()

        return super().destroy(request, *args, **kwargs)



class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer
