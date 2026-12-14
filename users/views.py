from django.views.decorators.http import require_http_methods
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout
from django.shortcuts import render, redirect
from shelf.models import ShelfEntry
from django.utils import timezone
from django.db.models import Avg
from .forms import SignupForm


@login_required
def dashboard(request):
    user = request.user
    today = timezone.localdate()
    entries = ShelfEntry.objects.filter(user=user).select_related("book")

    want = entries.filter(status=ShelfEntry.Status.WANT).count()

    reading = entries.filter(status=ShelfEntry.Status.READING)
    in_progress = reading.count()

    finished = entries.filter(status=ShelfEntry.Status.FINISHED)
    finished_this_year = finished.filter(
        finished_at__year=today.year,
    ).count()
    finished_this_month = finished.filter(
        finished_at__month=today.month
    ).count()
    recently_finished = finished.order_by('-finished_at')[:5]

    goal = user.reading_goal
    goal_pct = min(100, round(finished_this_year / goal * 100)) if goal else None

    avg_rating = entries.filter(rating__isnull=False).aggregate(avg=Avg('rating'))['avg']
    total = entries.count()

    context = {
        "reading": reading,
        "recently_finished": recently_finished,
        "total": total,
        "finished_this_year": finished_this_year,
        "finished_this_month": finished_this_month,
        "in_progress": in_progress,
        "want": want,
        "avg_rating": avg_rating,
        "goal": goal,
        "goal_pct": goal_pct,
    } 
    return render(request, "users/dashboard.html", context)

@require_http_methods(["GET", "POST"])
def login_view(request):
    next_url = request.POST.get("next") or request.GET.get("next") or ""

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("dashboard")
    else:
        form = AuthenticationForm(request)

    return render(request, "users/login.html", {"form": form, "next": next_url})

@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = SignupForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('dashboard')

    context = {'form':form}
    return render(request, 'users/signup.html', context)

def logout_view(request):
    logout(request)
    return redirect('login')