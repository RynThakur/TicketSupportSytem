from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from django.db.models import Count
from django.db.models.functions import TruncDate

from .models import Ticket
from .serializers import TicketSerializer
from .llm import classify_ticket


# POST /api/tickets/
# GET /api/tickets/
class TicketListCreateView(generics.ListCreateAPIView):
    queryset = Ticket.objects.all().order_by("-created_at")
    serializer_class = TicketSerializer

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["category", "priority", "status"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at"]


# PATCH /api/tickets/<id>/
class TicketUpdateView(generics.UpdateAPIView):
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer


# GET /api/tickets/stats/
class TicketStatsView(APIView):
    def get(self, request):
        total_tickets = Ticket.objects.count()
        open_tickets = Ticket.objects.filter(status="open").count()

        # tickets per day aggregation
        tickets_per_day = (
            Ticket.objects.annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(count=Count("id"))
        )

        avg_tickets_per_day = 0
        if tickets_per_day:
            avg_tickets_per_day = sum(x["count"] for x in tickets_per_day) / len(tickets_per_day)

        # breakdowns
        priority_data = Ticket.objects.values("priority").annotate(count=Count("id"))
        category_data = Ticket.objects.values("category").annotate(count=Count("id"))

        priority_breakdown = {x["priority"]: x["count"] for x in priority_data}
        category_breakdown = {x["category"]: x["count"] for x in category_data}

        return Response({
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "avg_tickets_per_day": round(avg_tickets_per_day, 2),
            "priority_breakdown": priority_breakdown,
            "category_breakdown": category_breakdown
        })


# POST /api/tickets/classify/
@api_view(["POST"])
def classify_view(request):
    description = request.data.get("description", "")

    if not description.strip():
        return Response({"error": "description is required"}, status=status.HTTP_400_BAD_REQUEST)

    result = classify_ticket(description)

    if not result:
        return Response({
            "suggested_category": None,
            "suggested_priority": None
        })

    return Response({
        "suggested_category": result["category"],
        "suggested_priority": result["priority"]
    })
