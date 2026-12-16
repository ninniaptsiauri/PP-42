from enum import Enum

class SortField(str, Enum):
    ID = 'id'
    NAME = 'name'
    EMAIL = 'email'


class SortOrder(str, Enum):
    ASC = 'asc'
    DESC = 'desc'