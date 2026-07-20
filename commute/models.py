from django.conf import settings
from django.db import models


class RideRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    PAYMENT_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
    ]

    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ride_requests"
    )
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="accepted_rides",
    )
    pickup = models.CharField(max_length=120)
    destination = models.CharField(max_length=120)
    pickup_lat = models.FloatField(default=0.0)
    pickup_lng = models.FloatField(default=0.0)
    destination_lat = models.FloatField(default=0.0)
    destination_lng = models.FloatField(default=0.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    fare = models.DecimalField(max_digits=8, decimal_places=2, default=0.0)
    payment_status = models.CharField(
        max_length=20, choices=PAYMENT_CHOICES, default="pending"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def calculate_fare(self):
        distance_km = max(1.0, abs(self.destination_lat - self.pickup_lat) * 111.0)
        return round(distance_km * 120, 2)

    def __str__(self):
        return f"{self.passenger.username} → {self.destination}"


class RideReview(models.Model):
    ride = models.OneToOneField(
        RideRequest, on_delete=models.CASCADE, related_name="review"
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews_given"
    )
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review for {self.ride.id}: {self.rating}/5"
