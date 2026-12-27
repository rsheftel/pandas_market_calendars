import pickle
from abc import ABCMeta, abstractmethod
from datetime import time
from pprint import pformat

import pytest

from pandas_market_calendars.class_registry import ProtectedDict, RegisteryMeta


def test_inheritance():
    class Base:
        regular_market_times = {
            "market_open": {None: time(0)},
            "market_close": {None: time(23)},
        }
        open_close_map = {}

        @classmethod
        def _prepare_regular_market_times(cls):
            return

        def __init__(self, arg0, kw0=None):
            self.arg0 = arg0
            self.kw0 = kw0
            super().__init__()

        def special_opens(self):
            return []

        special_closes = special_closes_adhoc = special_opens_adhoc = special_opens

    class Class1(Base, metaclass=RegisteryMeta):
        def __init__(self, arg0, arg1, kw1=None, **kwargs):
            self.arg1 = arg1
            self.kw1 = kw1
            super().__init__(arg0, **kwargs)

    factory1 = Class1.factory

    class Class2(Base, metaclass=RegisteryMeta):
        aliases = ["class 2"]

        def __init__(self, arg0, arg2, kw2=None, **kwargs):
            self.arg2 = arg2
            self.kw2 = kw2
            super().__init__(arg0, **kwargs)

    factory2 = Class2.factory

    class Class1a(Class1):
        aliases = ["class 1a"]

        def __init__(self, arg0, arg1, arg1a, kw1a=None, **kwargs):
            self.arg1a = arg1a
            self.kw1a = kw1a
            super().__init__(arg0, arg1, **kwargs)

    class Class1b(Class1):
        def __init__(self, arg0, arg1, arg1b, kw1b=None, **kwargs):
            self.arg1b = arg1b
            self.kw1b = kw1b
            super().__init__(arg0, arg1, **kwargs)

    class Class12a(Class1, Class2):
        aliases = ["class 12a"]

        def __init__(self, arg0, arg1, arg2, arg12a, kw12a=None, **kwargs):
            self.arg12a = arg12a
            self.kw12a = kw12a
            super().__init__(arg0=arg0, arg1=arg1, arg2=arg2, **kwargs)

    assert set(Class1._regmeta_class_registry.keys()) == {
        "Class1",
        "class 1a",
        "Class1b",
        "class 12a",
    }
    assert set(Class2._regmeta_class_registry.keys()) == {"class 2", "class 12a"}

    o = factory1("Class1", "0", "1", kw0="k0", kw1="k1")
    assert (o.arg0, o.arg1, o.kw0, o.kw1) == ("0", "1", "k0", "k1")
    assert Class1 == o.__class__

    o = factory1("class 1a", "0", "1", "a", kw0="k0", kw1="k1", kw1a="k1a")
    assert (o.arg0, o.arg1, o.arg1a, o.kw0, o.kw1, o.kw1a) == (
        "0",
        "1",
        "a",
        "k0",
        "k1",
        "k1a",
    )
    assert Class1a == o.__class__

    o = factory1("Class1b", "0", "1", "b", kw0="k0", kw1="k1", kw1b="k1b")
    assert (o.arg0, o.arg1, o.arg1b, o.kw0, o.kw1, o.kw1b) == (
        "0",
        "1",
        "b",
        "k0",
        "k1",
        "k1b",
    )
    assert Class1b == o.__class__

    o = factory1("class 12a", "0", "1", "2", "a", kw0="k0", kw1="k1", kw2="k2", kw12a="k12a")
    assert (o.arg0, o.arg1, o.arg2, o.arg12a, o.kw0, o.kw1, o.kw2, o.kw12a) == (
        "0",
        "1",
        "2",
        "a",
        "k0",
        "k1",
        "k2",
        "k12a",
    )
    assert Class12a == o.__class__

    o = factory2("class 2", "0", "2", kw0="k0", kw2="k2")
    assert (o.arg0, o.arg2, o.kw0, o.kw2) == ("0", "2", "k0", "k2")
    assert Class2 == o.__class__


