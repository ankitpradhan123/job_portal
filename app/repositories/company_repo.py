from django.db.models import Count, Q

from app.models import Company


class CompanyRepository:

    def get_or_create_by_name(self, name, domain=''):
        company = Company.objects.filter(name__iexact=name).first()
        if company:
            return company, False
        return Company.objects.get_or_create(name=name, defaults={'domain': domain})

    def get_with_job_count(self):
        return Company.objects.annotate(
            job_count=Count('jobs', filter=Q(jobs__is_active=True))
        ).order_by('name')

    def get_by_id(self, company_id):
        return Company.objects.get(id=company_id)

    def search_by_name(self, q):
        return Company.objects.filter(name__icontains=q)

    def total(self):
        return Company.objects.count()
