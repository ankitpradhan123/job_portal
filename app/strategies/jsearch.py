import hashlib

import requests

from .base import BaseScraperStrategy


class JSearchStrategy(BaseScraperStrategy):
    BASE_URL = 'https://jsearch.p.rapidapi.com'

    def __init__(self, api_key):
        self.api_key = api_key

    def get_source_name(self):
        return 'jsearch'

    def fetch(self, query, params=None):
        headers = {
            'x-rapidapi-key': self.api_key,
            'x-rapidapi-host': 'jsearch.p.rapidapi.com',
        }
        params = params or {}
        params.setdefault('query', query)
        params.setdefault('country', 'in')
        params.setdefault('num_pages', 5)
        response = requests.get(f'{self.BASE_URL}/search', headers=headers, params=params, timeout=30)
        response.raise_for_status()
        return response.json().get('data', [])

    def normalise(self, raw_data):
        results = []
        for item in raw_data:
            title = (item.get('job_title') or '').strip()
            company_name = (item.get('employer_name') or '').strip()
            city = (item.get('job_city') or item.get('job_country') or '').strip()
            if not title or not company_name:
                continue

            source_hash = hashlib.sha256(
                f'{title.lower()}|{company_name.lower()}|{city.lower()}'.encode('utf-8')
            ).hexdigest()

            results.append({
                'title': title,
                'company_name': company_name,
                'description': item.get('job_description', '') or '',
                'location': city,
                'location_type': 'remote' if item.get('job_is_remote') else 'onsite',
                'employment_type': self._map_employment_type(item.get('job_employment_type', '')),
                'source_url': item.get('job_apply_link', '') or '',
                'source_platform': 'jsearch',
                'source_hash': source_hash,
                'posted_at': item.get('job_posted_at_datetime_utc'),
                'salary_min': item.get('job_min_salary'),
                'salary_max': item.get('job_max_salary'),
                'salary_currency': item.get('job_salary_currency') or 'INR',
            })
        return results

    @staticmethod
    def _map_employment_type(value):
        return {
            'FULLTIME': 'full_time',
            'PARTTIME': 'part_time',
            'CONTRACTOR': 'contract',
            'INTERN': 'internship',
        }.get(value, 'full_time')
