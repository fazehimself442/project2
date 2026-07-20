from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import RideRequest, RideReview

routes = {
    "Westlands-CBD": {
        "distance": 9,
        "advice": "Use the expressway or Ngong Road. Matatu and bus are usually best during non-peak hours.",
    },
    "CBD-Karen": {
        "distance": 16,
        "advice": "Take a matatu or taxi via Langata Road for the fastest travel time.",
    },
    "Ngong Road-CBD": {
        "distance": 14,
        "advice": "Ngong Road matatus are frequent. A taxi or boda boda is faster if you need time savings.",
    },
    "Thika Road-CBD": {
        "distance": 18,
        "advice": "Buses and matatus along Thika Road are reliable; leave before peak congestion if possible.",
    },
    "Syokimau-CBD": {
        "distance": 22,
        "advice": "Take a commuter train to Parklands and finish with a short matatu or taxi ride.",
    },
    "Kilimani-CBD": {
        "distance": 7,
        "advice": "Kilimani to CBD is quick by matatu or boda boda, especially when traffic is moderate.",
    },
    "Rongai-CBD": {
        "distance": 24,
        "advice": "Rongai to the city can be slow in peak hours, so consider departing early.",
    },
    "Mombasa Road-CBD": {
        "distance": 11,
        "advice": "Mombasa Road has many buses and matatus; taxis are best for faster trips.",
    },
}

transport_modes = {
    "matatu": {"label": "Matatu", "speed": 24, "fare_per_km": 18},
    "bus": {"label": "Bus", "speed": 22, "fare_per_km": 16},
    "boda": {"label": "Boda Boda", "speed": 30, "fare_per_km": 35},
    "taxi": {"label": "Taxi", "speed": 28, "fare_per_km": 45},
}


