
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.http import JsonResponse
from django.core.cache import cache
import requests

from .models import Adventure, PackingItem, AdventureLog

from .forms import JoinForm, LoginForm, AdventureForm, AdventureLogForm



@login_required(login_url="/login/")
def home(request):
    upcoming_adventures = Adventure.objects.filter(
        user=request.user,
        is_completed=False
    ).order_by("date")

    completed_adventures = Adventure.objects.filter(
        user=request.user,
        is_completed=True
    ).order_by("-date")

    return render(request, "app1/home.html", {
        "upcoming_adventures": upcoming_adventures,
        "completed_adventures": completed_adventures
    })


@login_required(login_url="/login/")
def create_adventure(request):
    if request.method == "POST":
        adventure_form = AdventureForm(request.POST)

        if adventure_form.is_valid():
            adventure = adventure_form.save(commit=False)

            adventure.user = request.user
            adventure.save()

            return redirect("/")

    else:
        adventure_form = AdventureForm()

    return render(request, "app1/create_adventure.html", {
        "adventure_form": adventure_form
    })


def rules(request):
    return render(request, "app1/rules.html")


def about(request):
    return render(request, "app1/about.html")


def join(request):
    if request.method == "POST":
        join_form = JoinForm(request.POST)

        if join_form.is_valid():
            user = join_form.save(commit=False)
            user.set_password(join_form.cleaned_data["password"])
            user.save()

            return redirect("/")

    else:
        join_form = JoinForm()

    return render(request, "app1/join.html", {
        "join_form": join_form
    })


@never_cache
def user_login(request):
    if request.method == "POST":
        login_form = LoginForm(request.POST)

        if login_form.is_valid():
            username = login_form.cleaned_data["username"]
            password = login_form.cleaned_data["password"]

            user = authenticate(username=username, password=password)

            if user is not None:
                if user.is_active:
                    login(request, user)
                    return redirect("/")
                else:
                    return HttpResponse("Your account is not active.")

            login_form.add_error(None, "Invalid username or password.")

    else:
        login_form = LoginForm()

    return render(request, "app1/login.html", {
        "login_form": login_form
    })


@login_required(login_url="/login/")
def user_logout(request):
    logout(request)
    return redirect("/")


def explore(request):

    search_query = request.GET.get("destination", "")

    public_adventures = Adventure.objects.filter(
        is_public=True,
        is_completed=True
    )

    if search_query:
        public_adventures = public_adventures.filter(
            destination__icontains=search_query
        )

    public_adventures = public_adventures.order_by("-date")

    return render(request, "app1/explore.html", {
        "public_adventures": public_adventures,
        "search_query": search_query
    })


@login_required
def adventure_detail(request, adventure_id):

    adventure = Adventure.objects.get(
        id=adventure_id,
        user=request.user
    )

    weather = get_weather(adventure.destination)

    return render(request, "app1/adventure_detail.html", {
        "adventure": adventure,
        "weather": weather
    })


@login_required(login_url="/login/")
def edit_adventure(request, adventure_id):
    adventure = Adventure.objects.get(
        id=adventure_id,
        user=request.user
    )

    if request.method == "POST":
        adventure_form = AdventureForm(request.POST, instance=adventure)

        if adventure_form.is_valid():
            adventure_form.save()
            return redirect("/adventures/" + str(adventure.id) + "/")

    else:
        adventure_form = AdventureForm(instance=adventure)

    return render(request, "app1/edit_adventure.html", {
        "adventure_form": adventure_form,
        "adventure": adventure
    })


@login_required(login_url="/login/")
def delete_adventure(request, adventure_id):
    adventure = Adventure.objects.get(
        id=adventure_id,
        user=request.user
    )

    if request.method == "POST":
        adventure.delete()
        return redirect("/")

    return render(request, "app1/delete_adventure.html", {
        "adventure": adventure
    })


@login_required(login_url="/login/")
def packing_list(request, adventure_id):
    adventure = Adventure.objects.get(
        id=adventure_id,
        user=request.user
    )

    if request.method == "POST":
        name = request.POST.get("name")
        quantity = request.POST.get("quantity")
        category = request.POST.get("category")

        if name and quantity:
            PackingItem.objects.create(
                adventure=adventure,
                name=name,
                quantity=quantity,
                category=category
            )

        return redirect("/adventures/" + str(adventure.id) + "/packing/")

    packing_items = adventure.packing_items.all()

    return render(request, "app1/packing_list.html", {
        "adventure": adventure,
        "packing_items": packing_items
    })


@login_required(login_url="/login/")
def toggle_packed(request, adventure_id, item_id):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=405)

    adventure = Adventure.objects.get(
        id=adventure_id,
        user=request.user
    )

    item = PackingItem.objects.get(
        id=item_id,
        adventure=adventure
    )

    item.is_packed = not item.is_packed
    item.save()

    return JsonResponse({
        "is_packed": item.is_packed
    })

