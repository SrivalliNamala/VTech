from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import ListView

from .models import Testimonial


@method_decorator(cache_page(900), name='dispatch')
class TestimonialListView(ListView):
    model = Testimonial
    template_name = 'testimonials/testimonial_list.html'
    context_object_name = 'testimonials'
    paginate_by = 12

    def get_queryset(self):
        return Testimonial.objects.filter(is_approved=True)
