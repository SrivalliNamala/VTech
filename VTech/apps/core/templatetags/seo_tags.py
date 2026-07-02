from django import template
from django.conf import settings
from django.utils.safestring import mark_safe

from ..models import SiteSetting

register = template.Library()


@register.simple_tag(takes_context=True)
def canonical_url(context):
    request = context.get('request')
    if request:
        url = request.build_absolute_uri(request.path)
        return mark_safe(f'<link rel="canonical" href="{url}">')
    return ''


@register.simple_tag(takes_context=True)
def social_meta_tags(context):
    request = context.get('request')
    if not request:
        return ''
    site = SiteSetting.objects.first()
    site_name = site.site_name if site else 'VTech'
    default_description = site.description if site else ''
    default_image = ''
    if site and site.logo:
        default_image = request.build_absolute_uri(site.logo.url)
    current_url = request.build_absolute_uri(request.path)
    title = context.get('meta_title') or context.get('title', '')
    if not title or title == 'VTech - Software Solutions':
        title = site_name
    description = context.get('meta_description') or default_description
    description = description[:160] if description else ''
    image = context.get('meta_image') or default_image
    og_type = 'article' if context.get('is_article') else 'website'
    tags = []
    tags.append(f'<meta property="og:site_name" content="{site_name}">')
    tags.append(f'<meta property="og:title" content="{title}">')
    tags.append(f'<meta property="og:description" content="{description}">')
    tags.append(f'<meta property="og:url" content="{current_url}">')
    tags.append(f'<meta property="og:type" content="{og_type}">')
    if image:
        tags.append(f'<meta property="og:image" content="{image}">')
    tags.append(f'<meta name="twitter:card" content="summary_large_image">')
    tags.append(f'<meta name="twitter:title" content="{title}">')
    tags.append(f'<meta name="twitter:description" content="{description}">')
    if image:
        tags.append(f'<meta name="twitter:image" content="{image}">')
    return mark_safe('\n    '.join(tags))


@register.simple_tag(takes_context=True)
def json_ld_organization(context):
    request = context.get('request')
    site = SiteSetting.objects.first()
    if not site:
        return ''
    url = request.build_absolute_uri('/') if request else '/'
    data = {
        '@context': 'https://schema.org',
        '@type': 'Organization',
        'name': site.site_name,
        'url': url,
        'description': site.description or '',
        'contactPoint': {
            '@type': 'ContactPoint',
            'telephone': site.phone or '',
            'email': site.email or '',
            'contactType': 'customer service',
        },
        'sameAs': [
            s for s in [
                site.facebook_url,
                site.twitter_url,
                site.linkedin_url,
                site.instagram_url,
                site.youtube_url,
            ] if s
        ],
    }
    if site.logo:
        logo_url = request.build_absolute_uri(site.logo.url) if request else site.logo.url
        data['logo'] = logo_url
    import json
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, indent=2)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_breadcrumb(context, *items):
    if not items:
        return ''
    request = context.get('request')
    if not request:
        return ''
    base_url = f"{request.scheme}://{request.get_host()}"
    item_list = []
    for i, item in enumerate(items):
        if isinstance(item, (list, tuple)) and len(item) == 2:
            name, path = item
        else:
            name = str(item)
            path = '/'
        full_url = f"{base_url}{path}" if not path.startswith('http') else path
        item_list.append({
            '@type': 'ListItem',
            'position': i + 1,
            'name': name,
            'item': full_url,
        })
    data = {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': item_list,
    }
    import json
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, indent=2)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_article(context):
    post = context.get('object')
    request = context.get('request')
    if not post or not request:
        return ''
    data = {
        '@context': 'https://schema.org',
        '@type': 'Article',
        'headline': post.title,
        'description': post.excerpt or post.content[:200] if post.content else '',
        'author': {
            '@type': 'Person',
            'name': str(post.author) if post.author else 'VTech',
        },
        'datePublished': post.published_at.isoformat() if post.published_at else post.created_at.isoformat(),
        'dateModified': post.updated_at.isoformat(),
        'mainEntityOfPage': {
            '@type': 'WebPage',
            '@id': request.build_absolute_uri(),
        },
    }
    if post.featured_image:
        data['image'] = request.build_absolute_uri(post.featured_image.url)
    import json
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, indent=2)}</script>')


@register.simple_tag(takes_context=True)
def json_ld_webpage(context):
    request = context.get('request')
    site = SiteSetting.objects.first()
    if not request or not site:
        return ''
    description = context.get('meta_description') or site.description or ''
    data = {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        'name': context.get('meta_title') or site.site_name,
        'description': description[:200] if description else '',
        'url': request.build_absolute_uri(),
    }
    import json
    return mark_safe(f'<script type="application/ld+json">{json.dumps(data, indent=2)}</script>')


@register.simple_tag
def google_analytics():
    ga_id = getattr(settings, 'GOOGLE_ANALYTICS_ID', '')
    if not ga_id:
        return ''
    return mark_safe(f'''
<script async src="https://www.googletagmanager.com/gtag/js?id={ga_id}"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){{dataLayer.push(arguments);}}
gtag('js', new Date());
gtag('config', '{ga_id}');
</script>''')


@register.simple_tag
def google_search_console():
    code = getattr(settings, 'GOOGLE_SEARCH_CONSOLE_CODE', '')
    if not code:
        return ''
    return mark_safe(f'<meta name="google-site-verification" content="{code}">')
