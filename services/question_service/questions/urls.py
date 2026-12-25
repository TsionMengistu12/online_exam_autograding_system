from django.urls import path
from .views import (
    TopicListCreateView,
    QuestionListCreateView,
    QuestionDetailView,
)

urlpatterns = [
    path("", QuestionListCreateView.as_view(), name="questions"),
    path("<uuid:pk>/", QuestionDetailView.as_view(), name="question-detail"),
    path("topics/", TopicListCreateView.as_view(), name="topics"),
]
