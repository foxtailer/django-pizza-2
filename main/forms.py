from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Categories


CATEGORY_LABELS = {
    'pizza': _('Pizza'),
    'drinks': _('Drinks'),
    'side-dishes': _('Side dishes'),
}


class CategoryFilterForm(forms.Form):
    def __init__(self, *args, **kwargs):
        selected_categories = kwargs.pop('selected_categories', None)
        super(CategoryFilterForm, self).__init__(*args, **kwargs)

        categories = Categories.objects.all()

        for category in categories:
            # Check if the category is in selected_categories to set the checkbox state
            initial_value = selected_categories and category.id in selected_categories
            self.fields[f'category_{category.id}'] = forms.BooleanField(
                required=False,
                label=CATEGORY_LABELS.get(category.slug, category.name),
                initial=initial_value)
