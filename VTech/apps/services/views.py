from django.db.models import Q
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import DetailView, ListView

from apps.core.seo import SEOMixin
from .models import Service, ServiceCategory


@method_decorator(cache_page(900), name='dispatch')
class ServiceListView(ListView):
    model = Service
    template_name = 'services/service_list.html'
    context_object_name = 'services'
    paginate_by = 9

    def get_queryset(self):
        qs = Service.objects.filter(is_active=True).select_related('category').prefetch_related('features')

        category_slug = self.request.GET.get('category')
        if category_slug:
            qs = qs.filter(category__slug=category_slug)

        query = self.request.GET.get('q', '').strip()
        if query:
            qs = qs.filter(
                Q(title__icontains=query) |
                Q(short_description__icontains=query) |
                Q(description__icontains=query) |
                Q(category__name__icontains=query)
            )

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = ServiceCategory.objects.filter(is_active=True)
        ctx['current_category'] = self.request.GET.get('category', '')
        ctx['current_query'] = self.request.GET.get('q', '')
        return ctx


@method_decorator(cache_page(900), name='dispatch')
class ServiceDetailView(SEOMixin, DetailView):
    model = Service
    template_name = 'services/service_detail.html'
    context_object_name = 'service'

    def get_queryset(self):
        return Service.objects.filter(is_active=True).select_related('category').prefetch_related('features')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        service = self.get_object()
        ctx['related_services'] = Service.objects.filter(
            category=service.category, is_active=True
        ).exclude(id=service.id).select_related('category')[:3]
        return ctx
