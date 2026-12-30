from drf_spectacular.openapi import AutoSchema
from drf_spectacular.types import OpenApiTypes
from rest_framework.generics import GenericAPIView
from rest_framework.views import APIView


class ServiceAutoSchema(AutoSchema):
    """Keep APIView routes in the contract when a view has no serializer hint."""

    def _get_serializer(self):
        view = self.view
        if isinstance(view, GenericAPIView) and view.__class__.get_serializer_class is not GenericAPIView.get_serializer_class:
            return OpenApiTypes.OBJECT
        if isinstance(view, APIView) and not any(
            hasattr(view, name) for name in ("serializer_class", "get_serializer", "get_serializer_class")
        ):
            return OpenApiTypes.OBJECT
        try:
            serializer = super()._get_serializer()
        except Exception:
            serializer = None
        return serializer if serializer is not None else OpenApiTypes.OBJECT
