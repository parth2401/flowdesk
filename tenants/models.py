from django.db import models
from django_tenants.models import TenantMixin, DomainMixin

PLAN_CHOICES = [
    
    ('trial', 'Trial (14 Days)'),
    ('starter', 'Starter'),
    ('pro', 'Pro'),
    ('pro', 'Pro'),
    ('enterprise', 'Enterprise'),
    
]

PLAN_LIMITS = {
    
    'trial': {'seats': 5, 'projects':3, 'storage_mb': 500},
    'starter': {'seats': 10, 'projects':10, 'storage_mb':5000},
    'pro': {'seats':50, 'projects':999, 'storage_mb':50000},
    'enterprise': {'seats': 999, 'projects':999, 'storage_mb':999999},
}

class Tenant(TenantMixin):
    name        = models.CharField(max_length=150)
    owner_email = models.EmailField(unique=True)
    plan        = models.CharField(max_length=20, choices=PLAN_CHOICES, default='trial')
    is_active   = models.BooleanField(default=True)
    stripe_customer_id     = models.CharField(max_length=120, blank=True)
    stripe_subscription_id = models.CharField(max_length=120, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)
    trial_ends_at = models.DateTimeField(null=True, blank=True)
    auto_create_schema = True

    class Meta:
        app_label = 'tenants'

    def __str__(self):
        return f'{self.name} ({self.schema_name}) — {self.plan}'

    @property
    def seat_limit(self):
        return PLAN_LIMITS[self.plan]['seats']


class Domain(DomainMixin):
    class Meta:
        app_label = 'tenants'

    def __str__(self):
        return f'{self.domain} → {self.tenant.name}'