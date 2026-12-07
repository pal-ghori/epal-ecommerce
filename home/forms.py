from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import CustomerProfile, Review


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({
                'class': (
                    'w-full border border-epal-beige rounded-xl '
                    'px-4 py-3 text-gray-700 outline-none '
                    'focus:ring-2 focus:ring-epal-brown '
                    'focus:border-epal-brown transition'
                )
            })


# CUSTOMER PROFILE UPDATE FORM
class ProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ['username', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({
                'class': (
                    'w-full border border-epal-beige rounded-xl '
                    'px-4 py-3 text-gray-700 outline-none '
                    'focus:ring-2 focus:ring-epal-brown '
                    'focus:border-epal-brown transition'
                )
            })

# CUSTOMER PROFILE FORM
class CustomerProfileForm(forms.ModelForm):

    class Meta:
        model = CustomerProfile
        fields = ['phone', 'profile_image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({
                'class': (
                    'w-full border border-epal-beige rounded-xl '
                    'px-4 py-3 text-gray-700 outline-none '
                    'focus:ring-2 focus:ring-epal-brown '
                    'focus:border-epal-brown transition'
                )
            })

        self.fields['profile_image'].widget.attrs.update({
            'accept': 'image/*'
        })

from .models import DeliveryAddress



class DeliveryAddressForm(forms.ModelForm):

    class Meta:
        model = DeliveryAddress

        fields = [
            'full_name',
            'phone',
            'address_line',
            'city',
            'state',
            'pincode',
            'is_default',
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter your phone number',
            }),
            'address_line': forms.Textarea(attrs={
                'placeholder': 'House no., street, area',
                'rows': 3,
            }),
            'city': forms.TextInput(attrs={
                'placeholder': 'Enter your city',
            }),
            'state': forms.TextInput(attrs={
                'placeholder': 'Enter your state',
            }),
            'pincode': forms.TextInput(attrs={
                'placeholder': 'Enter PIN code',
            }),
            'is_default': forms.CheckboxInput(),
        }
        
    
class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ['rating', 'comment']

        widgets = {
            'rating': forms.Select(
                choices=[
                    (5, '★★★★★ - Excellent'),
                    (4, '★★★★ - Very Good'),
                    (3, '★★★ - Good'),
                    (2, '★★ - Fair'),
                    (1, '★ - Poor'),
                ],
                attrs={
                    'class': 'w-full rounded-xl border border-[#eadbc8] bg-[#faf6f0] px-4 py-3 text-[#4b3428] outline-none focus:border-[#79543d]'
                }
            ),

            'comment': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Share your experience with this product...',
                    'class': 'w-full rounded-xl border border-[#eadbc8] bg-[#faf6f0] px-4 py-3 text-[#4b3428] outline-none focus:border-[#79543d]'
                }
            ),
        }

    def clean_rating(self):
        rating = self.cleaned_data['rating']

        if rating < 1 or rating > 5:
            raise forms.ValidationError(
                'Rating must be between 1 and 5 stars.'
            )

        return rating