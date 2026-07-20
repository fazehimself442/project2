from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import RideRequest, RideReview


class AuthViewsTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(get_user_model().objects.filter(username="newuser").exists())
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_authenticates_existing_user(self):
        user = get_user_model().objects.create_user(
            username="existing", password="StrongPass123!"
        )

        response = self.client.post(
            reverse("login"),
            {"username": user.username, "password": "StrongPass123!"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_signup_with_driver_role_sets_driver_dashboard(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "driveruser",
                "email": "driver@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
                "role": "driver",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session["dashboard_role"], "driver")

    def test_login_with_passenger_role_sets_passenger_dashboard(self):
        user = get_user_model().objects.create_user(
            username="passenger", password="StrongPass123!"
        )

        response = self.client.post(
            reverse("login"),
            {
                "username": user.username,
                "password": "StrongPass123!",
                "role": "passenger",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session["dashboard_role"], "passenger")

    def test_passenger_can_request_a_ride_and_driver_can_accept_it(self):
        passenger = get_user_model().objects.create_user(
            username="passenger_req", password="StrongPass123!"
        )
        driver = get_user_model().objects.create_user(
            username="driver_req", password="StrongPass123!"
        )

        self.client.force_login(passenger)
        self.client.session["dashboard_role"] = "passenger"
        self.client.session.save()

        response = self.client.post(
            reverse("request_ride"),
            {
                "pickup": "Westlands",
                "destination": "CBD",
                "pickup_lat": "-1.2640",
                "pickup_lng": "36.8000",
                "destination_lat": "-1.2860",
                "destination_lng": "36.8219",
            },
        )

        self.assertEqual(response.status_code, 302)
        ride_request = RideRequest.objects.get(passenger=passenger)
        self.assertEqual(ride_request.status, "pending")

        self.client.force_login(driver)
        self.client.session["dashboard_role"] = "driver"
        self.client.session.save()

        accept_response = self.client.post(
            reverse("accept_ride", args=[ride_request.id])
        )
        self.assertEqual(accept_response.status_code, 302)

        ride_request.refresh_from_db()
        self.assertEqual(ride_request.driver, driver)
        self.assertEqual(ride_request.status, "accepted")
        self.assertGreater(ride_request.fare, 0)

    def test_payment_can_be_completed_for_accepted_ride(self):
        passenger = get_user_model().objects.create_user(
            username="paypassenger", password="StrongPass123!"
        )
        ride_request = RideRequest.objects.create(
            passenger=passenger,
            pickup="Westlands",
            destination="CBD",
            pickup_lat=-1.2640,
            pickup_lng=36.8000,
            destination_lat=-1.2860,
            destination_lng=36.8219,
            status="accepted",
            fare=350.0,
        )

        self.client.force_login(passenger)
        response = self.client.post(reverse("complete_payment", args=[ride_request.id]))

        self.assertEqual(response.status_code, 302)
        ride_request.refresh_from_db()
        self.assertEqual(ride_request.payment_status, "paid")

    def test_review_can_be_submitted_for_completed_ride(self):
        passenger = get_user_model().objects.create_user(
            username="reviewer", password="StrongPass123!"
        )
        driver = get_user_model().objects.create_user(
            username="reviewdriver", password="StrongPass123!"
        )
        ride_request = RideRequest.objects.create(
            passenger=passenger,
            driver=driver,
            pickup="Westlands",
            destination="CBD",
            pickup_lat=-1.2640,
            pickup_lng=36.8000,
            destination_lat=-1.2860,
            destination_lng=36.8219,
            status="completed",
            fare=350.0,
            payment_status="paid",
        )

        self.client.force_login(passenger)
        response = self.client.post(
            reverse("submit_review", args=[ride_request.id]),
            {"rating": "5", "comment": "Great ride"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(RideReview.objects.filter(ride=ride_request).exists())

    def test_admin_dashboard_requires_staff_user(self):
        user = get_user_model().objects.create_user(
            username="normal", password="StrongPass123!"
        )
        self.client.force_login(user)

        response = self.client.get(reverse("admin_dashboard"))

        self.assertEqual(response.status_code, 302)
