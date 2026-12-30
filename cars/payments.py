"""Paid listings: LISTING_PRICE_EUR (10 EUR) for one listing period.

Providers: WayForPay (default) and Stripe Checkout, chosen with
PAYMENT_PROVIDER. A new listing is paid when it is submitted; the paid month
starts when a moderator approves it. An expired listing is paid again when
the owner reactivates it.
"""

import hashlib
import hmac
import json
import time
import uuid
from decimal import Decimal
from urllib.parse import urlparse

import stripe
from django.conf import settings
from django.core import signing
from django.core.cache import cache
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from .models import Car, Payment

WAYFORPAY_URL = 'https://secure.wayforpay.com/pay'


class PaymentsNotConfigured(Exception):
    pass


def provider():
    return settings.PAYMENT_PROVIDER


def is_configured():
    if provider() == Payment.Provider.WAYFORPAY:
        return bool(settings.WAYFORPAY_MERCHANT_ACCOUNT and settings.WAYFORPAY_SECRET_KEY)
    return bool(settings.STRIPE_SECRET_KEY)


def required_for(user):
    """Whether this user pays for listings. Site staff (admins) post for free, so they
    can test the whole flow, moderation included."""
    return settings.LISTING_PAYMENT_REQUIRED and not getattr(user, 'is_staff', False)


def price():
    return Decimal(settings.LISTING_PRICE_EUR).quantize(Decimal('0.01'))


# --- Coming back from the payment page ----------------------------------------
# The return address carries a signed token for the payment, so the payer lands in
# their cabinet even when the bank or the payment app opened another browser (no
# session there). It works once, for RETURN_MAX_AGE.
RETURN_SALT = 'payments.return'
RETURN_MAX_AGE = 60 * 60 * 2


def return_token(reference):
    return signing.dumps(reference, salt=RETURN_SALT)


def payer_from_return(payment, token):
    """The payment's user when the token was made for this payment and not used yet.
    WayForPay's token names the order; Stripe's names the car and the user, since the
    session id is only known after the return address is set."""
    if payment is None or payment.user is None or not payment.user.is_active:
        return None
    try:
        value = signing.loads(token or '', salt=RETURN_SALT, max_age=RETURN_MAX_AGE)
    except signing.BadSignature:
        return None
    if value not in (payment.reference, f'car-{payment.car_id}-user-{payment.user_id}'):
        return None
    return payment.user if cache.add(f'payment-return:{payment.reference}', 1, RETURN_MAX_AGE) else None


def start(request, car=None, credits=0):
    """Create a payment for the car (or for a package of `credits` listings) and send
    the user to the payment page."""
    if not is_configured():
        raise PaymentsNotConfigured
    if provider() == Payment.Provider.WAYFORPAY:
        return _wayforpay_start(request, car, credits)
    return redirect(_stripe_start(request, car, credits))


def _order(car, credits):
    """(amount, product name, reference prefix) for a listing or a package."""
    from . import packages
    if credits:
        return packages.price_of(credits), f'FIBONACCI: {credits} listings', f'FIB-P{credits}'
    return price(), f'FIBONACCI: {car.make.name} {car.model}', f'FIB-{car.pk}'


# --- Fulfilment (shared) -----------------------------------------------------

def fulfill(reference, paid):
    """Record the outcome of a payment. Safe to call several times: the
    callback and the return page may both report the same payment."""
    with transaction.atomic():
        payment = Payment.objects.select_for_update().filter(reference=reference).first()
        if payment is None or payment.status == Payment.Status.PAID:
            return payment
        if not paid:
            payment.status = Payment.Status.FAILED
            payment.save(update_fields=['status'])
            return payment
        payment.status = Payment.Status.PAID
        payment.paid_at = timezone.now()
        payment.save(update_fields=['status', 'paid_at'])
        if payment.credits:
            from . import packages, selling
            packages.add(payment.user, payment.credits)
            transaction.on_commit(lambda: selling.send_package_email(payment))
        elif payment.car is not None:
            apply_to_car(payment)
            from . import selling
            transaction.on_commit(lambda: selling.send_paid_email(payment))
    return payment


def apply_to_car(payment):
    from . import services

    car = payment.car
    if car.moderation == Car.Moderation.AWAITING_PAYMENT:
        # New listing: it goes to review; the paid month starts on approval.
        if not services.submit_for_review(car):
            use_payment(car, payment)
    elif car.is_approved and not car.is_listing_active:
        use_payment(car, payment)


def use_payment(car, payment):
    car.activate(paid_amount=payment.amount, method=payment.provider)
    Payment.objects.filter(pk=payment.pk).update(used_at=timezone.now())


def unused_payment(car):
    return (car.payments.filter(status=Payment.Status.PAID, used_at__isnull=True)
            .order_by('paid_at').first())


# --- WayForPay ---------------------------------------------------------------

def _sign(*values):
    message = ';'.join(str(v) for v in values)
    return hmac.new(settings.WAYFORPAY_SECRET_KEY.encode(), message.encode(), hashlib.md5).hexdigest()


def _merchant_domain(request):
    return settings.WAYFORPAY_DOMAIN or urlparse(settings.SITE_URL).hostname or request.get_host()


