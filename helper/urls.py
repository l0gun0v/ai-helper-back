"""helper URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path

import app.views
import app.googleviews
import app.legacy_views

urlpatterns = [
    path("google/", (app.googleviews.google_urls, "google", "google")),
    path("admin/", admin.site.urls),
    path("message", app.views.send_message_to_chat),
    path("reset", app.views.reset),
    path("chat_history", app.views.get_chat_history),
    path("history", app.views.get_history),
    path("info", app.views.info),
    path("new_chat", app.views.new_chat),
    path("legacy/register", app.legacy_views.register),
    path("legacy/message", app.legacy_views.send_message_to_chat),
    path("legacy/reset", app.legacy_views.reset),
    path("legacy/new_chat", app.legacy_views.new_chat),
    path('get_embedding/<str:id>', app.views.get_embedding),

]
