class SEOMixin:
    seo_title_field = 'seo_title'
    seo_description_field = 'seo_description'
    seo_image_field = None

    def get_seo_title(self):
        obj = self.get_seo_object()
        if obj:
            return getattr(obj, self.seo_title_field, '') or str(obj)
        return ''

    def get_seo_description(self):
        obj = self.get_seo_object()
        if obj:
            return getattr(obj, self.seo_description_field, '') or ''
        return ''

    def get_seo_image(self):
        obj = self.get_seo_object()
        if obj and self.seo_image_field:
            field = getattr(obj, self.seo_image_field, None)
            if field:
                try:
                    return field.url
                except Exception:
                    pass
        return ''

    def get_seo_object(self):
        if hasattr(self, 'object'):
            return self.object
        return None

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        seo_title = self.get_seo_title()
        seo_desc = self.get_seo_description()
        seo_image = self.get_seo_image()
        if seo_title:
            ctx['meta_title'] = seo_title
        if seo_desc:
            ctx['meta_description'] = seo_desc
        if seo_image:
            ctx['meta_image'] = seo_image
        return ctx
