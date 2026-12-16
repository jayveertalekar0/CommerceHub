from enum import Enum

class UserRoles(str, Enum):
    CUSTOMER = "CUSTOMER"
    SELLER = "SELLER"
    ADMIN = 'ADMIN'
