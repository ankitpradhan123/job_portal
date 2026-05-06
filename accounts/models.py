from django.db import models

# Create your models here.

class AppUser(models.Model):
    USER_STATUS_CHOICES = [
        ('PENDING_PAYMENT', 'Pending Payment'),
        ('ACTIVE', 'Active'),
        ('EXPIRED', 'Expired'),
        ('TERMINATED', 'Terminated'),
    ]
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True, db_index=True)
    country_code = models.CharField(max_length=4, default='+91')
    phone_no = models.CharField(max_length=10)
    google_id = models.CharField(max_length=255, blank=True, null=True, db_index=True)
    user_status = models.CharField(max_length=20, choices=USER_STATUS_CHOICES, default='ACTIVE')
    is_active = models.BooleanField(default=False)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='India')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.email})"

    class Meta:
        db_table = 'accounts"."app_user'

class Plan(models.Model):
    plan_name = models.CharField(max_length=100)
    duration_days = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.plan_name} - {self.price} {self.currency}"

    class Meta:
        db_table = 'accounts"."plan'

class Coupon(models.Model):
    COUPON_TYPE_CHOICES = [
        ('TRIAL', 'Trial'),
        ('DISCOUNT', 'Discount')
    ]

    code = models.CharField(db_index=True,max_length=50, unique=True)
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE)
    coupon_type = models.CharField(db_index=True,max_length=20, choices=COUPON_TYPE_CHOICES)
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    expiry_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.code

    class Meta:
        db_table = 'payments"."coupon'

class CouponUsage(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE)
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE)
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payments"."coupon_usage'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'coupon'],
                name='unique_user_coupon'
            )
        ] # checks combination of user and coupon code

class Order(models.Model):
    ORDER_STATUS_CHOICES = [
        ('CREATED', 'Created'),
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('FAILED', 'Failed'),
    ]
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name='orders')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='orders')
    razorpay_order_id = models.CharField(max_length=255, unique=True, db_index=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    order_status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default='CREATED')
    coupon = models.ForeignKey(Coupon, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.razorpay_order_id} - {self.user.email}"

    class Meta:
        db_table = 'accounts"."order'


class Payment(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='accounts')
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name='accounts')
    razorpay_payment_id = models.CharField(max_length=255, unique=True, db_index=True)
    razorpay_order_id = models.CharField(max_length=255)
    razorpay_signature = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment {self.razorpay_payment_id} - {self.payment_status}"

    class Meta:
        db_table = 'accounts"."payment'


class Subscription(models.Model):
    SUBSCRIPTION_STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('EXPIRED', 'Expired'),
    ]
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name='subscriptions')
    status = models.CharField(max_length=20, choices=SUBSCRIPTION_STATUS_CHOICES, default='ACTIVE')
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} - {self.plan.plan_name} ({self.status})"

    class Meta:
        db_table = 'accounts"."subscription'
