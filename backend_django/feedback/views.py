from rest_framework import generics, status
from rest_framework.response import Response

from accounts.authentication import BearerAuthentication
from accounts.permissions import IsCustomer

from .models import Feedback

from .serializers import (
    FeedbackSerializer,
    FeedbackCreateSerializer
)


class FeedbackListCreateView(generics.ListCreateAPIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsCustomer]

    pagination_class = None

    def get_queryset(self):

        return Feedback.objects.filter(
            order__customer=self.request.user
        ).select_related(
            "order__customer"
        )

    def get_serializer_class(self):

        if self.request.method == "POST":

            return FeedbackCreateSerializer

        return FeedbackSerializer

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        feedback = serializer.save()

        return Response(
            {
                "message": "Feedback submitted successfully",
                "feedback": FeedbackSerializer(feedback).data
            },
            status=status.HTTP_201_CREATED
        )