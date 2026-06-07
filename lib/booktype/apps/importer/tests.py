import json

import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from booki.editor.models import Book
from booktype.apps.importer.forms import DOCX_CTYPE
from booktype.tests import TestCase
from booktype.tests.factory_models import (
    UserFactory, BookFactory, BookVersionFactory, ChapterFactory, BookStatusFactory,
    PLAIN_USER_PASSWORD
)


class ImporterViewTest(TestCase):

    def setUp(self):
        super(ImporterViewTest, self).setUp()

        self.superuser = UserFactory(is_superuser=True, is_staff=True)
        self.user = UserFactory()
        self.dispatcher = reverse('importer:upload_book_file')

    def _json(self, response):
        content = response.content
        if isinstance(content, bytes):
            content = content.decode('utf-8')
        return json.loads(content)

    def _book_file(self, name='book.docx', content_type=DOCX_CTYPE):
        return SimpleUploadedFile(name, b'file content', content_type=content_type)

    def test_invalid_file_type_returns_errors_json(self):
        self.client.login(username=self.superuser.username, password=PLAIN_USER_PASSWORD)

        response = self.client.post(self.dispatcher, {
            'book_title': 'Bad import',
            'book_file': self._book_file(name='bad.txt', content_type='text/plain')
        })

        self.assertEquals(response.status_code, 200)
        self.assertEquals(self._json(response), {
            'errors': ['Something went wrong!'],
            'infos': [],
            'warnings': []
        })

    @mock.patch('booktype.apps.importer.views.importer_utils.get_importer_module')
    def test_successful_import_returns_url_and_persists_hidden_flag(self, mock_get_importer_module):
        self.client.login(username=self.superuser.username, password=PLAIN_USER_PASSWORD)
        mock_get_importer_module.return_value = mock.Mock()

        response = self.client.post(self.dispatcher, {
            'book_title': 'Imported title',
            'book_file': self._book_file(),
            'hidden': 'on'
        })

        self.assertEquals(response.status_code, 200)

        book = Book.objects.get(title='Imported title')
        data = self._json(response)

        self.assertEquals(book.hidden, True)
        self.assertEquals(data['url'], reverse('reader:infopage', args=[book.url_title]))
        self.assertEquals(data['errors'], [])
        self.assertEquals(data['infos'], [])
        self.assertEquals(data['warnings'], [])

    @mock.patch('booktype.apps.importer.views.importer_utils.get_importer_module')
    def test_title_collision_appends_numeric_suffix(self, mock_get_importer_module):
        self.client.login(username=self.superuser.username, password=PLAIN_USER_PASSWORD)
        mock_get_importer_module.return_value = mock.Mock()
        BookFactory(title='Imported title')

        response = self.client.post(self.dispatcher, {
            'book_title': 'Imported title',
            'book_file': self._book_file()
        })

        self.assertEquals(response.status_code, 200)
        self.assertTrue(Book.objects.filter(title='Imported title 1').exists())

    @mock.patch('booktype.apps.core.views.get_security')
    def test_missing_upload_permission_returns_forbidden(self, mock_get_security):
        self.client.login(username=self.user.username, password=PLAIN_USER_PASSWORD)
        mock_get_security.return_value = mock.Mock(has_perm=mock.Mock(return_value=False))

        response = self.client.post(self.dispatcher, {
            'book_title': 'Denied import',
            'book_file': self._book_file()
        })

        self.assertEquals(response.status_code, 403)

    @mock.patch('booktype.apps.importer.views.has_book_limit', return_value=False)
    @mock.patch('booktype.apps.importer.views.config.get_configuration', return_value=True)
    @mock.patch('booktype.apps.core.views.get_security')
    def test_admin_only_import_returns_forbidden(self, mock_get_security, mock_get_configuration, mock_has_book_limit):
        self.client.login(username=self.user.username, password=PLAIN_USER_PASSWORD)
        mock_get_security.return_value = mock.Mock(has_perm=mock.Mock(return_value=True))

        response = self.client.post(self.dispatcher, {
            'book_title': 'Denied import',
            'book_file': self._book_file()
        })

        self.assertEquals(response.status_code, 403)

    @mock.patch('booktype.apps.importer.views.has_book_limit', return_value=True)
    @mock.patch('booktype.apps.importer.views.config.get_configuration', return_value=False)
    @mock.patch('booktype.apps.core.views.get_security')
    def test_book_limit_returns_forbidden(self, mock_get_security, mock_get_configuration, mock_has_book_limit):
        self.client.login(username=self.user.username, password=PLAIN_USER_PASSWORD)
        mock_get_security.return_value = mock.Mock(has_perm=mock.Mock(return_value=True))

        response = self.client.post(self.dispatcher, {
            'book_title': 'Denied import',
            'book_file': self._book_file()
        })

        self.assertEquals(response.status_code, 403)

    @mock.patch('booktype.apps.importer.views.importer_utils.get_importer_module')
    def test_importer_exception_is_reported_in_errors(self, mock_get_importer_module):
        self.client.login(username=self.superuser.username, password=PLAIN_USER_PASSWORD)

        def _broken_importer(*args, **kwargs):
            raise Exception('boom')

        mock_get_importer_module.return_value = _broken_importer
        initial_count = Book.objects.count()

        response = self.client.post(self.dispatcher, {
            'book_title': 'Broken import',
            'book_file': self._book_file()
        })

        self.assertEquals(response.status_code, 200)
        data = self._json(response)

        self.assertEquals(Book.objects.count(), initial_count + 1)
        self.assertTrue('boom' in data['errors'][0])
        self.assertFalse('url' in data)


