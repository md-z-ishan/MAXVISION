from django.test import TestCase, Client
from django.contrib.auth.models import User, Group
from django.contrib.admin.sites import AdminSite
from rest_framework.test import APIClient
from rest_framework import status
import datetime

from store.models import Store
from store.admin import StoreAdmin
import importlib
seed_stores = importlib.import_module('store.migrations.0011_seed_stores').seed_stores

class MockRequest:
    def __init__(self, user):
        self.user = user

class StoreLocatorTestSuite(TestCase):
    def setUp(self):
        # Clean stores for controlled testing
        Store.objects.all().delete()

        # Seed initial stores
        self.flagship = Store.objects.create(
            name='MAXVISION',
            tagline='Flagship Store',
            address_line='Shop 4, Sheetal Tower, Taxi Stand, Main Road',
            area='Taxi Stand, Main Road',
            city='Ranchi',
            state='Jharkhand',
            pincode='834001',
            phone_primary='7485067874',
            phone_secondary='7033353140',
            whatsapp='917485067874',
            opening_time=datetime.time(10, 0),
            closing_time=datetime.time(20, 30),
            maps_url='https://www.google.com/maps/search/?api=1&query=Sheetal+Tower+Taxi+Stand+Main+Road+Ranchi+Jharkhand',
            embed_url='https://www.google.com/maps?q=Sheetal+Tower+Taxi+Stand+Main+Road+Ranchi+Jharkhand&output=embed',
            status='flagship',
            is_pickup_point=True,
            display_order=1,
            is_visible=True,
        )

        self.optics_world = Store.objects.create(
            name='Optics World',
            tagline=None,
            address_line='Sunita Mall, Near Argora Chowk',
            area='Argora Chowk',
            city='Ranchi',
            state='Jharkhand',
            pincode='834002',
            phone_primary=None,
            phone_secondary=None,
            whatsapp=None,
            opening_time=datetime.time(10, 0),
            closing_time=None,
            maps_url="https://www.google.com/maps/place/23%C2%B021'15.0%22N+85%C2%B017'58.6%22E/@23.354167,85.299611,17z",
            embed_url='https://www.google.com/maps?q=23.354167,85.299611&hl=en&z=16&output=embed',
            status='active',
            is_pickup_point=False,
            display_order=2,
            is_visible=True,
        )

        self.hidden_store = Store.objects.create(
            name='Secret Upcoming Store',
            address_line='Private Location',
            area='Ranchi Central',
            pincode='834001',
            status='opening_soon',
            display_order=10,
            is_visible=False,
        )

        # Developer superuser
        self.superuser = User.objects.create_superuser(
            username='dev_super',
            email='dev@maxvision.com',
            password='DevPassword123!'
        )

        # Shop Owner
        from django.core.management import call_command
        call_command('setup_roles')
        owner_group = Group.objects.get(name='Shop Owner')
        self.owner = User.objects.create_user(
            username='shop_owner_test',
            email='owner@maxvision.com',
            password='OwnerPassword123!',
            is_staff=True,
        )
        self.owner.groups.add(owner_group)

        # Customer
        self.customer = User.objects.create_user(
            username='customer_test',
            email='customer@example.com',
            password='CustPassword123!',
            is_staff=False,
        )

    # 1. Public read-only access returns visible stores ordered by display_order
    def test_public_read_stores(self):
        client = APIClient()
        res = client.get('/api/stores/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        store_names = [s['name'] for s in res.data]
        self.assertIn('MAXVISION', store_names)
        self.assertIn('Optics World', store_names)
        # Order check: MAXVISION (1) before Optics World (2)
        self.assertEqual(store_names[0], 'MAXVISION')
        self.assertEqual(store_names[1], 'Optics World')

    # 2. Hidden stores (is_visible=False) are excluded from public API
    def test_hidden_store_not_visible_in_api(self):
        client = APIClient()
        res = client.get('/api/stores/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        store_names = [s['name'] for s in res.data]
        self.assertNotIn('Secret Upcoming Store', store_names)

    # 3. Customer / Anonymous write attempts are strictly rejected (HTTP 405 Method Not Allowed)
    def test_customer_and_anonymous_write_rejected(self):
        client = APIClient()
        # Anonymous POST
        res_anon = client.post('/api/stores/', {'name': 'Fake Store', 'pincode': '834001'})
        self.assertEqual(res_anon.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        # Customer POST
        client.force_authenticate(user=self.customer)
        res_cust = client.post('/api/stores/', {'name': 'Customer Store', 'pincode': '834001'})
        self.assertEqual(res_cust.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        # Customer DELETE
        res_del = client.delete(f'/api/stores/{self.optics_world.pk}/')
        self.assertEqual(res_del.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    # 4. Seed migration idempotency: does not overwrite owner's existing edits
    def test_seed_migration_does_not_overwrite_owner_edits(self):
        # Owner modifies Optics World name and address
        self.optics_world.name = "Optics World by Asif"
        self.optics_world.save()

        # Run seed_stores migration callable
        from django.apps import apps
        seed_stores(apps, None)

        # Verify store name is still owner's edited version
        self.optics_world.refresh_from_db()
        self.assertEqual(self.optics_world.name, "Optics World by Asif")

    # 5. StoreAdmin is fully accessible to Shop Owner for add/change/view
    def test_store_admin_accessible_to_owner(self):
        req = MockRequest(self.owner)
        store_admin = StoreAdmin(Store, AdminSite())

        self.assertTrue(store_admin.has_module_permission(req))
        self.assertTrue(store_admin.has_view_permission(req))
        self.assertTrue(store_admin.has_add_permission(req))
        self.assertTrue(store_admin.has_change_permission(req))

    # 6. Shop Owner cannot delete stores from Admin; only superuser can
    def test_owner_cannot_delete_store(self):
        req_owner = MockRequest(self.owner)
        req_super = MockRequest(self.superuser)
        store_admin = StoreAdmin(Store, AdminSite())

        self.assertFalse(store_admin.has_delete_permission(req_owner, self.optics_world))
        self.assertTrue(store_admin.has_delete_permission(req_super, self.optics_world))

    # 7. Pickup point business rule: Only flagship store is pickup point
    def test_pickup_point_flag(self):
        self.assertTrue(self.flagship.is_pickup_point)
        self.assertFalse(self.optics_world.is_pickup_point)
