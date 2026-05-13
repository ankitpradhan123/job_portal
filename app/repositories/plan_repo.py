from app.models import Plan


class PlanRepository:

    def list_active(self):
        return Plan.objects.filter(is_active=True).order_by('price')

    def get_by_slug(self, slug):
        return Plan.objects.get(slug=slug, is_active=True)