@login_required
def delete_packing_item(request, adventure_id, item_id):

    if request.method == "POST":
        adventure = Adventure.objects.get(
            id=adventure_id,
            user=request.user
        )

        item = PackingItem.objects.get(
            id=item_id,
            adventure=adventure
        )

        item.delete()

    return redirect("packing_list", adventure_id=adventure_id)

@login_required
def complete_adventure(request, adventure_id):

    if request.method == "POST":
        adventure = Adventure.objects.get(
            id=adventure_id,
            user=request.user
        )

        adventure.is_completed = True
        adventure.save()

        AdventureLog.objects.get_or_create(
            adventure=adventure
        )

    return redirect("adventure_detail", adventure_id=adventure_id)

def public_adventure_detail(request, adventure_id):

    adventure = Adventure.objects.get(
        id=adventure_id,
        is_public=True,
        is_completed=True
    )

    adventure_log = AdventureLog.objects.filter(
        adventure=adventure
    ).first()

    return render(request, "app1/public_adventure_detail.html", {
        "adventure": adventure,
        "adventure_log": adventure_log
    })

@login_required
def adventure_log(request, adventure_id):

    adventure = Adventure.objects.get(
        id=adventure_id,
        user=request.user,
        is_completed=True
    )

    log, created = AdventureLog.objects.get_or_create(
        adventure=adventure
    )

    if request.method == "POST":
        log_form = AdventureLogForm(request.POST, instance=log)

        if log_form.is_valid():
            log_form.save()
            return redirect("adventure_detail", adventure_id=adventure_id)

    else:
        log_form = AdventureLogForm(instance=log)

    return render(request, "app1/adventure_log.html", {
        "adventure": adventure,
        "log_form": log_form
    })

@login_required
def edit_packing_item(request, adventure_id, item_id):

    adventure = Adventure.objects.get(
        id=adventure_id,
        user=request.user
    )

    item = PackingItem.objects.get(
        id=item_id,
        adventure=adventure
    )

    if request.method == "POST":
        item.name = request.POST.get("name")
        item.quantity = request.POST.get("quantity")
        item.category = request.POST.get("category", "")

        if item.name and item.quantity:
            item.save()
            return redirect("packing_list", adventure_id=adventure_id)

    return render(request, "app1/edit_packing_item.html", {
        "adventure": adventure,
        "item": item
    })

def get_weather(destination):
    cache_key = "weather_" + destination.lower().strip().replace(" ", "_").replace(",", "")
    cached_weather = cache.get(cache_key)

    if cached_weather is not None:
        return cached_weather

    try:
        # Split the destination into city and region
        destination_parts = destination.split(",")

        city = destination_parts[0].strip().lower()
        region = ""

        if len(destination_parts) > 1:
            region = destination_parts[1].strip().lower()

        # Search for possible matching locations
        geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"

        geocoding_response = requests.get(
            geocoding_url,
            params={
                "name": city,
                "count": 10,
                "language": "en",
                "format": "json"
            },
            timeout=10
        )

        geocoding_response.raise_for_status()
        geocoding_data = geocoding_response.json()

        results = geocoding_data.get("results", [])
        
        if not results:
            return None

        location = None

        for result in results:

            if result["name"].lower() != city:
                continue

            if region:
                admin1 = result.get("admin1", "").lower()
                admin1_code = result.get("admin1_code", "").lower()

                if region not in admin1 and region != admin1_code:
                    continue

            location = result
            break

        if location is None:
            return None

        latitude = location["latitude"]
        longitude = location["longitude"]
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto",
            "forecast_days": 7
        }

        location_name = location["name"]

        if location.get("admin1"):
            location_name += ", " + location["admin1"]

        if location.get("country"):
            location_name += ", " + location["country"]

        try:
            weather_response = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params=params,
                timeout=5
            )
            weather_response.raise_for_status()

        except requests.RequestException:
            weather_response = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params=params,
                timeout=5
            )
            weather_response.raise_for_status()

        weather_data = weather_response.json()

        forecast = []

        for i in range(len(weather_data["daily"]["time"])):

            forecast.append({
                "date": weather_data["daily"]["time"][i],
                "high": weather_data["daily"]["temperature_2m_max"][i],
                "low": weather_data["daily"]["temperature_2m_min"][i],
                "rain": weather_data["daily"]["precipitation_probability_max"][i],
                "weather_code": weather_data["daily"]["weather_code"][i],
                "location": location_name
            })

        cache.set(cache_key, forecast, 60 * 30)
        return forecast

    except (requests.RequestException, KeyError, IndexError, TypeError) as error:
        print("Weather API error:", error)
        return None