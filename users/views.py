from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.utils.translation import get_language
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from . import captcha, verification
from .forms import AccountForm, LoginForm, RegistrationForm

User = get_user_model()


def register(request):
    if request.user.is_authenticated:
        return redirect('cars:my_cars')
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid() and captcha.check(request, form):
        user = form.save(commit=False)
        user.language = get_language() or 'en'
        user.is_active = False  # until the email address is confirmed
        user.save()
        verification.send_link(request, user)
        request.session['verify_email'] = user.email
        return redirect('users:verify_sent')
    return render(request, 'users/register.html', {'form': form})


def verify_sent(request):
    """"Check your inbox" page with a button to send the link again."""
    email = request.session.get('verify_email', '')
    if request.method == 'POST':
        email = (request.POST.get('email') or email).strip().lower()
        user = User.objects.filter(email__iexact=email).first()
        # Same answer whether or not the address is registered.
        if user and user.awaits_verification and verification.may_resend(request, user):
            verification.send_link(request, user)
        request.session['verify_email'] = email
        messages.success(request, _('If this address is waiting for confirmation, we have sent the link again.'))
        return redirect('users:verify_sent')
    return render(request, 'users/verify_sent.html', {'email': email})


def verify_email(request, uidb64, token):
    user = verification.user_from_link(uidb64, token)
    if user is None:
        return render(request, 'users/verify_failed.html', status=400)
    if request.method != 'POST':
        # Mail scanners and link previews open links on their own; only a button press
        # by a person confirms the address.
        return render(request, 'users/confirm_action.html', {
            'title': _('Confirm your email'), 'email': user.email,
            'text': _('Press the button to confirm %(email)s and activate your account.') % {'email': user.email},
            'button': _('Confirm email'),
        })
    if not user.email_verified or not user.is_active:
        user.email_verified = True
        user.is_active = True
        user.save(update_fields=['email_verified', 'is_active'])
    request.session.pop('verify_email', None)
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    messages.success(request, _('Your email is confirmed. Welcome to FIBONACCI!'))
    return redirect('cars:my_cars')


def confirm_email_change(request, token):
    found = verification.email_change_from_link(token)
    if found is None:
        return render(request, 'users/verify_failed.html', status=400)
    user, new_email = found
    if request.method != 'POST':
        return render(request, 'users/confirm_action.html', {
            'title': _('Confirm your new email'), 'email': new_email,
            'text': _('Press the button to use %(email)s for your account.') % {'email': new_email},
            'button': _('Confirm email'),
        })
    if User.objects.filter(email__iexact=new_email).exclude(pk=user.pk).exists():
        messages.error(request, _('This email is already in use.'))
        return redirect('users:account')
    user.email = new_email
    user.email_verified = True
    user.save(update_fields=['email', 'email_verified'])
    messages.success(request, _('Your email has been changed to %(email)s.') % {'email': new_email})
    return redirect('users:account')


class EmailLoginView(LoginView):
    template_name = 'users/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_invalid(self, form):
        # Right password but the email is not confirmed yet: send a fresh link right away
        # (at most once a minute) instead of making the person look for a button.
        email = getattr(form, 'unverified_email', None)
        if email:
            user = User.objects.filter(email__iexact=email).first()
            if user and user.awaits_verification and verification.may_resend(self.request, user):
                verification.send_link(self.request, user)
                form.link_sent = True
            self.request.session['verify_email'] = email
        return super().form_invalid(form)


@require_POST
def logout(request):
    auth_logout(request)
    return redirect('cars:home')


@login_required
def account(request):
    current_email = request.user.email
    form = AccountForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        new_email = form.cleaned_data['email']
        user = form.save(commit=False)
        user.email = current_email  # changes only after the new address is confirmed
        user.save()
        if new_email != current_email.lower():
            verification.send_change_link(request, user, new_email)
            notice = _('To change your email, open the link we sent to %(email)s. Until then your current address stays.')  # noqa: E501
            messages.info(request, notice % {'email': new_email})
        else:
            messages.success(request, _('Your details have been saved.'))
        return redirect('users:account')
    return render(request, 'users/account.html', {'form': form, 'section': 'account'})


def password_reset(request):
    """Forgot password: enter the email, get a link. The same answer whether or not the
    address is registered, so nobody can find out who has an account."""
    from django import forms

    class EmailForm(forms.Form):
        email = forms.EmailField(label=_('Email'), max_length=254)

    form = EmailForm(request.POST or None, initial={'email': request.GET.get('email', '')})
    if request.method == 'POST' and form.is_valid() and captcha.check(request, form):
        user = User.objects.filter(email__iexact=form.cleaned_data['email']).first()
        if user and verification.may_send_reset(user):
            verification.send_reset_link(request, user)
        request.session['reset_email'] = form.cleaned_data['email']
        return redirect('users:password_reset_sent')
    return render(request, 'users/password_reset.html', {'form': form})


def password_reset_sent(request):
    return render(request, 'users/password_reset_sent.html', {'email': request.session.get('reset_email', '')})


def password_reset_confirm(request, uidb64, token):
    user = verification.user_from_link(uidb64, token)
    if user is None:
        return render(request, 'users/password_reset_failed.html', status=400)
    form = SetPasswordForm(user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()   # other sessions of this account are signed out by the password change
        # The link came by email, so the address is confirmed; a lockout from wrong passwords is lifted.
        if not user.email_verified or not user.is_active:
            user.email_verified = user.is_active = True
            user.save(update_fields=['email_verified', 'is_active'])
        try:
            from axes.utils import reset as axes_reset
            axes_reset(username=user.email)
        except Exception:
            pass
        request.session.pop('reset_email', None)
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(request, _('Your new password is saved. You are logged in.'))
        return redirect('cars:my_cars')
    return render(request, 'users/password_reset_confirm.html', {'form': form, 'email': user.email})
