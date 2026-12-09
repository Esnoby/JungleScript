from django.urls import path
from . import views

app_name = "ide"

urlpatterns = [
    path("", views.index, name="index"),
    path("api/files/", views.file_list, name="file_list"),
    path("api/files/create/", views.file_create, name="file_create"),
    path("api/files/<str:name>/", views.file_detail, name="file_detail"),  # GET = read, POST = save
    path("api/run/", views.run, name="run"),
]