class ImportToChapterViewTest(TestCase):

    def setUp(self):
        super(ImportToChapterViewTest, self).setUp()

        self.owner = UserFactory()
        self.superuser = UserFactory(is_superuser=True, is_staff=True)
        self.user = UserFactory()

        self.book = BookFactory(owner=self.owner)
        self.book.version = BookVersionFactory(book=self.book)
        self.book.save()

        self.status = BookStatusFactory(book=self.book)
        self.chapter = ChapterFactory(book=self.book, version=self.book.version, status=self.status)

        self.dispatcher = reverse(
            'importer:import_to_chapter',
            args=[self.book.url_title, self.chapter.pk]
        )

    def _json(self, response):
        content = response.content
        if isinstance(content, bytes):
            content = content.decode('utf-8')
        return json.loads(content)

    def _chapter_file(self, name='chapter.docx', content_type=DOCX_CTYPE):
        return SimpleUploadedFile(name, b'chapter content', content_type=content_type)

    @mock.patch('booktype.apps.importer.views.get_importer_class')
    def test_successful_import_to_chapter_returns_url_and_content(self, mock_get_importer_class):
        self.client.login(username=self.superuser.username, password=PLAIN_USER_PASSWORD)

        class DummyImporter(object):
            def __init__(self, book, chapter, notifier=None, delegate=None, user=None):
                self.chapter = chapter

            def import_file(self, chapter_file, **kwargs):
                self.chapter.content = 'updated content'

        mock_get_importer_class.return_value = DummyImporter

        response = self.client.post(self.dispatcher, {
            'chapter_file': self._chapter_file(),
            'import_mode': 'append'
        })

        self.assertEquals(response.status_code, 200)
        self.assertEquals(self._json(response), {
            'url': '{}#edit/{}'.format(reverse('edit:editor', args=[self.book.url_title]), self.chapter.pk),
            'new_content': 'updated content',
            'infos': [],
            'warnings': [],
            'errors': []
        })

    def test_invalid_file_type_returns_errors_json(self):
        self.client.login(username=self.superuser.username, password=PLAIN_USER_PASSWORD)

        response = self.client.post(self.dispatcher, {
            'chapter_file': self._chapter_file(name='chapter.txt', content_type='text/plain'),
            'import_mode': 'append'
        })

        self.assertEquals(response.status_code, 200)
        self.assertEquals(self._json(response), {
            'infos': [],
            'warnings': [],
            'errors': ['Something went wrong!']
        })

    @mock.patch('booktype.apps.core.views.get_security_for_book')
    def test_missing_import_to_chapter_permission_returns_forbidden(self, mock_get_security_for_book):
        self.client.login(username=self.user.username, password=PLAIN_USER_PASSWORD)
        mock_get_security_for_book.return_value = mock.Mock(has_perm=mock.Mock(return_value=False))

        response = self.client.post(self.dispatcher, {
            'chapter_file': self._chapter_file(),
            'import_mode': 'append'
        })

        self.assertEquals(response.status_code, 403)
