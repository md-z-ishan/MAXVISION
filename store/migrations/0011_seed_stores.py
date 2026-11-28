from django.db import migrations
import datetime

def seed_stores(apps, schema_editor):
    Store = apps.get_model('store', 'Store')
    # Strictly idempotent: seed only if table is completely empty so owner edits are never overwritten
    if Store.objects.exists():
        return

    stores_data = [
        {
            'name': 'MAXVISION',
            'tagline': 'Flagship Store',
            'address_line': 'Shop 4, Sheetal Tower, Taxi Stand, Main Road',
            'area': 'Taxi Stand, Main Road',
            'city': 'Ranchi',
            'state': 'Jharkhand',
            'pincode': '834001',
            'phone_primary': '7485067874',
            'phone_secondary': '7033353140',
            'whatsapp': '917485067874',
            'opening_time': datetime.time(10, 0),
            'closing_time': datetime.time(20, 30),
            'maps_url': 'https://www.google.com/maps/search/?api=1&query=Sheetal+Tower+Taxi+Stand+Main+Road+Ranchi+Jharkhand',
            'embed_url': 'https://www.google.com/maps?q=Sheetal+Tower+Taxi+Stand+Main+Road+Ranchi+Jharkhand&output=embed',
            'status': 'flagship',
            'is_pickup_point': True,
            'display_order': 1,
            'is_visible': True,
        },
        {
            'name': 'Optics World',
            'tagline': None,
            'address_line': 'Sunita Mall, Near Argora Chowk',
            'area': 'Argora Chowk',
            'city': 'Ranchi',
            'state': 'Jharkhand',
            'pincode': '834002',
            'phone_primary': '07947125752',
            'phone_secondary': '7033353140',
            'whatsapp': None,
            'opening_time': datetime.time(10, 0),
            'closing_time': datetime.time(20, 30),
            'maps_url': "https://www.google.com/maps/place/23%C2%B021'15.0%22N+85%C2%B017'58.6%22E/@23.354167,85.299611,17z",
            'embed_url': 'https://www.google.com/maps?q=23.354167,85.299611&hl=en&z=16&output=embed',
            'status': 'active',
            'is_pickup_point': False,
            'display_order': 2,
            'is_visible': True,
        },
        {
            'name': 'MAXVISION – Daily Market',
            'tagline': 'Opening Soon',
            'address_line': 'Daily Market',
            'area': 'Daily Market',
            'city': 'Ranchi',
            'state': 'Jharkhand',
            'pincode': '834001',
            'phone_primary': None,
            'phone_secondary': None,
            'whatsapp': None,
            'opening_time': datetime.time(10, 0),
            'closing_time': datetime.time(20, 0),
            'maps_url': None,
            'embed_url': None,
            'status': 'opening_soon',
            'is_pickup_point': False,
            'display_order': 3,
            'is_visible': True,
        },
        {
            'name': 'MAXVISION – Over Bridge',
            'tagline': 'Opening Soon',
            'address_line': 'Over Bridge',
            'area': 'Over Bridge',
            'city': 'Ranchi',
            'state': 'Jharkhand',
            'pincode': '834001',
            'phone_primary': None,
            'phone_secondary': None,
            'whatsapp': None,
            'opening_time': datetime.time(10, 0),
            'closing_time': datetime.time(20, 0),
            'maps_url': None,
            'embed_url': None,
            'status': 'opening_soon',
            'is_pickup_point': False,
            'display_order': 4,
            'is_visible': True,
        },
        {
            'name': 'MAXVISION – Harmu',
            'tagline': 'Opening Soon',
            'address_line': 'Harmu',
            'area': 'Harmu',
            'city': 'Ranchi',
            'state': 'Jharkhand',
            'pincode': '834002',
            'phone_primary': None,
            'phone_secondary': None,
            'whatsapp': None,
            'opening_time': datetime.time(10, 0),
            'closing_time': datetime.time(20, 0),
            'maps_url': None,
            'embed_url': None,
            'status': 'opening_soon',
            'is_pickup_point': False,
            'display_order': 5,
            'is_visible': True,
        },
    ]

    for item in stores_data:
        Store.objects.create(**item)


def reverse_seed(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('store', '0010_store_model'),
    ]

    operations = [
        migrations.RunPython(seed_stores, reverse_seed),
    ]

