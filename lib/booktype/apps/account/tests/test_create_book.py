import json

import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from booki.editor.models import Book, Language, License
from booktype.tests import TestCase
from booktype.tests.factory_models import UserFactory, BookFactory, PLAIN_USER_PASSWORD
from booktype.apps.importer.forms import DOCX_CTYPE


class CreateBookViewTest(TestCase):

    def setUp(self):
        super(CreateBookViewTest, self).setUp()

        self.user = UserFactory()
        self.client.login(username=self.user.username, password=PLAIN_USER_PASSWORD)

        self.language, _ = Language.objects.get_or_create(
            abbrevation='en',
            defaults={'name': 'English'},
        )
        self.license, _ = License.objects.get_or_create(
            abbrevation='cc-by',
            defaults={'name': 'CC BY'},
        )

        self.dispatcher = reverse('accounts:create_book', args=[self.user.username])

    def _json(self, response):
        content = response.content
        if isinstance(content, bytes):
            content = content.decode('utf-8')
        return json.loads(content)

    def _post_data(self, **extra):
        data = {
            'title': 'New Book',
            'author': 'Author Name',
            'license': self.license.abbrevation,
            'language': self.language.abbrevation,
            'visible_to_everyone': 'on',
            'description': 'Book description',
            'creation_mode': 'scratch'
        }
        data.update(extra)
        return data

    @mock.patch('booktype.apps.account.views.has_book_limit', return_value=False)
    @mock.patch('booktype.apps.account.views.config.get_configuration', return_value=False)
    def test_get_check_returns_availability(self, mock_get_configuration, mock_has_book_limit):
        response = self.client.get(self.dispatcher, {'q': 'check', 'bookname': 'Available Book'})

        self.assertEquals(response.status_code, 200)
        self.assertEquals(self._json(response), {'available': True})

    @mock.patch('booktype.apps.account.views.has_book_limit', return_value=False)
    @mock.patch('booktype.apps.account.views.config.get_configuration', return_value=False)
    def test_get_check_returns_unavailable_for_existing_book(self, mock_get_configuration, mock_has_book_limit):
        BookFactory(title='Existing Book', url_title='existing-book')

        response = self.client.get(self.dispatcher, {'q': 'check', 'bookname': 'Existing Book'})

        self.assertEquals(response.status_code, 200)
        self.assertEquals(self._json(response), {'available': False})

    @mock.patch('booktype.apps.account.views.MetadataForm')
    @mock.patch('booktype.apps.account.views.has_book_limit', return_value=False)
    @mock.patch('booktype.apps.account.views.config.get_configuration', return_value=False)
    def test_post_creates_book_from_scratch(self, mock_get_configuration, mock_has_book_limit, mock_metadata_form):
        mock_metadata_form.return_value.is_valid.return_value = False

        response = self.client.post(self.dispatcher, self._post_data())

        self.assertEquals(response.status_code, 200)

        book = Book.objects.get(title='New Book')
        self.assertEquals(book.owner, self.user)
        self.assertEquals(book.author, 'Author Name')
        self.assertEquals(book.license, self.license)
        self.assertEquals(book.language, self.language)
        self.assertEquals(book.hidden, False)
        self.assertEquals(book.description, 'Book description')
        self.assertEquals(
            self._json(response),
            {'redirect': reverse('reader:infopage', args=[book.url_title])}
        )

    @mock.patch('booktype.apps.account.views.import_based_on_file')
    @mock.patch('booktype.apps.account.views.MetadataForm')
    @mock.patch('booktype.apps.account.views.has_book_limit', return_value=False)
    @mock.patch('booktype.apps.account.views.config.get_configuration', return_value=False)
    def test_post_uses_based_on_file_branch(self, mock_get_configuration, mock_has_book_limit,
                                            mock_metadata_form, mock_import_based_on_file):
        mock_metadata_form.return_value.is_valid.return_value = False
        import_file = SimpleUploadedFile('import.docx', b'docx content', content_type=DOCX_CTYPE)

        response = self.client.post(
            self.dispatcher,
            self._post_data(creation_mode='based_on_file', import_file=import_file)
        )

        self.assertEquals(response.status_code, 200)
        self.assertTrue(mock_import_based_on_file.called)

    @mock.patch('booktype.apps.account.views.has_book_limit', return_value=False)
    @mock.patch('booktype.apps.account.views.config.get_configuration', return_value=True)
    def test_post_is_forbidden_when_admin_only_creation_enabled(self, mock_get_configuration, mock_has_book_limit):
        response = self.client.post(self.dispatcher, self._post_data())

        self.assertEquals(response.status_code, 403)

    @mock.patch('booktype.apps.account.views.has_book_limit', return_value=True)
    @mock.patch('booktype.apps.account.views.config.get_configuration', return_value=False)
    def test_post_is_forbidden_when_book_limit_reached(self, mock_get_configuration, mock_has_book_limit):
        response = self.client.post(self.dispatcher, self._post_data())

        self.assertEquals(response.status_code, 403)
