from django.db import models
from django.core.validators import MinValueValidator


class PricingPlan(models.Model):
    """Model for pricing plans"""
    name = models.CharField(max_length=100)
    description = models.TextField()
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    annual_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    user_range = models.CharField(max_length=50)  # e.g., "1-50", "51-100"
    is_popular = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    cta_text = models.CharField(max_length=50, default="Start Free Trial")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['monthly_price']

    def __str__(self):
        return self.name

    @property
    def monthly_discount(self):
        """Calculate monthly discount for annual plan"""
        if self.annual_price > 0:
            annual_monthly = self.annual_price / 12
            return round(((self.monthly_price - annual_monthly) / self.monthly_price) * 100, 1)
        return 0

    @property
    def annual_savings(self):
        """Calculate annual savings"""
        return round(self.monthly_price * 12 - self.annual_price, 2)


class PlanFeature(models.Model):
    """Model for plan features"""
    plan = models.ForeignKey(PricingPlan, on_delete=models.CASCADE, related_name='features')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_included = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'title']

    def __str__(self):
        return f"{self.plan.name} - {self.title}"


class AddOn(models.Model):
    """Model for pricing add-ons"""
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    price_unit = models.CharField(max_length=20, default="month")  # month, user, etc.
    is_discussion = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class FAQ(models.Model):
    """Model for frequently asked questions"""
    question = models.CharField(max_length=500)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'question']

    def __str__(self):
        return self.question