def _wayforpay_start(request, car, credits=0):
    amount, product, prefix = _order(car, credits)
    currency = settings.WAYFORPAY_CURRENCY
    reference = f'{prefix}-{uuid.uuid4().hex[:10]}'
    order_date = int(time.time())
    product = product[:255]
    domain = _merchant_domain(request)
    Payment.objects.create(car=car, user=request.user, amount=amount, currency=currency,
                           provider=Payment.Provider.WAYFORPAY, reference=reference, credits=credits)
    fields = {
        'merchantAccount': settings.WAYFORPAY_MERCHANT_ACCOUNT,
        'merchantAuthType': 'SimpleSignature',
        'merchantDomainName': domain,
        'orderReference': reference,
        'orderDate': order_date,
        'amount': f'{amount:.2f}',
        'currency': currency,
        'productName[]': product,
        'productCount[]': 1,
        'productPrice[]': f'{amount:.2f}',
        'clientEmail': request.user.email,
        'language': 'RU' if request.LANGUAGE_CODE == 'ru' else 'EN',
        'returnUrl': request.build_absolute_uri(reverse('wayforpay_return')) + '?t=' + return_token(reference),
        'serviceUrl': request.build_absolute_uri(reverse('wayforpay_callback')),
    }
    fields['merchantSignature'] = _sign(
        fields['merchantAccount'], domain, reference, order_date, fields['amount'], currency,
        product, 1, fields['amount'])
    return render(request, 'cars/payment_redirect.html', {
        'action': WAYFORPAY_URL, 'fields': fields, 'car': car, 'credits': credits, 'amount': amount,
        'duration': settings.LISTING_DURATION_DAYS,
    })


def wayforpay_response_valid(data):
    expected = _sign(data.get('merchantAccount', ''), data.get('orderReference', ''),
                     data.get('amount', ''), data.get('currency', ''), data.get('authCode', ''),
                     data.get('cardPan', ''), data.get('transactionStatus', ''),
                     data.get('reasonCode', ''))
    return (data.get('merchantAccount') == settings.WAYFORPAY_MERCHANT_ACCOUNT
            and hmac.compare_digest(expected, str(data.get('merchantSignature', ''))))


def wayforpay_process(data):
    """Handle a WayForPay result (callback or return page). Returns the payment."""
    if not is_configured() or not wayforpay_response_valid(data):
        return None
    payment = Payment.objects.filter(reference=data.get('orderReference', '')).first()
    if payment is None:
        return None
    if Decimal(str(data.get('amount', '0'))) != payment.amount or data.get('currency') != payment.currency:
        return None
    status = data.get('transactionStatus')
    if status == 'Approved':
        return fulfill(payment.reference, paid=True)
    if status in ('Declined', 'Expired', 'Refunded', 'Voided'):
        return fulfill(payment.reference, paid=False)
    return payment  # Pending / InProcessing: wait for the next callback


def wayforpay_answer(order_reference):
    """Reply WayForPay expects from the serviceUrl."""
    now = int(time.time())
    return {'orderReference': order_reference, 'status': 'accept', 'time': now,
            'signature': _sign(order_reference, 'accept', now)}


def parse_callback_body(body):
    """WayForPay posts JSON (sometimes as the only key of a form body)."""
    text = body.decode('utf-8', 'replace').strip()
    try:
        return json.loads(text)
    except ValueError:
        from urllib.parse import parse_qs
        form = parse_qs(text)
        if len(form) == 1:
            try:
                return json.loads(next(iter(form)))
            except ValueError:
                pass
        return {k: v[0] for k, v in form.items()}


# --- Stripe ------------------------------------------------------------------

def _stripe():
    stripe.api_key = settings.STRIPE_SECRET_KEY
    return stripe


def _stripe_start(request, car, credits=0):
    amount, product, _prefix = _order(car, credits)
    name = product if credits else f'FIBONACCI: {car} — {settings.LISTING_DURATION_DAYS} days'
    car_id = car.pk if car else None
    session = _stripe().checkout.Session.create(
        mode='payment',
        customer_email=request.user.email,
        line_items=[{
            'quantity': 1,
            'price_data': {'currency': 'eur', 'unit_amount': int(amount * 100), 'product_data': {'name': name}},
        }],
        metadata={'car_id': str(car_id or ''), 'user_id': str(request.user.pk), 'credits': str(credits)},
        success_url=(request.build_absolute_uri(reverse('cars:payment_success'))
                     + '?session_id={CHECKOUT_SESSION_ID}&t=' + return_token(f'car-{car_id}-user-{request.user.pk}')),
        cancel_url=request.build_absolute_uri(reverse('cars:my_cars')),
    )
    Payment.objects.create(car=car, user=request.user, amount=amount, currency='EUR',
                           provider=Payment.Provider.STRIPE, reference=session.id, credits=credits)
    return session.url


def stripe_fulfill(session):
    if session.get('payment_status') != 'paid':
        return None  # delayed payment methods: wait for async_payment_succeeded
    return fulfill(session['id'], paid=True)


def retrieve_session(session_id):
    return _stripe().checkout.Session.retrieve(session_id)


def parse_webhook(payload, signature):
    if not settings.STRIPE_WEBHOOK_SECRET:
        raise PaymentsNotConfigured
    return stripe.Webhook.construct_event(payload, signature, settings.STRIPE_WEBHOOK_SECRET)
