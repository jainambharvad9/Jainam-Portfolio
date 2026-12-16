from django.contrib.staticfiles import finders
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

    def test_contact(self):
        self.assertContains(self.client.get(reverse('contact')), 'mailto:jainamsaraiya9@gmail.com')
        self.assertEqual(self.client.post(reverse('contact')).status_code, 405)

    def test_required_static_assets(self):
        for filename in (
            'css/portfolio-2026.css', 'js/portfolio-2026.js',
            'images/profile-photo.jpg', 'images/favicon.svg',
            'Jainam_Saraiya_Resume_2026.pdf',
        ):
            self.assertIsNotNone(finders.find(filename), filename)
        with open(finders.find('Jainam_Saraiya_Resume_2026.pdf'), 'rb') as resume:
            self.assertEqual(resume.read(5), b'%PDF-')
