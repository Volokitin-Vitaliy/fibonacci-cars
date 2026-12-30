from datetime import timedelta
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from cars.models import Car, Make
from users.models import CustomUser

from . import report, tracking
from .models import Event, PageView, Presence

IPHONE = ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 '
          '(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
DESKTOP = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
           'Chrome/130.0 Safari/537.36')


def make_car(**kwargs):
    return Car.objects.create(source=Car.Source.HOLLMANN, external_id=kwargs.pop('ext', 'A1'),
                              make=Make.get_by_name(kwargs.pop('make', 'Ferrari')), model=kwargs.pop('model', 'Roma'),
                              price=Decimal('100000'), **kwargs)


class TrackingTests(TestCase):
    def setUp(self):
        self.car = make_car()

    def test_vehicle_page_is_recorded_with_details(self):
        self.client.get(f'/ru/vehicle/{self.car.pk}/', HTTP_USER_AGENT=IPHONE,
                        HTTP_REFERER='https://www.google.com/search?q=ferrari', HTTP_X_REAL_IP='1.2.3.4')
        view = PageView.objects.get()
        self.assertEqual((view.kind, view.car_id, view.lang, view.device, view.browser, view.os),
                         ('car', self.car.pk, 'ru', 'mobile', 'Safari', 'iOS'))
        self.assertEqual((view.source, view.referrer), ('Google', 'google.com'))
        self.assertTrue(view.is_new)
        self.assertNotIn('1.2.3.4', view.visitor)

    def test_same_person_is_one_visitor_and_not_new_again(self):
        for path in ('/ru/', '/ru/vehicles/?utm_source=instagram'):
            self.client.get(path, HTTP_USER_AGENT=DESKTOP, HTTP_X_REAL_IP='5.6.7.8')
        first, second = PageView.objects.order_by('pk')
        self.assertEqual(first.visitor, second.visitor)
        self.assertEqual((first.is_new, second.is_new), (True, False))
        self.assertEqual((first.kind, second.kind, second.source), ('home', 'catalog', 'Instagram'))
        self.client.get('/ru/', HTTP_USER_AGENT=DESKTOP, HTTP_X_REAL_IP='9.9.9.9')
        self.assertEqual(PageView.objects.values('visitor').distinct().count(), 2)

    def test_internal_links_are_not_a_source(self):
        self.client.get('/ru/vehicles/', HTTP_USER_AGENT=DESKTOP, HTTP_REFERER='http://testserver/ru/')
        self.assertEqual(PageView.objects.get().source, '')

    def test_forged_baidu_referrer_is_counted_as_bot(self):
        from analytics import tracking
        from analytics.models import PageView
        ua = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
        self.client.get('/ru/', HTTP_USER_AGENT=ua, HTTP_REFERER='https://m.baidu.com/s?wd=x')
        self.client.get('/ru/vehicles/', HTTP_USER_AGENT=ua)
        visitor = PageView.objects.first().visitor
        tracking.confirm_human(visitor)
        self.assertFalse(PageView.objects.filter(visitor=visitor, is_human=True).exists())

    def test_bots_staff_admin_json_and_errors_are_not_counted(self):
        self.client.get('/ru/', HTTP_USER_AGENT='Mozilla/5.0 (compatible; Googlebot/2.1)')
        self.client.get('/ru/', HTTP_USER_AGENT='')
        self.client.get('/ru/search/suggest/?q=fer', HTTP_USER_AGENT=DESKTOP)
        self.client.get('/ru/vehicle/999999/', HTTP_USER_AGENT=DESKTOP)
        self.client.get('/ru/', HTTP_USER_AGENT=DESKTOP, HTTP_SEC_PURPOSE='prefetch')
        staff = CustomUser.objects.create_superuser('boss@example.com', 'B', 'O', 'Boss-pass-12345')
        self.client.force_login(staff)
        self.client.get('/ru/', HTTP_USER_AGENT=DESKTOP)
        self.client.get(reverse('admin_analytics'), HTTP_USER_AGENT=DESKTOP)
        self.assertEqual(PageView.objects.count(), 0)

    @override_settings(ANALYTICS_DISABLED=True)
    def test_can_be_switched_off(self):
        self.client.get('/ru/', HTTP_USER_AGENT=DESKTOP)
        self.assertEqual(PageView.objects.count(), 0)

    def test_ping_marks_the_visitor_online(self):
        url = reverse('analytics_ping')
        self.client.post(url, {'path': '/ru/', 'car': str(self.car.pk)}, HTTP_USER_AGENT=IPHONE,
                         HTTP_SEC_FETCH_SITE='same-origin')
        presence = Presence.objects.get()
        self.assertEqual((presence.path, presence.car_id, presence.device), ('/ru/', self.car.pk, 'mobile'))
        self.client.post(url, {'path': '/ru/vehicles/'}, HTTP_USER_AGENT=IPHONE, HTTP_SEC_FETCH_SITE='same-origin')
        self.assertEqual(Presence.objects.get().path, '/ru/vehicles/')     # updated, not duplicated
        self.client.post(url, {'path': '/x/'}, HTTP_USER_AGENT=DESKTOP, HTTP_SEC_FETCH_SITE='cross-site')
        self.assertEqual(Presence.objects.count(), 1)                       # other sites cannot ping
        self.assertEqual(report.online()['count'], 1)

    def test_contact_clicks_are_counted_for_real_cars_only(self):
        url = reverse('analytics_event')
        same = {'HTTP_USER_AGENT': IPHONE, 'HTTP_SEC_FETCH_SITE': 'same-origin'}
        self.client.post(url, {'kind': 'whatsapp', 'car': self.car.pk}, **same)
        self.client.post(url, {'kind': 'whatsapp', 'car': 999999}, **same)
        self.client.post(url, {'kind': 'hack', 'car': self.car.pk}, **same)
        self.client.post(url, {'kind': 'phone', 'car': self.car.pk}, HTTP_USER_AGENT=IPHONE, HTTP_ORIGIN='https://evil.example')
        self.assertEqual(list(Event.objects.values_list('kind', 'car_id')), [('whatsapp', self.car.pk)])

    def test_saving_to_favorites_is_an_event(self):
        self.client.post(reverse('cars:favorite', args=[self.car.pk]), HTTP_USER_AGENT=DESKTOP)
        self.assertEqual(Event.objects.get().kind, 'favorite')

    def test_parse_agent_and_sources(self):
        self.assertEqual(tracking.parse_agent(DESKTOP), ('desktop', 'Chrome', 'Windows'))
        self.assertEqual(tracking.parse_agent('Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) Safari/604.1')[0], 'tablet')
        request = RequestFactory().get('/', HTTP_REFERER='https://l.instagram.com/?u=x')
        self.assertEqual(tracking.source_of(request), ('Instagram', 'l.instagram.com'))
        request = RequestFactory().get('/', HTTP_REFERER='https://t.me/fibonaccicars')
        self.assertEqual(tracking.source_of(request)[0], 'Telegram')

    def test_country_from_cloudflare(self):
        self.client.get('/ru/', HTTP_USER_AGENT=DESKTOP, HTTP_CF_IPCOUNTRY='AE')
        self.client.get('/ru/', HTTP_USER_AGENT=DESKTOP, HTTP_CF_IPCOUNTRY='XX', HTTP_X_REAL_IP='10.0.0.1')
        self.assertEqual(list(PageView.objects.order_by('pk').values_list('country', flat=True))[0], 'AE')

    def test_apps_are_recognised_without_a_referrer(self):
        cases = [
            ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Instagram 312.0.0', 'Instagram'),
            ('Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36 [FB_IAB/FB4A;FBAV/450.0]', 'Facebook'),
            ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Mobile/15E148 musical_ly_33.1.0 BytedanceWebview/d8a21c6', 'TikTok'),
            ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Mobile/15E148 com.google.ios.youtube/19.0', 'YouTube'),
            ('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Mobile/15E148 Barcelona 289.0.0.77.109', 'Threads'),
        ]
        for ua, name in cases:
            self.assertEqual(tracking.source_of(RequestFactory().get('/', HTTP_USER_AGENT=ua))[0], name, name)
        inside = RequestFactory().get('/', HTTP_USER_AGENT=cases[0][0], HTTP_REFERER='http://testserver/ru/')
        self.assertEqual(tracking.source_of(inside)[0], '')          # moving inside the site is not a new visit
        tagged = RequestFactory().get('/?utm_source=insta', HTTP_USER_AGENT=DESKTOP)
        self.assertEqual(tracking.source_of(tagged)[0], 'Instagram')  # utm spellings merge with the app name
        self.assertEqual(tracking.source_of(RequestFactory().get('/?utm_source=tiktok'))[0], 'TikTok')
        self.assertEqual(tracking.source_of(RequestFactory().get('/', HTTP_REFERER='https://l.threads.net/?u=x'))[0], 'Threads')

    def test_country_is_empty_without_the_database(self):
        with override_settings(MEDIA_ROOT='/tmp/fibonacci-no-geoip'):
            self.assertEqual(tracking.country_of('8.8.8.8'), '')

    def test_cleanup_deletes_old_rows(self):
        old = timezone.now() - timedelta(days=900)
        PageView.objects.create(created_at=old, visitor='a', path='/', kind='home')
        PageView.objects.create(created_at=timezone.now(), visitor='a', path='/', kind='home')
        Presence.objects.create(visitor='b', last_seen=old, path='/')
        call_command('analytics_cleanup', stdout=StringIO())
        self.assertEqual(PageView.objects.count(), 1)
        self.assertEqual(Presence.objects.count(), 0)


