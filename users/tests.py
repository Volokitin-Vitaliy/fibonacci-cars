from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse

User = get_user_model()

# Create your tests here.


class PasswordResetTests(TestCase):
    def setUp(self):
        from django.core.cache import cache
        cache.clear()
        self.user = User.objects.create_user('reset@example.com', 'Ivan', 'Petrov', 'Old-pass-12345')
        self.user.language = 'en'
        self.user.save()

    def link_from_mail(self):
        import re
        return re.search(r'https?://\S+/password/reset/\S+/', mail.outbox[-1].body).group(0)

    def test_full_reset(self):
        response = self.client.post(reverse('users:password_reset'), {'email': 'RESET@example.com'})
        self.assertRedirects(response, reverse('users:password_reset_sent'))
        self.assertEqual(mail.outbox[-1].to, ['reset@example.com'])
        link = self.link_from_mail()
        self.assertEqual(self.client.get(link).status_code, 200)            # opening the link changes nothing
        self.assertTrue(User.objects.get(pk=self.user.pk).check_password('Old-pass-12345'))
        response = self.client.post(link, {'new_password1': 'New-pass-67890!', 'new_password2': 'New-pass-67890!'})
        self.assertRedirects(response, reverse('cars:my_cars'), fetch_redirect_response=False)
        self.assertTrue(User.objects.get(pk=self.user.pk).check_password('New-pass-67890!'))
        self.client.logout()
        self.assertEqual(self.client.get(link).status_code, 400)            # used once

    def test_unknown_email_gets_the_same_answer_and_no_mail(self):
        response = self.client.post(reverse('users:password_reset'), {'email': 'nobody@example.com'})
        self.assertRedirects(response, reverse('users:password_reset_sent'))
        self.assertEqual(len(mail.outbox), 0)

    def test_one_email_a_minute(self):
        for _ in range(3):
            self.client.post(reverse('users:password_reset'), {'email': 'reset@example.com'})
        self.assertEqual(len(mail.outbox), 1)

    def test_reset_confirms_an_unverified_email(self):
        self.user.is_active, self.user.email_verified = False, False
        self.user.save()
        self.client.post(reverse('users:password_reset'), {'email': 'reset@example.com'})
        self.client.post(self.link_from_mail(), {'new_password1': 'New-pass-67890!', 'new_password2': 'New-pass-67890!'})
        user = User.objects.get(pk=self.user.pk)
        self.assertTrue(user.is_active and user.email_verified)

    def test_login_page_links_to_reset(self):
        self.assertContains(self.client.get(reverse('users:login')), reverse('users:password_reset'))
