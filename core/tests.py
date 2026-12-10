from pathlib import Path
from tempfile import TemporaryDirectory

from django.http import HttpResponseNotFound
from django.test import RequestFactory, SimpleTestCase, override_settings
from django.utils.module_loading import import_string

from settings.prod import MIDDLEWARE


class ProductionMediaTests(SimpleTestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.media_root = root / 'media'
        self.static_root = root / 'static'
        (self.media_root / 'uploads' / 'small').mkdir(parents=True)
        self.static_root.mkdir()
        (self.media_root / 'uploads' / 'crew1_home.png').write_bytes(b'fullsize')
        (self.media_root / 'uploads' / 'small' / 'crew1_home.png').write_bytes(b'thumbnail')
        (self.media_root / 'private.txt').write_text('not public')
        (self.static_root / 'site.css').write_text('body {}')
        self.settings_override = override_settings(
            DEBUG=False,
            PRODUCTION=True,
            MEDIA_ROOT=self.media_root,
            MEDIA_URL='/media/',
            STATIC_ROOT=self.static_root,
            STATIC_URL='/static/',
            WHITENOISE_AUTOREFRESH=False,
            WHITENOISE_USE_FINDERS=False,
        )
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        middleware_class = import_string(MIDDLEWARE[1])
        self.middleware = middleware_class(lambda request: HttpResponseNotFound())
        self.factory = RequestFactory()

    def test_bundled_images_and_existing_static_files(self):
        for url, content, content_type in [
            ('/media/uploads/crew1_home.png', b'fullsize', 'image/png'),
            ('/media/uploads/small/crew1_home.png', b'thumbnail', 'image/png'),
            ('/static/site.css', b'body {}', 'text/css'),
        ]:
            with self.subTest(url=url):
                response = self.middleware(self.factory.get(url))
                self.addCleanup(response.close)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(b''.join(response.streaming_content), content)
                self.assertEqual(response['Content-Type'].split(';')[0], content_type)

    def test_missing_files_and_files_outside_uploads_are_not_served(self):
        for url in [
            '/media/uploads/missing.png',
            '/media/private.txt',
            '/media/uploads/../private.txt',
            '/uploads/crew1_home.png',
        ]:
            with self.subTest(url=url):
                response = self.middleware(self.factory.get(url))
                self.addCleanup(response.close)
                self.assertEqual(response.status_code, 404)
