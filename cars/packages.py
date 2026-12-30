"""Listing packages: 3, 5 or 10 listings bought at once in the cabinet, cheaper than one
by one (settings.LISTING_PACKAGES). Bought listings go to the account's balance
(CustomUser.listing_credits) and never expire. A new listing or a reactivation uses
one from the balance instead of a payment: it is recorded as a Payment with the
provider 'credit', so moderation and the paid month work exactly as for a card payment.
"""

import uuid
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import Payment


def price_of(count):
    value = settings.LISTING_PACKAGES.get(count)
    return Decimal(value).quantize(Decimal('0.01')) if value is not None else None


def options():
    """The packages for the cabinet: count, price, price per listing, saving in %."""
    from . import payments
    single = payments.price()
    result = []
    for count in sorted(settings.LISTING_PACKAGES):
        total = price_of(count)
        full = single * count
        result.append({
            'count': count, 'price': total, 'per_listing': (total / count).quantize(Decimal('0.01')),
            'saving': int(round((full - total) / full * 100)) if full else 0,
        })
    return result


def balance(user):
    if not getattr(user, 'is_authenticated', False):
        return 0
    return get_user_model().objects.filter(pk=user.pk).values_list('listing_credits', flat=True).first() or 0


def add(user, count):
    get_user_model().objects.filter(pk=user.pk).update(listing_credits=F('listing_credits') + count)


def use_for(car, user):
    """Pay for the car's listing period with one listing from the balance.
    Returns the payment, or None when the balance is empty."""
    from . import payments
    with transaction.atomic():
        taken = get_user_model().objects.filter(pk=user.pk, listing_credits__gte=1).update(
            listing_credits=F('listing_credits') - 1)
        if not taken:
            return None
        payment = Payment.objects.create(
            car=car, user=user, amount=Decimal('0'), currency='EUR', provider=Payment.Provider.CREDIT,
            reference=f'CREDIT-{car.pk}-{uuid.uuid4().hex[:10]}', status=Payment.Status.PAID,
            paid_at=timezone.now())
        payments.apply_to_car(payment)
    return payment
