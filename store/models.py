from django.db import models
from django.contrib.auth.models import User

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('eyeglasses', 'Eyeglasses'),
        ('sunglasses', 'Sunglasses'),
        ('computer_glasses', 'Computer Glasses'),
        ('contact_lenses', 'Contact Lenses'),
    ]

    SHAPE_CHOICES = [
        ('rectangle', 'Rectangle'),
        ('round', 'Round'),
        ('wayfarer', 'Wayfarer'),
        ('aviator', 'Aviator'),
        ('cat_eye', 'Cat Eye'),
        ('geometric', 'Geometric'),
        ('none', 'None'), # For contacts
    ]

    SIZE_CHOICES = [
        ('narrow', 'Narrow'),
        ('medium', 'Medium'),
        ('wide', 'Wide'),
        ('extra_wide', 'Extra Wide'),
        ('none', 'None'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.FloatField()
    discount_percentage = models.FloatField(default=0.0)
    stock_quantity = models.PositiveIntegerField(default=10)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='eyeglasses')
    
    # Eyewear specific attributes
    frame_shape = models.CharField(max_length=20, choices=SHAPE_CHOICES, default='rectangle')
    frame_size = models.CharField(max_length=20, choices=SIZE_CHOICES, default='medium')
    frame_color = models.CharField(max_length=50, blank=True, null=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    material = models.CharField(max_length=50, blank=True, null=True)

    image = models.ImageField(upload_to='products/', null=True, blank=True)
    image_url = models.URLField(max_length=500, null=True, blank=True)
    
    # Contact lenses specific attributes (additive)
    LENS_TYPE_CHOICES = [
        ('spherical', 'Spherical'),
        ('toric', 'Toric'),
        ('multifocal', 'Multifocal'),
        ('colored', 'Colored'),
    ]
    WEAR_DURATION_CHOICES = [
        ('daily', 'Daily'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    lens_type = models.CharField(max_length=50, blank=True, null=True, choices=LENS_TYPE_CHOICES)
    wear_duration = models.CharField(max_length=50, blank=True, null=True, choices=WEAR_DURATION_CHOICES)
    pack_size = models.CharField(max_length=50, blank=True, null=True)
    power_required = models.BooleanField(default=False)

    @property
    def discounted_price(self):
        return self.price * (1 - self.discount_percentage / 100)

    def __str__(self):
        return f"{self.name} - {self.brand} ({self.category})"


class Prescription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='prescriptions')
    name = models.CharField(max_length=100, default="My Prescription")
    
    # Right Eye (OD)
    od_sph = models.FloatField(default=0.0)
    od_cyl = models.FloatField(default=0.0)
    od_axis = models.IntegerField(default=0)
    od_add = models.FloatField(default=0.0)
    
    # Left Eye (OS)
    os_sph = models.FloatField(default=0.0)
    os_cyl = models.FloatField(default=0.0)
    os_axis = models.IntegerField(default=0)
    os_add = models.FloatField(default=0.0)
    
    # Pupillary Distance
    pd = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.name}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    mobile = models.CharField(max_length=15, unique=True, null=True, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], null=True, blank=True)
    
    def __str__(self):
        return self.user.username


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    
    # Optional Lens Details
    LENS_PACKAGE_CHOICES = [
        ('frame_only', 'Frame Only'),
        ('single_vision', 'Single Vision'),
        ('bifocal', 'Bifocal / Progressive'),
        ('zero_power', 'Zero Power (Computer)'),
    ]
    lens_package = models.CharField(max_length=20, choices=LENS_PACKAGE_CHOICES, default='frame_only')
    lens_price = models.FloatField(default=0.0)
    prescription = models.ForeignKey(Prescription, on_delete=models.SET_NULL, null=True, blank=True)

    def subtotal(self):
        return (self.product.discounted_price + self.lens_price) * self.quantity

    def __str__(self):
        return f"{self.user.username} - {self.product.name} ({self.lens_package})"


class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Processing', 'Processing Lenses'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]
    PAYMENT_METHOD_CHOICES = [
        ('COD', 'Cash on Delivery'),
        ('UPI', 'UPI Payment'),
    ]
    PAYMENT_STATUS_CHOICES = [
        ('UNPAID', 'Unpaid'),
        ('PENDING_VERIFICATION', 'Pending Verification'),
        ('PAID', 'Paid'),
    ]
    DELIVERY_TYPE_CHOICES = [
        ('DELIVERY', 'Home Delivery'),
        ('PICKUP', 'Store Pickup'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    address = models.TextField()
    mobile = models.CharField(max_length=15)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    prescription_file = models.FileField(upload_to='prescriptions/', null=True, blank=True)
    stock_restored = models.BooleanField(default=False)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='COD')
    payment_status = models.CharField(max_length=30, choices=PAYMENT_STATUS_CHOICES, default='UNPAID')
    utr_number = models.CharField(max_length=50, blank=True, null=True)
    delivery_type = models.CharField(max_length=20, choices=DELIVERY_TYPE_CHOICES, default='DELIVERY')
    delivery_charge = models.FloatField(default=0.0)
    prescription = models.ForeignKey(Prescription, on_delete=models.SET_NULL, null=True, blank=True)
    payment_verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_orders')
    payment_verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Restore stock exactly once if order is cancelled
        if self.pk and self.status == 'Cancelled' and not self.stock_restored:
            from django.db.models import F
            for item in self.items.all():
                Product.objects.filter(pk=item.product_id).update(
                    stock_quantity=F('stock_quantity') + item.quantity
                )
            self.stock_restored = True
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"
    

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.FloatField()
    
    # Snapshot of lens details
    lens_package = models.CharField(max_length=50, blank=True, null=True)
    lens_price = models.FloatField(default=0.0)
    prescription_details = models.TextField(blank=True, null=True) # Storing stringified prescription to avoid relation loss if prescription is deleted

    def subtotal(self):
        return self.quantity * (self.price + self.lens_price)


class Invoice(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='invoice')
    serial_number = models.CharField(max_length=50, unique=True)
    pdf = models.FileField(upload_to='invoices/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Invoice {self.serial_number} for Order #{self.order.id}"


class HomeVisitRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SCHEDULED', 'Scheduled'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled')
    ]
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    preferred_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='PENDING')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Home Visit: {self.name} ({self.phone}) - {self.status}"


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=50)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_id} - {self.status} at {self.created_at}"


