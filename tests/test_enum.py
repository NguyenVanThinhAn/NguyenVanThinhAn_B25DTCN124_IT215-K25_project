import sys
from enum import Enum
class Role(str, Enum):
    ADMIN = 'ADMIN'
print(sys.version)
print(repr(str(Role.ADMIN)))
print(repr(Role.ADMIN.value))
