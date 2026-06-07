from rest_framework import status

from django.urls import reverse

from booktype.tests import TestCase
from booktype.tests.factory_models import UserFactory, BookGroupFactory


class GroupListTest(TestCase):

    def setUp(self):
        super(GroupListTest, self).setUp()

        self.dispatcher = reverse('portal:list_groups')
        self.user = UserFactory()
        self.member = UserFactory()

        # setup for groups
        self.bookGroup = BookGroupFactory(members=(self.user, self.member))

    def tearDown(self):
        self.member.delete()
        self.user.delete()

    def test_accounts(self):
        response = self.client.get(self.dispatcher)

        self.assertEquals(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_anonymous_group(self):
        response = self.client.get(self.dispatcher)
        self.assertEquals(response.status_code, status.HTTP_403_FORBIDDEN)