class StorePaymentSettings(models.Model):
    upi_id = models.CharField(max_length=100, blank=True, null=True, help_text="Store UPI ID / VPA")
    display_name = models.CharField(max_length=150, default="MAXVISION Optical")
    qr_image = models.ImageField(upload_to='payment_qr/', blank=True, null=True, help_text="Upload official shop UPI QR Code")
    upi_enabled = models.BooleanField(default=False, help_text="Enable UPI QR Payment on Checkout")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Store Payment Setting"
        verbose_name_plural = "Store Payment Settings"

    def __str__(self):
        return f"Payment Settings (UPI {'Enabled' if self.upi_enabled else 'Disabled'})"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    full_name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    street_address = models.TextField()
    city = models.CharField(max_length=100, default='Ranchi')
    state = models.CharField(max_length=100, default='Jharkhand')
    pincode = models.CharField(max_length=10)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_default', '-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.street_address[:30]}, {self.city}"

    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class Store(models.Model):
    STATUS_CHOICES = [
        ('flagship', 'Flagship Store'),
        ('active', 'Active Store'),
        ('opening_soon', 'Opening Soon'),
    ]

    name = models.CharField(max_length=150)
    tagline = models.CharField(max_length=150, blank=True, null=True)
    address_line = models.CharField(max_length=255)
    area = models.CharField(max_length=100)
    city = models.CharField(max_length=100, default='Ranchi')
    state = models.CharField(max_length=100, default='Jharkhand')
    pincode = models.CharField(max_length=10)

    phone_primary = models.CharField(max_length=20, blank=True, null=True)
    phone_secondary = models.CharField(max_length=20, blank=True, null=True)
    whatsapp = models.CharField(max_length=20, blank=True, null=True)

    opening_time = models.TimeField(blank=True, null=True)
    closing_time = models.TimeField(blank=True, null=True)

    maps_url = models.TextField(blank=True, null=True)
    embed_url = models.TextField(blank=True, null=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    is_pickup_point = models.BooleanField(default=False)
    photo = models.ImageField(upload_to='stores/', blank=True, null=True)
    display_order = models.PositiveIntegerField(default=0)
    is_visible = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Store'
        verbose_name_plural = 'Stores'

    def __str__(self):
        return f"{self.name} ({self.area})"