def test_metamixing():
    BaseMeta = type("BaseMeta", (ABCMeta, RegisteryMeta), {})

    class Base(metaclass=BaseMeta):
        regular_market_times = {
            "market_open": {None: time(0)},
            "market_close": {None: time(23)},
        }
        open_close_map = {}

        @classmethod
        def _prepare_regular_market_times(cls):
            return

        def special_opens(self):
            return []

        special_closes = special_closes_adhoc = special_opens_adhoc = special_opens

        @abstractmethod
        def test(self):
            pass

    class Class1(Base):
        aliases = ["c1", "c 1"]

        def test(self):
            return 123

    try:
        Base()
    except TypeError:
        pass
    else:
        raise RuntimeError("Abstract class is instantiated")

    o1 = Base.factory("c1")
    o2 = Base.factory("c 1")
    assert o1.test() == 123
    assert o1.test() == o2.test()

    with pytest.raises(RuntimeError):
        Base.factory("error")  # doesn't exist

    class Class2(Base):  # no aliases
        def test(self):
            return "test"

    assert Base.factory("Class2").test() == "test"


def test_protected_dict():
    dct = ProtectedDict({"a": 1, "b": 2})

    with pytest.raises(TypeError):
        dct["a"] = 2

    with pytest.raises(TypeError):
        del dct["b"]

    del dct._INIT_RAN_NORMALLY
    del dct["b"]

    dct = ProtectedDict({"a": 1, "b": 2})

    s = "ProtectedDict(\n" + pformat(dict(dct), sort_dicts=False) + "\n)"
    assert str(dct) == s


def test_protected_dict_blocks_all_mutations():
    dct = ProtectedDict({"a": 1, "b": 2})

    # update (mapping, kwargs, and empty call)
    with pytest.raises(TypeError):
        dct.update({"c": 3})
    with pytest.raises(TypeError):
        dct.update(c=3)
    with pytest.raises(TypeError):
        dct.update()

    # setdefault (existing and missing keys)
    with pytest.raises(TypeError):
        dct.setdefault("a", 99)
    with pytest.raises(TypeError):
        dct.setdefault("c", 3)

    # pop (existing key and missing key with default)
    with pytest.raises(TypeError):
        dct.pop("a")
    with pytest.raises(TypeError):
        dct.pop("missing", None)

    # popitem (non-empty and empty ProtectedDict)
    with pytest.raises(TypeError):
        dct.popitem()
    with pytest.raises(TypeError):
        ProtectedDict().popitem()

    # clear (non-empty and empty ProtectedDict)
    with pytest.raises(TypeError):
        dct.clear()
    with pytest.raises(TypeError):
        ProtectedDict().clear()

    # in-place union |=
    with pytest.raises(TypeError):
        dct |= {"c": 3}
    with pytest.raises(TypeError):
        dct |= [("c", 3)]

    assert dict(dct) == {"a": 1, "b": 2}

    # non-mutating union and copy still work, and copy stays protected
    assert (dct | {"c": 3}) == {"a": 1, "b": 2, "c": 3}
    assert dict(dct) == {"a": 1, "b": 2}

    copied = dct.copy()
    assert isinstance(copied, ProtectedDict)
    with pytest.raises(TypeError):
        copied.update({"c": 3})

    # pickle round-trip preserves protection across protocols
    for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
        restored = pickle.loads(pickle.dumps(dct, protocol=protocol))
        assert isinstance(restored, ProtectedDict)
        assert dict(restored) == {"a": 1, "b": 2}
        with pytest.raises(TypeError):
            restored.update({"c": 3})
        with pytest.raises(TypeError):
            restored.pop("a")
        with pytest.raises(TypeError):
            restored.popitem()
        with pytest.raises(TypeError):
            restored.clear()
        with pytest.raises(TypeError):
            restored.setdefault("c", 3)
        with pytest.raises(TypeError):
            restored |= {"c": 3}


# if __name__ == '__main__':
#
#     for ref, obj in locals().copy().items():
#         if ref.startswith("test_"):
#             print("running: ", ref)
#             obj()
