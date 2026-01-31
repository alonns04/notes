from django.urls import path
from .views import (
    dashboard,
    create_note,
    note_detail,
    LoginView,
    tags,
    add_tag_to_note,
    remove_tag_from_note
)

urlpatterns = [
    path("dashboard/", dashboard),
    path("notes/", create_note),
    path("notes/<int:note_id>/", note_detail),
    path("notes/<int:note_id>/tags/", add_tag_to_note),
    path("notes/<int:note_id>/tags/<int:tag_id>/", remove_tag_from_note),
    path("tags/", tags),
    path("login/", LoginView.as_view()),
]
