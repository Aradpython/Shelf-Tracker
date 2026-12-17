from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from django.contrib import messages
from .forms import ShelfEntryForm
from django.utils import timezone
from django.urls import reverse
from django.db.models import Q
from .models import ShelfEntry
from books.models import Book

DEFAULT_SORT = "-created_at"
SORT_OPTIONS = [
    ("-created_at", "Recently added"),
    ("-finished_at", "Recently finished"),
    ("title", "Title A–Z"),
    ("author", "Author A–Z"),
    ("-rating", "Highest rated"),
]

@login_required
def shelf_list(request):
    status = request.GET.get("status")
    query = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", DEFAULT_SORT)

    entries = ShelfEntry.objects.filter(user=request.user).select_related("book")

    if status in dict(ShelfEntry.Status.choices):
        entries = entries.filter(status=status)
    else:
        status = None

    if query:
        entries = entries.filter(
            Q(book__title__icontains=query)
            | Q(book__author__icontains=query)
            | Q(review__icontains=query)
        )

    valid_sorts = {value for value, _ in SORT_OPTIONS}
    if sort not in valid_sorts:
        sort = DEFAULT_SORT

    if sort in ("title", "author"):
        entries = entries.order_by(f"book__{sort}")
    else:
        entries = entries.order_by(sort)

    paginator = Paginator(entries, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "entries": page_obj.object_list,
        "page_obj": page_obj,
        "current_status": status,
        "statuses": ShelfEntry.Status.choices,
        "query": query,
        "current_sort": sort,
        "default_sort": DEFAULT_SORT,
        "sort_options": SORT_OPTIONS,
    }
    return render(request, 'shelf/shelf-list.html', context)


@login_required
@require_POST
def shelf_add(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    entry, created = ShelfEntry.objects.get_or_create(
        user=request.user,
        book=book,
        defaults={"status": ShelfEntry.Status.WANT},
    )
    if created:
        messages.success(request, f'Added “{book.title}” to your shelf.')
    else:
        messages.info(request, f'“{book.title}” is already on your shelf.')
    return redirect("book-detail", pk=book.pk)


@login_required
def shelf_entry_edit(request, pk):
    entry = get_object_or_404(ShelfEntry, pk=pk, user=request.user)
    old_status = entry.status

    if request.method == "POST":
        form = ShelfEntryForm(request.POST, instance=entry)
        if form.is_valid():
            entry = form.save(commit=False)
            new_status = entry.status
            today = timezone.localdate()

            if old_status != new_status:
                if new_status == ShelfEntry.Status.READING:
                    if not entry.started_at:
                        entry.started_at = today
                    entry.finished_at = None
                elif new_status == ShelfEntry.Status.FINISHED:
                    if not entry.started_at:
                        entry.started_at = today
                    if not entry.finished_at:
                        entry.finished_at = today
                elif new_status == ShelfEntry.Status.WANT:
                    entry.started_at = None
                    entry.finished_at = None

            entry.save()
            messages.success(request, f'Updated "{entry.book.title}".')
            return redirect(f"{reverse('shelf-list')}?status={entry.status}")
    else:
        form = ShelfEntryForm(instance=entry)

    context = {
        'form':form,
        'entry':entry,
    }
    return render(request, 'shelf/shelf-entry-edit.html', context)


@login_required
@require_POST
def shelf_entry_remove(request, pk):
    entry = get_object_or_404(ShelfEntry, pk=pk, user=request.user)
    title = entry.book.title
    entry.delete()
    messages.success(request, f'Removed "{title}" from your shelf.')
    return redirect("shelf-list")
