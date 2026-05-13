from abc import ABC, abstractmethod


class BaseScraperStrategy(ABC):

    @abstractmethod
    def get_source_name(self):
        ...

    @abstractmethod
    def fetch(self, query, params=None):
        ...

    @abstractmethod
    def normalise(self, raw_data):
        ...
