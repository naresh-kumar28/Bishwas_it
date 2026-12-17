from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.categories.models import Category
from apps.store.models import Product


class StaticViewSitemap(Sitemap):
    changefreq = 'weekly'
    protocol = 'https'

    def items(self):
        return [
            ('home', 1.0, 'daily'),
            ('shop', 0.9, 'daily'),
            ('categories', 0.8, 'weekly'),
            ('services', 0.9, 'weekly'),
            ('about', 0.6, 'monthly'),
            ('contact', 0.7, 'monthly'),
            ('privacy_policy', 0.3, 'yearly'),
            ('terms', 0.3, 'yearly'),
            ('refund_policy', 0.3, 'yearly'),
        ]

    def location(self, item):
        return reverse(item[0])

    def priority(self, item):
        return item[1]

    def changefreq(self, item):
        return item[2]


class CategorySitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.7
    protocol = 'https'

    def items(self):
        return Category.objects.filter(is_active=True).order_by('name')

    def lastmod(self, obj):
        return obj.updated_at


class ProductSitemap(Sitemap):
    changefreq = 'daily'
    priority = 0.8
    protocol = 'https'

    def items(self):
        return Product.objects.filter(is_active=True).exclude(slug='').order_by('-updated_at')

    def lastmod(self, obj):
        return obj.updated_at