class DashboardTests(TestCase):
    def setUp(self):
        self.popular = make_car(ext='P', model='Purosangue')
        self.quiet = make_car(ext='Q', model='Roma', make='Porsche')
        now = timezone.now()
        for i in range(5):
            PageView.objects.create(created_at=now - timedelta(minutes=i), visitor=f'v{i}', is_new=True, is_human=True,
                                    path=f'/ru/vehicle/{self.popular.pk}/', kind='car', car=self.popular,
                                    device='mobile' if i < 3 else 'desktop', country='DE', lang='ru',
                                    source='Google' if i == 0 else '')
        PageView.objects.create(created_at=now - timedelta(days=40), visitor='old', is_new=True, is_human=True,
                                path='/ru/', kind='home')
        Event.objects.create(created_at=now, visitor='v0', kind='whatsapp', car=self.popular)
        self.admin = CustomUser.objects.create_superuser('boss@example.com', 'B', 'O', 'Boss-pass-12345')

    def test_totals_and_filters(self):
        period = report.Period({'period': 'today'})
        t = report.totals(period.start, period.end, {})
        self.assertEqual((t['visitors'], t['pageviews'], t['car_views'], t['contacts']), (5, 5, 5, 1))
        self.assertEqual(t['contact_rate'], 20.0)
        self.assertEqual(report.totals(period.start, period.end, {'device': 'mobile'})['visitors'], 3)
        self.assertEqual(report.totals(period.start, period.end, {'source': 'direct'})['visitors'], 4)
        self.assertEqual(report.totals(period.start, period.end, {'make': 'porsche'})['visitors'], 0)

    def test_cars_from_most_to_least_viewed_include_unviewed(self):
        period = report.Period({'period': '30d'})
        most, total = report.top_cars(period, {}, 'views')
        self.assertEqual([c.pk for c in most], [self.popular.pk, self.quiet.pk])
        self.assertEqual((most[0].views, most[0].visitors, most[0].contacts, most[1].views), (5, 5, 1, 0))
        least, _ = report.top_cars(period, {}, 'least')
        self.assertEqual(least[0].pk, self.quiet.pk)

    def test_chart_has_every_hour_of_today(self):
        data = report.chart(report.Period({'period': 'today'}), {})
        self.assertEqual(len(data['labels']), 24)
        self.assertEqual(sum(data['visitors']), 5)
        year = report.chart(report.Period({'period': 'year'}), {})
        self.assertEqual(len(year['labels']), 12)

    def test_months_of_the_year(self):
        rows = report.months(timezone.now().year, {})
        self.assertEqual(len(rows), 12)
        self.assertGreaterEqual(sum(r['visitors'] for r in rows), 5)

    def test_page_opens_for_every_period_and_filter(self):
        self.client.force_login(self.admin)
        url = reverse('admin_analytics')
        for query in ('', 'period=realtime', 'period=hour', 'period=yesterday', 'period=7d', 'period=30d',
                      'period=month&month=2026-01', 'period=year&year=2025', 'period=custom&from=2026-01-01&to=2026-02-01',
                      'period=30d&device=mobile&country=DE&source=Google&lang=ru&kind=car&visitor=new&member=no'
                      '&make=ferrari&sort=least&cars=all', 'period=month&month=garbage'):
            response = self.client.get(f'{url}?{query}')
            self.assertEqual(response.status_code, 200, query)
        response = self.client.get(f'{url}?period=today')
        self.assertContains(response, 'Purosangue')
        self.assertEqual(self.client.get(f'{url}?online=1').json()['count'], 2)  # viewed in the last 2 minutes

    def test_only_staff_can_open_it(self):
        user = CustomUser.objects.create_user('u@example.com', 'U', 'S', 'User-pass-12345')
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse('admin_analytics')).status_code, 302)


