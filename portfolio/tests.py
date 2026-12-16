from unittest.mock import patch
from django.contrib.staticfiles import finders
from django.core.cache import cache
from django.test import Client
from django.test import SimpleTestCase, override_settings
from django.urls import reverse


@override_settings(ALLOWED_HOSTS=['testserver'])
class PortfolioTests(SimpleTestCase):
    def test_home(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, 'Jainam Saraiya')
        self.assertContains(response, 'HISABO')
        self.assertContains(response, 'MCA')
        self.assertContains(response, 'Marcken Consulting LLP')
        self.assertContains(response, 'Hospital Edition')

    def test_resume(self):
        response = self.client.get(reverse('resume'))
        self.assertContains(response, 'COMPLETED · 2026')
        self.assertContains(response, 'Jainam_Saraiya_Resume_2026.pdf')
        self.assertNotContains(response, 'Jainam_Saraiya_Laravel_Developer.pdf')
        self.assertNotContains(response, 'Expected Graduation')

    def test_profile(self):
        self.assertContains(self.client.get(reverse('profile')), 'Nexora Technologies')

    @override_settings(CONTACT_TRANSPORT='', CONTACT_RECIPIENT='')
    def test_contact(self):
        self.assertContains(self.client.get(reverse('contact')), 'mailto:jainambharvad9@gmail.com')
        self.assertEqual(self.client.post(reverse('contact')).status_code, 503)

    def test_required_static_assets(self):
        for filename in (
            'css/portfolio-2026.css', 'js/portfolio-2026.js',
            'images/profile-photo.jpg', 'images/favicon.svg',
            'Jainam_Saraiya_Resume_2026.pdf',
        ):
            self.assertIsNotNone(finders.find(filename), filename)
        with open(finders.find('Jainam_Saraiya_Resume_2026.pdf'), 'rb') as resume:
            self.assertEqual(resume.read(5), b'%PDF-')



@override_settings(
    ALLOWED_HOSTS=['testserver'],
    CONTACT_TRANSPORT='resend',
    CONTACT_RECIPIENT='owner@example.com',
    CONTACT_FROM_EMAIL='Portfolio <onboarding@resend.dev>',
    RESEND_API_KEY='test-placeholder',
)
class ContactTests(SimpleTestCase):
    valid = {
        'name': 'Test Visitor', 'email': 'visitor@example.com',
        'subject': 'Project inquiry', 'message': 'I would like to discuss a project.',
        'website': '',
    }

    def setUp(self):
        cache.clear()

    def test_form_is_available(self):
        self.assertContains(self.client.get(reverse('contact')), 'csrfmiddlewaretoken')
        self.assertContains(self.client.get(reverse('contact')), 'Send message')

    @patch('portfolio.views.deliver')
    def test_valid_submission(self, deliver):
        response = self.client.post(reverse('contact'), self.valid)
        self.assertContains(response, 'Your message was sent')
        deliver.assert_called_once()
        self.assertEqual(deliver.call_args.args[0]['email'], self.valid['email'])

    @patch('portfolio.views.deliver')
    def test_invalid_submission(self, deliver):
        response = self.client.post(reverse('contact'), dict(self.valid, email='invalid'))
        self.assertEqual(response.status_code, 400)
        deliver.assert_not_called()

    @patch('portfolio.views.deliver')
    def test_bot_honeypot(self, deliver):
        response = self.client.post(reverse('contact'), dict(self.valid, website='spam'))
        self.assertEqual(response.status_code, 400)
        deliver.assert_not_called()

    @patch('portfolio.views.deliver', side_effect=OSError('unavailable'))
    def test_delivery_failure(self, deliver):
        response = self.client.post(reverse('contact'), self.valid)
        self.assertContains(response, 'Your message could not be sent', status_code=503)
        self.assertNotContains(response, 'Your message was sent', status_code=503)

    @patch('portfolio.views.deliver')
    def test_rate_limit(self, deliver):
        for _ in range(3):
            self.assertEqual(self.client.post(reverse('contact'), self.valid).status_code, 200)
        self.assertEqual(self.client.post(reverse('contact'), self.valid).status_code, 429)
        self.assertEqual(deliver.call_count, 3)

    @patch('portfolio.views.deliver')
    def test_csrf_protected(self, deliver):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse('contact'), self.valid).status_code, 403)
        deliver.assert_not_called()

    @patch('portfolio.contact_mail.build_opener')
    def test_resend_payload(self, opener):
        import json
        from portfolio.contact_mail import deliver
        response = opener.return_value.open.return_value.__enter__.return_value
        response.read.return_value = b'{"id":"test-id"}'
        deliver(self.valid)
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.full_url, 'https://api.resend.com/emails')
        data = json.loads(request.data)
        self.assertEqual(data['to'], ['owner@example.com'])
        self.assertEqual(data['reply_to'], ['visitor@example.com'])
        self.assertNotIn('visitor@example.com', data['from'])
