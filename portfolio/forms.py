from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'placeholder': 'Your name', 'autocomplete': 'name',
    }))
    email = forms.EmailField(max_length=254, widget=forms.EmailInput(attrs={
        'placeholder': 'you@example.com', 'autocomplete': 'email',
    }))
    subject = forms.CharField(max_length=120, widget=forms.TextInput(attrs={
        'placeholder': 'Project, opportunity or collaboration',
    }))
    message = forms.CharField(min_length=10, max_length=3000, widget=forms.Textarea(attrs={
        'placeholder': 'Tell me about your project or question', 'rows': 6,
    }))
    website = forms.CharField(required=False, max_length=200, widget=forms.TextInput(attrs={
        'tabindex': '-1', 'autocomplete': 'off',
    }))

    def clean_website(self):
        if self.cleaned_data['website']:
            raise forms.ValidationError('Unable to process this submission.')
        return ''