class HumanCheckTests(TestCase):
    def test_only_browsers_that_run_the_page_script_are_counted(self):
        car = make_car()
        self.client.get('/ru/', HTTP_USER_AGENT=DESKTOP, HTTP_X_REAL_IP='1.1.1.1')          # a scraper: no ping
        self.client.get('/ru/', HTTP_USER_AGENT=IPHONE, HTTP_X_REAL_IP='2.2.2.2')           # a person
        self.client.post(reverse('analytics_ping'), {'path': '/ru/'}, HTTP_USER_AGENT=IPHONE,
                         HTTP_X_REAL_IP='2.2.2.2', HTTP_SEC_FETCH_SITE='same-origin')
        self.assertEqual(sorted(PageView.objects.values_list('is_human', flat=True)), [False, True])
        period = report.Period({'period': 'today'})
        self.assertEqual(report.totals(period.start, period.end, {})['visitors'], 1)
        self.assertEqual(report.totals(period.start, period.end, {'traffic': 'all'})['visitors'], 2)
        self.assertEqual(report.totals(period.start, period.end, {'traffic': 'bots'})['visitors'], 1)
        self.assertEqual(report.bots(period.start, period.end)['visitors'], 1)
        self.assertEqual(car.pk, car.pk)

    def test_old_unchecked_rows_are_left_out_but_can_be_shown(self):
        PageView.objects.create(created_at=timezone.now(), visitor='old', path='/', kind='home')  # is_human None
        period = report.Period({'period': 'today'})
        self.assertEqual(report.totals(period.start, period.end, {})['visitors'], 0)
        self.assertEqual(report.totals(period.start, period.end, {'traffic': 'unverified'})['visitors'], 1)
        self.assertEqual(report.totals(period.start, period.end, {'traffic': 'all'})['visitors'], 1)


class SourceMergeTests(TestCase):
    def test_old_spellings_are_merged(self):
        import importlib
        from django.apps import apps
        for src in ('instagram', 'Instagram', 'ig', 'tiktok', 'youtube'):
            PageView.objects.create(created_at=timezone.now(), visitor=src, path='/', kind='home', source=src)
        importlib.import_module('analytics.migrations.0003_merge_source_spellings').merge(apps, None)
        self.assertEqual(sorted(set(PageView.objects.values_list('source', flat=True))), ['Instagram', 'TikTok', 'YouTube'])
