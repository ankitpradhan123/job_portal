from django.conf import settings

from app.strategies.jsearch import JSearchStrategy


class ScraperFactory:
    """Builds a scraper strategy instance for a given source identifier.

    Adding a new source = add a new strategy class + register it here.
    """

    @staticmethod
    def create(source_type, **kwargs):
        if source_type == 'jsearch':
            return JSearchStrategy(api_key=kwargs.get('api_key') or settings.JSEARCH_API_KEY)
        raise ValueError(f'Unknown scraper source: {source_type}')
