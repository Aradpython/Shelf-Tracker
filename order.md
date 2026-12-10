# Build Order — Shelf

## Phase 2 — Book + ShelfEntry models, manual add only
**Do:**
- `Book` and `ShelfEntry` models
- `unique_together = ("user", "book")`
- Manual "add book" form (ModelForm on `Book` + create `ShelfEntry` for `request.user`)
- Shelf list view (just lists everything, no filters yet)

**Checkpoint:** Add 3 books by hand, see them on `/shelf/`, log in as a second user and confirm they see **none** of the first user's books.

**Why before the API:** the Open Library integration is just a smarter input path for the same model. Get the model right with boring manual entry first — if you build the API lookup first and your model is wrong, you rebuild both.

---

## Phase 3 — Status, rating, review, date stamping
**Do:**
- Status field working in the form
- Edit entry view
- `started_at` / `finished_at` auto-set on status transitions (do this in `save()` or a signal — pick one and be consistent)
- Rating + review only enabled when `status == "done"`
- Remove-from-shelf action

**Checkpoint:** Move a book want → reading → done and verify both dates got set. Move it back to want and verify they cleared. Try to rate a "want to read" book and confirm it's blocked.

**Why now:** this is the core domain logic of the whole app. Everything else — stats, dashboard, goals — is derived from these fields. Bugs here corrupt every number downstream.

---

## Phase 4 — Open Library lookup
**Do:**
- Thin client function: `search_open_library(query) -> list[dict]`
- Search page → results → pick one → prefilled book form
- Dedup on save (ISBN, then normalized title+author)
- Graceful failure when API is down or returns nothing

**Checkpoint:** Search "Dune", pick it, save it — cover shows up. Add the same ISBN again and confirm it reuses the existing `Book` row instead of creating a duplicate.

**Why after Phase 3:** now you know exactly which fields the form needs, so you know which API fields to map. And you have the manual path as a fallback to test against.

---

## Phase 5 — Shelf filters, sort, search, pagination
**Do:**
- Filter by status (query param)
- Sort by title / author / date finished / rating
- Search box over title, author, review
- Pagination

**Checkpoint:** `/shelf/?status=done&sort=-finished_at&q=dune` returns the right subset in the right order, paginated, and the filter state persists when you page.

**Why here:** these are all query-param variations on one view. Do them together, once, with the data model stable.

---

## Phase 6 — Dashboard
**Do:**
- Currently reading cards
- Recently finished (last 5)
- Counters: total, this year, this month, in progress
- Reading goal progress bar (add `reading_goal` to `User` here)

**Checkpoint:** Numbers match reality. Finish a book from last year (backdate `finished_at`) and confirm it does *not* count in "this year".

**Why after filters:** dashboard is a curated set of the same queries you already wrote. Reuse them.

---

## Phase 7 — Stats page
**Do:**
- Books per month (`TruncMonth` + `Count`)
- Books per year
- Avg rating overall + per year (`Avg`)
- Pages read (books with `pages` set only)
- Status breakdown
- Top authors
- Current streak

**Checkpoint:** Compare each stat against a hand-counted number from your test data. If they match, your ORM queries are right.

**Why last of the read-side:** this is the hardest ORM work and the most fun. Save it for when you have real data in the DB to test against, or every chart looks correct because it's all zeros.

---

## Phase 8 — CSV import / export
**Do:**
- Export shelf as CSV
- Import Goodreads CSV with a preview step
- Row validation + summary of created/skipped

**Checkpoint:** Export your shelf, wipe it, re-import, get the same shelf back. Import a file with 3 bad rows and confirm it reports them instead of silently dropping them or 500-ing.

**Why after stats:** `bulk_create` + dedup uses everything you built in Phases 2–4. If the model is still moving, import breaks every time you touch it.

---

## Phase 9 — Polish (cut this if you're out of time)
- Flash messages everywhere
- 404/403 pages
- Seed management command (~20 books)
- Tests: date stamping, dedup, auth isolation, one mocked Open Library call
- Mobile pass on the navbar + shelf list
- Settings split into base/dev/prod + env vars

**Checkpoint:** `python manage.py test` is green and `runserver` with an empty DB doesn't show an empty app.

---

## Phase 10 — Stretch (pick one, not both)
- **Public shelf** — `is_public` toggle + `/u/<username>/` + OG tags
- **DRF API** — token auth + shelf endpoints

---

## The two rules

**Never build a derived feature before its source feature.** Dashboard, stats, and goals all read from `ShelfEntry`. If those three fields (`status`, `rating`, `finished_at`) aren't frozen, every chart and counter is built on sand.

**Never build the API integration before the manual path.** Open Library is an *input convenience*, not a feature. Manual entry is the feature. Build it first, and the API becomes a 100-line addition instead of a rewrite.

---

If you want, I can shrink this to a **"v1 in a weekend"** cut — Phases 0–3 plus the dashboard counters, which is genuinely a usable app, and everything from Phase 4 on becomes a v2.