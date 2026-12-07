"""Obsidian investor form: validation, anti-spam and notifications.

A request is saved first (so nothing is lost if mail or Telegram is down), then sent
by email to OBSIDIAN_LEAD_EMAIL and by the Telegram bot to OBSIDIAN_TELEGRAM_CHAT_IDS
(or, when that is empty, to TELEGRAM_MODERATOR_CHAT_IDS).
"""

import html
import logging
import re

from django import forms
from django.conf import settings
from django.core.cache import cache
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.urls import NoReverseMatch, reverse

from enf import mail

from . import telegram
from .models import InvestorLead

logger = logging.getLogger(__name__)

METHODS = [m for m, _ in InvestorLead.METHODS]
TICKETS = ['u50', '50_250', '250_1m', '1m', 'partner']
RATE_LIMIT = 5          # requests per IP
RATE_WINDOW = 60 * 60   # seconds


class InvestorForm(forms.Form):
    name = forms.CharField(max_length=120)
    method = forms.ChoiceField(choices=[(m, m) for m in METHODS])
    contact = forms.CharField(max_length=200)
    ticket = forms.ChoiceField(choices=[('', '')] + [(t, t) for t in TICKETS], required=False)
    message = forms.CharField(max_length=1000, required=False)
    website = forms.CharField(required=False)  # honeypot: people never see it

    def __init__(self, *args, texts=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.texts = texts or {}
        for name in ('name', 'contact'):
            self.fields[name].error_messages['required'] = self.texts.get('err_required', 'Required.')

    def clean_name(self):
        return ' '.join(self.cleaned_data['name'].split())

    def clean(self):
        data = super().clean()
        method, contact = data.get('method'), (data.get('contact') or '').strip()
        if not method or not contact:
            return data
        error = self.texts.get('err_contact', 'Check the contact.')
        if method == 'email':
            try:
                validate_email(contact)
            except ValidationError:
                self.add_error('contact', error)
        elif method in ('phone', 'whatsapp', 'signal'):
            if len(re.sub(r'\D', '', contact)) < 7:
                self.add_error('contact', error)
        elif method == 'telegram':
            handle = contact.removeprefix('https://').removeprefix('t.me/').lstrip('@')
            if not (re.fullmatch(r'[A-Za-z0-9_]{4,32}', handle) or len(re.sub(r'\D', '', contact)) >= 7):
                self.add_error('contact', error)
            elif re.fullmatch(r'[A-Za-z0-9_]{4,32}', handle):
                contact = '@' + handle
        data['contact'] = contact
        return data


def client_ip(request):
    return request.META.get('HTTP_X_REAL_IP') or request.META.get('REMOTE_ADDR') or ''


def rate_limited(request):
    """True when this IP already sent RATE_LIMIT requests within the window."""
    key = f'obsidian-lead:{client_ip(request)}'
    count = cache.get(key, 0)
    if count >= RATE_LIMIT:
        return True
    cache.set(key, count + 1, RATE_WINDOW)
    return False


def contact_link(method, contact):
    """A link that opens the conversation with the investor, or '' when there is none."""
    digits = re.sub(r'\D', '', contact)
    if method == 'telegram':
        return f'https://t.me/{contact.lstrip("@")}' if contact.startswith('@') else f'https://t.me/+{digits}'
    if method == 'whatsapp':
        return f'https://wa.me/{digits}'
    if method == 'email':
        return f'mailto:{contact}'
    if method in ('phone', 'signal'):
        return f'tel:+{digits}'
    if method == 'linkedin' and contact.startswith(('http://', 'https://')):
        return contact
    return ''


def notify(lead, ticket_label=''):
    """Email + Telegram. Returns True if at least one channel worked. Never raises."""
    link = contact_link(lead.method, lead.contact)
    try:
        admin_url = settings.SITE_URL + reverse('admin:cars_investorlead_changelist')
    except NoReverseMatch:
        admin_url = ''
    context = {'lead': lead, 'method': lead.get_method_display(), 'ticket': ticket_label, 'link': link,
               'admin_url': admin_url}
    sent_mail = False
    if settings.OBSIDIAN_LEAD_EMAIL:
        sent_mail = mail.send('cars/email/obsidian_lead', [settings.OBSIDIAN_LEAD_EMAIL], 'ru', context)
    sent_tg = False
    chats = settings.OBSIDIAN_TELEGRAM_CHAT_IDS or settings.TELEGRAM_MODERATOR_CHAT_IDS
    if settings.TELEGRAM_BOT_TOKEN and chats:
        e = html.escape
        contact = f'<a href="{e(link)}">{e(lead.contact)}</a>' if link else e(lead.contact)
        lines = ['💎 <b>OBSIDIAN · новый инвестор</b>', '',
                 f'<b>{e(lead.name)}</b>', f'{e(lead.get_method_display())}: {contact}']
        if ticket_label:
            lines.append(f'Чек: {e(ticket_label)}')
        if lead.message:
            lines += ['', e(lead.message)]
        lines += ['', f'Язык страницы: {e(lead.language.upper())}']
        for chat_id in chats:
            if telegram.api('sendMessage', chat_id=chat_id, text='\n'.join(lines), parse_mode='HTML',
                            disable_web_page_preview=True):
                sent_tg = True
    if not (sent_mail or sent_tg):
        logger.error('Obsidian lead #%s saved, but no notification was sent', lead.pk)
    return sent_mail or sent_tg
