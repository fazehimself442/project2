from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("estimate/", views.estimate, name="estimate"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("gallery/", views.gallery, name="gallery"),
    path("login/", views.login_view, name="login"),
    path("signup/", views.signup_view, name="signup"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("request-ride/", views.request_ride, name="request_ride"),
    path("accept-ride/<int:ride_id>/", views.accept_ride, name="accept_ride"),
    path(
        "complete-payment/<int:ride_id>/",
        views.complete_payment,
        name="complete_payment",
    ),
    path("submit-review/<int:ride_id>/", views.submit_review, name="submit_review"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
]
