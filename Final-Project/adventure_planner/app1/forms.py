
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import authenticate

from .models import Adventure, AdventureLog



class JoinForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))
    email = forms.CharField(widget=forms.TextInput(attrs={'size': '30'}))

    class Meta():
        model = User
        fields = ('first_name', 'last_name', 'username', 'email', 'password')
        help_texts = {
            'username': None
        }


class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput())


class AdventureForm(forms.ModelForm):

    class Meta:
        model = Adventure
        fields = (
            "name",
            "destination",
            "date",
            "activity_type",
            "planned_duration",
            "description",
            "is_public"
        )

        widgets = {
            "date": forms.DateInput(attrs={
                "type": "date"
            }),
            "description": forms.Textarea(attrs={
                "rows": 4
            })
        }

class AdventureLogForm(forms.ModelForm):

    class Meta:
        model = AdventureLog
        fields = (
            "actual_duration",
            "notes",
            "lessons_learned"
        )

        widgets = {
            "notes": forms.Textarea(attrs={
                "rows": 4
            }),
            "lessons_learned": forms.Textarea(attrs={
                "rows": 4
            })
        }