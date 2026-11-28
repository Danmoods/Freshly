from rest_framework import generics, status

from accounts.authentication import BearerAuthentication

from rest_framework.response import Response

from rest_framework.authentication import SessionAuthentication

from .models import Product
from .serializers import ProductSerializer
from .permissions import IsAdminOrReadOnly


# GET all products and POST new products

class ProductListView(generics.ListCreateAPIView):

    queryset = Product.objects.all()

    serializer_class = ProductSerializer

    authentication_classes = [
    BearerAuthentication,
    SessionAuthentication
]

    permission_classes = [IsAdminOrReadOnly]

    pagination_class = None


    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        self.perform_create(serializer)

        return Response(
            {
                "message": "Product created successfully",
                "product": serializer.data
            },
            status=status.HTTP_201_CREATED
        )


# GET, PATCH and DELETE individual products

class ProductDetailView(
    generics.RetrieveUpdateDestroyAPIView
):

    queryset = Product.objects.all()

    serializer_class = ProductSerializer

    authentication_classes = [
        BearerAuthentication,
        SessionAuthentication
    ]

    permission_classes = [IsAdminOrReadOnly]

    http_method_names = [
        "get",
        "patch",
        "delete",
        "head",
        "options"
    ]


    def update(self, request, *args, **kwargs):

        response = super().update(
            request,
            *args,
            **kwargs
        )

        return Response(
            {
                "message": "Product updated successfully",
                "product": response.data
            },
            status=status.HTTP_200_OK
        )


    def destroy(self, request, *args, **kwargs):

        product = self.get_object()

        product.is_available = False

        product.save(
            update_fields=["is_available"]
        )

        return Response(
            {
                "message": "Product archived successfully",
                "product": self.get_serializer(product).data
            },
            status=status.HTTP_200_OK
        )