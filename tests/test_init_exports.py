import importlib


def test_init_has_version() -> None:
    if 'jsonsmith':
        mod = importlib.import_module('jsonsmith')
        assert hasattr(mod, '__version__')
