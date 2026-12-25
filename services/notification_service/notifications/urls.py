from django.urls import path

from .views import (
    MyNotificationsView,
    UnreadNotificationCountView,
    MarkNotificationReadView,
    MarkAllNotificationsReadView,
)

urlpatterns = [
    path("", MyNotificationsView.as_view(), name="my-notifications"),
    path("unread-count/", UnreadNotificationCountView.as_view(), name="unread-count"),
    path(
        "<uuid:notification_id>/read/",
        MarkNotificationReadView.as_view(),
        name="mark-notification-read",
    ),
    path(
        "read-all/",
        MarkAllNotificationsReadView.as_view(),
        name="mark-all-notifications-read",
    ),
]
