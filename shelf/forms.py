from django import forms
from .models import ShelfEntry


class ShelfEntryForm(forms.ModelForm):
    class Meta:
        model = ShelfEntry
        fields = ["status", "rating", "review"]
        widgets = {
            "review": forms.Textarea(attrs={"rows": 5}),
        }

    def clean(self):
        cleaned = super().clean()
        status = cleaned.get("status")
        if status != ShelfEntry.Status.FINISHED:
            # Rating and review only make sense for finished books.
            cleaned["rating"] = None
            cleaned["review"] = ""
        return cleaned