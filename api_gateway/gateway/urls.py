from django.urls import path
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema

from .views import ServiceProxyView


def service_proxy(service_name, description, route_kind):
    class_name = f"{service_name.title()}ProxyView"
    attrs = {
        "service_name": service_name,
        "service_description": description,
        "__doc__": f"Forwards requests to the {service_name} service. {description}",
    }
    for method_name in ("get", "post", "put", "patch", "delete", "head", "options"):
        def proxy_method(self, request, proxy_path="", _method=method_name):
            return self.forward(request, proxy_path)

        proxy_method.__name__ = method_name
        request_schema = (
            OpenApiTypes.OBJECT if method_name in ("post", "put", "patch") else None
        )
        attrs[method_name] = extend_schema(
            operation_id=f"gateway_{service_name}_{route_kind}_{method_name}",
            tags=[service_name.title()],
            description=description,
            request=request_schema,
            responses={200: OpenApiTypes.OBJECT, 204: None},
        )(proxy_method)
    return type(
        class_name,
        (ServiceProxyView,),
        attrs,
    ).as_view()


urlpatterns = []
SERVICE_ROUTES = [
    ("auth", "Authentication, user registration, and profile endpoints."),
    ("questions", "Question bank and topic endpoints."),
    ("exams", "Exam management, assignment, publishing, and scheduling endpoints."),
    ("attempts", "Exam start, answer saving, submission, and attempt endpoints."),
    ("grading", "Student result retrieval endpoints. Internal grading is blocked."),
    ("notifications", "In-app notification list and read endpoints."),
    ("reports", "Dashboards, exam reports, question analysis, and exports."),
]

for service_name, description in SERVICE_ROUTES:
    root_proxy_view = service_proxy(service_name, description, "root")
    endpoint_proxy_view = service_proxy(service_name, description, "endpoint")
    urlpatterns.extend(
        [
            path(f"{service_name}/", root_proxy_view, {"proxy_path": ""}, name=f"{service_name}-root"),
            path(
                f"{service_name}/<path:proxy_path>",
                endpoint_proxy_view,
                name=f"{service_name}-proxy",
            ),
        ]
    )
