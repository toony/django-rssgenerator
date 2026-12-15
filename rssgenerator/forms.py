from django import forms
from rssgenerator.models import Items


class MultipleFileInput(forms.ClearableFileInput):
    # Since Django 4.1, ClearableFileInput rejects attrs={'multiple': True};
    # multiple upload is enabled through this attribute instead.
    allow_multiple_selected = True


class ItemsAdminForm(forms.ModelForm):
    localFiles = forms.FileField(widget=MultipleFileInput(),
        required=False,
        label="Local images")

    class Meta:
        model = Items
        fields = '__all__'