def format_minutes(minutes):
    hours = int(minutes // 60)
    mins = int(round(minutes % 60))
    if hours > 0:
        return f"{hours}h {mins}m"
    return f"{mins}m"


def get_route_info(origin, destination, transport):
    route_key = f"{origin}-{destination}"
    reverse_key = f"{destination}-{origin}"
    route = routes.get(route_key) or routes.get(reverse_key)
    distance = route["distance"] if route else 12
    advice = (
        route["advice"]
        if route
        else "Choose the fastest local matatu or bus line for your route."
    )
    mode = transport_modes[transport]
    raw_time = (distance / mode["speed"]) * 60
    hour = 8
    traffic_penalty = 1.18 if 7 <= hour <= 9 or 16 <= hour <= 18 else 1.08
    minutes = raw_time * traffic_penalty
    fare = max(40, round(distance * mode["fare_per_km"]))
    return {
        "distance": distance,
        "time_text": format_minutes(minutes),
        "fare_text": f"KES {fare}",
        "advice": advice,
        "transport_label": mode["label"],
    }


def home(request):
    locations = [
        "Westlands",
        "CBD",
        "Karen",
        "Langata",
        "Kilimani",
        "Rongai",
        "Thika Road",
        "Ngong Road",
        "Syokimau",
        "Mombasa Road",
    ]
    # Commonly used matatu shuttles / saccos dashboard data (static for now)
    saccos = [
        {
            "name": "Stage Shuttle",
            "route": "Westlands → CBD",
            "popularity": 86,
            "busiest": "07:00-09:00",
            "avg_fare": "KES 80",
        },
        {
            "name": "Route 44 Sacco",
            "route": "Kilimani → CBD",
            "popularity": 74,
            "busiest": "17:00-19:00",
            "avg_fare": "KES 70",
        },
        {
            "name": "Langata Express",
            "route": "Karen → CBD",
            "popularity": 68,
            "busiest": "06:30-08:30",
            "avg_fare": "KES 120",
        },
        {
            "name": "Ngong Riders",
            "route": "Ngong Road → CBD",
            "popularity": 57,
            "busiest": "07:30-09:30",
            "avg_fare": "KES 90",
        },
        {
            "name": "Thika Commuters",
            "route": "Thika Road → CBD",
            "popularity": 64,
            "busiest": "16:00-18:30",
            "avg_fare": "KES 150",
        },
        {
            "name": "Rongai Line",
            "route": "Rongai → CBD",
            "popularity": 49,
            "busiest": "06:00-08:00",
            "avg_fare": "KES 160",
        },
    ]

    context = {"locations": locations, "saccos": saccos}
    return render(request, "commute/home.html", context)


def about(request):
    return render(request, "commute/about.html")


def contact(request):
    return render(request, "commute/contact.html")


def gallery(request):
    return render(request, "commute/gallery.html")


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            role = request.POST.get("role", "passenger")
            request.session["dashboard_role"] = role
            return redirect("dashboard")
    else:
        form = AuthenticationForm()
    return render(request, "commute/login.html", {"form": form})


def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            role = request.POST.get("role", "passenger")
            request.session["dashboard_role"] = role
            return redirect("dashboard")
    else:
        form = UserCreationForm()
    return render(request, "commute/signup.html", {"form": form})


@login_required(login_url="login")
def dashboard(request):
    role = request.session.get("dashboard_role", "passenger")
    if role == "driver":
        pending_requests = RideRequest.objects.filter(status="pending").select_related(
            "passenger"
        )
        stats = [
            {"label": "Active routes", "value": "6"},
            {"label": "Trips today", "value": "18"},
            {"label": "Earnings", "value": "KES 12,400"},
        ]
        recent_trips = [
            {
                "origin": "Westlands",
                "destination": "CBD",
                "mode": "Route 44",
                "time": "22m",
            },
            {
                "origin": "Kilimani",
                "destination": "Langata",
                "mode": "Shuttle",
                "time": "31m",
            },
            {
                "origin": "Rongai",
                "destination": "CBD",
                "mode": "Express",
                "time": "47m",
            },
        ]
        template_name = "commute/driver_dashboard.html"
        context = {
            "stats": stats,
            "recent_trips": recent_trips,
            "role": role,
            "pending_requests": pending_requests,
        }
    else:
        my_requests = RideRequest.objects.filter(passenger=request.user).order_by(
            "-created_at"
        )
        stats = [
            {"label": "Saved routes", "value": "4"},
            {"label": "Weekly commute", "value": "12h"},
            {"label": "Estimated fare", "value": "KES 780"},
        ]
        recent_trips = [
            {
                "origin": "Westlands",
                "destination": "CBD",
                "mode": "Matatu",
                "time": "25m",
            },
            {
                "origin": "Kilimani",
                "destination": "Karen",
                "mode": "Taxi",
                "time": "35m",
            },
            {"origin": "Rongai", "destination": "CBD", "mode": "Bus", "time": "48m"},
        ]
        template_name = "commute/dashboard.html"
        context = {
            "stats": stats,
            "recent_trips": recent_trips,
            "role": role,
            "my_requests": my_requests,
        }
    return render(request, template_name, context)


@login_required(login_url="login")
def request_ride(request):
    if request.method != "POST":
        return redirect("dashboard")
    pickup = request.POST.get("pickup", "").strip()
    destination = request.POST.get("destination", "").strip()
    pickup_lat = float(request.POST.get("pickup_lat", 0.0) or 0.0)
    pickup_lng = float(request.POST.get("pickup_lng", 0.0) or 0.0)
    destination_lat = float(request.POST.get("destination_lat", 0.0) or 0.0)
    destination_lng = float(request.POST.get("destination_lng", 0.0) or 0.0)
    ride_request = RideRequest.objects.create(
        passenger=request.user,
        pickup=pickup,
        destination=destination,
        pickup_lat=pickup_lat,
        pickup_lng=pickup_lng,
        destination_lat=destination_lat,
        destination_lng=destination_lng,
    )
    ride_request.fare = ride_request.calculate_fare()
    ride_request.save(update_fields=["fare"])
    return redirect("dashboard")


@login_required(login_url="login")
def accept_ride(request, ride_id):
    ride_request = get_object_or_404(RideRequest, id=ride_id)
    if request.method == "POST" and request.user.is_authenticated:
        ride_request.driver = request.user
        ride_request.status = "accepted"
        if ride_request.fare == 0:
            ride_request.fare = ride_request.calculate_fare()
        ride_request.save(update_fields=["driver", "status", "fare"])
    return redirect("dashboard")


@login_required(login_url="login")
def complete_payment(request, ride_id):
    ride_request = get_object_or_404(RideRequest, id=ride_id, passenger=request.user)
    if request.method == "POST":
        ride_request.payment_status = "paid"
        ride_request.status = "completed"
        ride_request.save(update_fields=["payment_status", "status"])
    return redirect("dashboard")


@login_required(login_url="login")
def submit_review(request, ride_id):
    ride_request = get_object_or_404(RideRequest, id=ride_id, passenger=request.user)
    if request.method == "POST":
        RideReview.objects.update_or_create(
            ride=ride_request,
            defaults={
                "reviewer": request.user,
                "rating": int(request.POST.get("rating", 5)),
                "comment": request.POST.get("comment", ""),
            },
        )
    return redirect("dashboard")


@login_required(login_url="login")
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect("login")
    rides = RideRequest.objects.select_related("passenger", "driver").order_by(
        "-created_at"
    )
    reviews = RideReview.objects.select_related("ride", "reviewer").order_by(
        "-created_at"
    )
    return render(
        request, "commute/admin_dashboard.html", {"rides": rides, "reviews": reviews}
    )


def estimate(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=400)
    origin = request.POST.get("origin", "").strip()
    destination = request.POST.get("destination", "").strip()
    transport = request.POST.get("transport", "matatu")
    departure = request.POST.get("departure", "now")
    if not origin or not destination or origin.lower() == destination.lower():
        return JsonResponse(
            {"error": "Origin and destination must be different."}, status=400
        )
    route_info = get_route_info(origin, destination, transport)
    route_info["route"] = f"{origin} → {destination}"
    route_info["departure"] = departure
    route_info["advice"] = (
        f"{route_info['advice']} Leave around {departure} for best timing."
    )
    return JsonResponse(route_info)
