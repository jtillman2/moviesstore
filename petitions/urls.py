from django.urls import path
from . import views

urlpatterns = [
    path("", views.PetitionListView.as_view(), name="petitions.index"),
    path("new/", views.PetitionCreateView.as_view(), name="petitions.create"),
    path("<slug:slug>/", views.petition_detail, name="petitions.detail"),
    path("<slug:slug>/vote/", views.toggle_vote, name="petitions.vote"),
]