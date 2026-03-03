import sys
from importlib import import_module

class DummyDistribution:
    def __init__(self, name):
        self.project_name = name
        self.version = "0.0.0"

class WorkingSet:
    def __init__(self):
        pass
    
    def find(self, spec):
        return DummyDistribution(spec.name)
    
    def __iter__(self):
        return iter([])

def require(*specs, **kwargs):
    pass

sys.modules['pkg_resources'] = type(sys)('pkg_resources')
sys.modules['pkg_resources'].Distribution = DummyDistribution
sys.modules['pkg_resources'].WorkingSet = WorkingSet
sys.modules['pkg_resources'].require = require
