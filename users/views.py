from django.views.decorators.http import require_http_methods
from django.utils.http import url_has_allowed_host_and_scheme
from django.db.models.functions import TruncMonth, TruncYear
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Avg, Count, F, Sum
from django.contrib.auth import login, logout
from django.shortcuts import render, redirect
from shelf.models import ShelfEntry
from django.utils import timezone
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


@login_required
def stats(request):
    user = request.user
    entries = ShelfEntry.objects.filter(user=user).select_related('book')
    today = timezone.localdate()

    finished = entries.filter(status=ShelfEntry.Status.FINISHED)
    finished_total = finished.count()
    finished_this_year = finished.filter(
        finished_at__year=today.year,
    ).count()

    want_total = entries.filter(status=ShelfEntry.Status.WANT).count()
    reading_total = entries.filter(status=ShelfEntry.Status.READING).count()

    status_breakdown = [
        {'status': 'finished', 'label': 'Finished', 'count': finished_total},
        {'status': 'want', 'label': 'Want to read', 'count': want_total},
        {'status': 'reading', 'label': 'Reading', 'count': reading_total},
    ]

    pages_read = finished.aggregate(total=Sum("book__page_count"))["total"] or 0

    avg_rating = finished.filter(rating__isnull=False).aggregate(avg=Avg('rating'))['avg']

    # Books finished per month, current year
    rows = (
        entries
        .filter(status=ShelfEntry.Status.FINISHED, finished_at__year=today.year)
        .annotate(month=TruncMonth("finished_at"))
        .values("month")
        .annotate(count=Count("id"))
    )
    by_month = {r["month"].month: r["count"] for r in rows if r["month"]}

    MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly = [{"label": MONTHS[i - 1], "count": by_month.get(i, 0)}
               for i in range(1, 13)]
    max_monthly = max((m["count"] for m in monthly), default=0)

    # Books finished per year
    rows = (
        entries
        .filter(status=ShelfEntry.Status.FINISHED, finished_at__isnull=False)
        .annotate(year=TruncYear("finished_at"))
        .values("year")
        .annotate(count=Count("id"))
        .order_by("-year")
    )
    yearly = [{"year": r["year"].year, "count": r["count"]} for r in rows if r["year"]]
    max_yearly = max((y["count"] for y in yearly), default=0)

    # Top authors (finished only)
    top_authors = list(
        finished.exclude(book__author='')
        .values(author=F("book__author"))
        .annotate(count=Count('id'))
        .order_by('-count', 'author')[:5]
    )

    # Extremes (books with page counts only)
    with_pages = finished.filter(book__page_count__isnull=False).order_by("book__page_count")
    longest_book = with_pages.last()
    shortest_book = with_pages.first()

    # Streak: consecutive months ending at the current month with >=1 finish
    finished_months = set(
        finished.filter(finished_at__isnull=False)
        .values_list("finished_at__year", "finished_at__month")
    )
    streak = 0
    y, m = today.year, today.month
    while (y, m) in finished_months:
        streak += 1
        m -= 1
        if m == 0:
            m = 12
            y -= 1

    context = {
        'has_data': finished.exists(),
        'year': today.year,
        'finished_total': finished_total,
        'finished_this_year': finished_this_year,
        'avg_rating': avg_rating,
        'pages_read': pages_read,
        'streak': streak,
        'monthly': monthly,
        'max_monthly': max_monthly,
        'yearly': yearly,
        'max_yearly': max_yearly,
        'status_breakdown': status_breakdown,
        'top_authors': top_authors,
        'longest_book': longest_book,
        'shortest_book': shortest_book,
    }
    return render(request, 'users/stats.html', context)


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
