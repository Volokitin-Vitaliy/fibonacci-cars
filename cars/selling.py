"""Selling a car without signing up first.

The "Sell" form is open to everyone. A visitor who is not signed in adds an email
to it; on submit:

* a new email gets an account made from the form (name, phone, country), is
  signed in right away and goes on to the payment. An email with a one-time
  sign-in link says the cabinet is ready and, until the listing is paid, that
  one last step is left;
* an email that already has an account is not signed in (anyone could type it):
  the listing is saved as an unpaid draft in that account and the owner gets a
  sign-in link to pay for it.

An unpaid listing stays in the cabinet as a draft for DRAFT_DAYS and opens again
in the form when its owner presses "Sell"; then it is deleted.
"""

from datetime import timedelta

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model, login
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from django.utils import translation
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

from enf import mail
from users import login_links

from .models import Car

DRAFT_DAYS = 30


class GuestForm(forms.Form):
    email = forms.EmailField(label=_('Your email'), max_length=254,
                             help_text=_('Your cabinet and the payment receipt are sent here.'),
                             widget=forms.EmailInput(attrs={'autocomplete': 'email'}))

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()


def drafts(user):
    return Car.objects.filter(owner=user, source=Car.Source.USER, moderation=Car.Moderation.AWAITING_PAYMENT)


def latest_draft(user):
    if not user.is_authenticated:
        return None
    return drafts(user).order_by('-created_at').first()


def _split_name(full_name):
    parts = (full_name or '').split()
    return (parts[0] if parts else '')[:50], ' '.join(parts[1:])[:50]


def account_for(request, email, car_form):
    """(user, created) for the guest's email. A new account is filled in from the form."""
    User = get_user_model()
    user = User.objects.filter(email__iexact=email).first()
    if user is not None:
        return user, False
    data = car_form.cleaned_data
    first, last = _split_name(data.get('contact_name'))
    phone = data.get('contact_phone') or None
    if phone and User.objects.filter(phone=phone).exists():
        phone = None   # a phone number belongs to one account
    user = User(email=email, first_name=first, last_name=last, phone=phone,
                country=data.get('country') or '', language=get_language() or 'en',
                is_active=True, email_verified=False)
    user.set_unusable_password()   # signs in with an email link; a password can be set in the cabinet
    user.save()
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    return user, True


def send_draft_email(request, car, user, new_account):
    """'Your cabinet is ready, one last step: pay' or, for an existing account,
    'your listing is saved, sign in and pay'. At most one a minute per account."""
    if not cache.add(f'draft-email:{user.pk}', 1, 60):
        return False
    from . import payments
    return mail.send('cars/email/draft', [user.email], user.language, {
        'user': user, 'car': car, 'new_account': new_account, 'days': DRAFT_DAYS,
        'price': payments.price(), 'payment_required': car.moderation == Car.Moderation.AWAITING_PAYMENT,
        'link': login_links.link(request, user, reverse('cars:my_cars'), long=True),
    })


def send_welcome_email(request, car, user):
    """A new account whose listing needs no payment: the cabinet is ready."""
    return mail.send('cars/email/draft', [user.email], user.language, {
        'user': user, 'car': car, 'new_account': True, 'payment_required': False,
        'link': login_links.link(request, user, reverse('cars:my_cars'), long=True),
    })


def send_paid_email(payment):
    """Payment received: the listing goes to review. With a one-time link to the cabinet."""
    car = payment.car
    user = payment.user or (car.owner if car else None)
    if user is None or car is None:
        return False
    with translation.override(user.language or settings.LANGUAGE_CODE):
        cabinet = reverse('cars:my_cars')
    return mail.send('cars/email/paid', [user.email], user.language, {
        'user': user, 'car': car, 'amount': payment.amount, 'active': car.is_listing_active,
        'link': login_links.link(None, user, cabinet, long=True),
    })


def send_package_email(payment):
    """A package is paid: the listings are on the balance."""
    user = payment.user
    if user is None:
        return False
    from . import packages
    with translation.override(user.language or settings.LANGUAGE_CODE):
        cabinet = reverse('cars:add')
    return mail.send('cars/email/package', [user.email], user.language, {
        'user': user, 'count': payment.credits, 'amount': payment.amount, 'balance': packages.balance(user),
        'link': login_links.link(None, user, cabinet, long=True),
    })


def delete_old_drafts(now=None):
    """Unpaid listings older than DRAFT_DAYS are removed, photos included."""
    limit = (now or timezone.now()) - timedelta(days=DRAFT_DAYS)
    old = Car.objects.filter(source=Car.Source.USER, moderation=Car.Moderation.AWAITING_PAYMENT,
                             created_at__lt=limit).exclude(payments__status='paid')
    count = 0
    for car in old:   # one by one, so photo files are removed too
        car.delete()
        count += 1
    return count
