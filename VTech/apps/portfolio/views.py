from django.db.models import Q
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import DetailView, ListView

from apps.core.seo import SEOMixin
from .models import Project, Technology


@method_decorator(cache_page(900), name='dispatch')
class PortfolioListView(ListView):
    model = Project
    template_name = 'portfolio/portfolio_list.html'
    context_object_name = 'projects'
    paginate_by = 9

    def get_queryset(self):
        qs = Project.objects.filter(is_active=True).prefetch_related('technologies')

        tech_slug = self.request.GET.get('technology')
        if tech_slug:
            qs = qs.filter(technologies__slug=tech_slug)

        query = self.request.GET.get('q', '').strip()
        if query:
            qs = qs.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(client__icontains=query) |
                Q(technologies__name__icontains=query)
            ).distinct()

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['technologies'] = Technology.objects.filter(is_active=True)
        ctx['current_tech'] = self.request.GET.get('technology', '')
        ctx['current_query'] = self.request.GET.get('q', '')
        return ctx


@method_decorator(cache_page(900), name='dispatch')
class PortfolioDetailView(SEOMixin, DetailView):
    model = Project
    template_name = 'portfolio/portfolio_detail.html'
    context_object_name = 'project'

    def get_queryset(self):
        return Project.objects.filter(is_active=True).prefetch_related('technologies', 'gallery')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        project = self.get_object()
        ctx['related_projects'] = (
            Project.objects.filter(is_active=True)
            .exclude(id=project.id)
            .prefetch_related('technologies')[:3]
        )
        ctx['gallery'] = project.gallery.all()
        return ctx
