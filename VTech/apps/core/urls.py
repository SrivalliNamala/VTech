from django.urls import path

from .views import (
    HomeView, AboutView, ServicesView, PortfolioView,
    BlogView, CareersView, FAQView, NewsletterSignupView,
)

app_name = 'core'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('services/', ServicesView.as_view(), name='services_old'),
    path('portfolio/', PortfolioView.as_view(), name='portfolio_old'),
    path('blog/', BlogView.as_view(), name='blog_old'),
    path('blog/<slug:slug>/', BlogView.as_view(), name='blog_detail_old'),
    path('careers/', CareersView.as_view(), name='careers'),
    path('faq/', FAQView.as_view(), name='faq'),
    path('newsletter/', NewsletterSignupView.as_view(), name='newsletter'),
]
