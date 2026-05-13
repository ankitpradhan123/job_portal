from app.repositories.job_repo import JobRepository


class JobSearchService:

    def __init__(self):
        self.repo = JobRepository()

    def search(self, query, filters):
        return self.repo.search(query, filters)

    def get_detail(self, job_id):
        return self.repo.get_by_id(job_id)

    def get_trending(self, limit=20):
        return self.repo.get_recent(limit)

    def suggest(self, q, limit=10):
        if not q or len(q) < 2:
            return []
        return self.repo.suggest_titles(q, limit)
