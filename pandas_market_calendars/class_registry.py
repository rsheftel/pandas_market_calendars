import inspect
from pprint import pformat
from typing import Any, cast


def _regmeta_instance_factory(cls: Any, name: str, *args: Any, **kwargs: Any) -> Any:
    """
    :param cls(RegisteryMeta): registration meta class
    :param name(str): name of class that needs to be instantiated
    :param args(Optional(tuple)): instance positional arguments
    :param kwargs(Optional(dict)): instance named arguments
    :return: class instance
    """
    try:
        class_ = cls._regmeta_class_registry[name]
    except KeyError:
        raise RuntimeError(f"Class {name} is not one of the registered classes: {cls._regmeta_class_registry.keys()}")
    return class_(*args, **kwargs)


def _regmeta_register_class(cls: Any, regcls: Any, name: str) -> None:
    """
    :param cls(RegisteryMeta): registration base class
    :param regcls(class): class to be registered
    :param name(str): name of the class to be registered
    """
    if hasattr(regcls, "aliases"):
        if regcls.aliases:
            for alias in regcls.aliases:
                cls._regmeta_class_registry[alias] = regcls
        else:
            cls._regmeta_class_registry[name] = regcls
    else:
        cls._regmeta_class_registry[name] = regcls


class RegisteryMeta(type):
    """
    Metaclass used to register all classes inheriting from RegisteryMeta
    """

    def __new__(mcs: Any, name: str, bases: Any, attr: Any) -> Any:
        cls = super().__new__(mcs, name, bases, attr)
        if not hasattr(cls, "_regmeta_class_registry"):
            # Metaclass dynamically adds class registry and factory method
            cls_any = cast(Any, cls)
            cls_any._regmeta_class_registry = {}
            cls_any.factory = classmethod(_regmeta_instance_factory)

        return cls

    def __init__(cls, name: str, bases: Any, attr: Any) -> None:
        if not inspect.isabstract(cls):
            _regmeta_register_class(cls, cls, name)
            for b in bases:
                if hasattr(b, "_regmeta_class_registry"):
                    _regmeta_register_class(b, cls, name)

        super().__init__(name, bases, attr)

        cls.regular_market_times = ProtectedDict(cls.regular_market_times)
        cls.open_close_map = ProtectedDict(cls.open_close_map)

        cls.special_market_open = cls.special_opens
        cls.special_market_open_adhoc = cls.special_opens_adhoc

        cls.special_market_close = cls.special_closes
        cls.special_market_close_adhoc = cls.special_closes_adhoc


class ProtectedDict(dict):
    _SET_ERROR = (
        "You cannot set a value directly, you can change regular_market_times "
        "using .change_time, .add_time or .remove_time."
    )
    _DEL_ERROR = (
        "You cannot delete an item directly. You can change regular_market_times "
        "using .change_time, .add_time or .remove_time"
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # __init__ is bypassed when unpickling, which causes __setitem__ to fail
        # without the _INIT_RAN_NORMALLY flag
        self._INIT_RAN_NORMALLY = True

    def _set(self, key: str, value: Any) -> None:
        return super().__setitem__(key, value)

    def _del(self, key: str) -> None:
        return super().__delitem__(key)

    def __setitem__(self, key: Any, value: Any) -> None:
        if not hasattr(self, "_INIT_RAN_NORMALLY"):
            return self._set(key, value)

        raise TypeError(self._SET_ERROR)

    def __delitem__(self, key: Any) -> None:
        if not hasattr(self, "_INIT_RAN_NORMALLY"):
            return self._del(key)

        raise TypeError(self._DEL_ERROR)

    def clear(self) -> None:
        if not hasattr(self, "_INIT_RAN_NORMALLY"):
            return super().clear()

        raise TypeError(self._DEL_ERROR)

    def pop(self, *args: Any) -> Any:
        if not hasattr(self, "_INIT_RAN_NORMALLY"):
            return super().pop(*args)

        raise TypeError(self._DEL_ERROR)

    def popitem(self) -> tuple[Any, Any]:
        if not hasattr(self, "_INIT_RAN_NORMALLY"):
            return super().popitem()

        raise TypeError(self._DEL_ERROR)

    def setdefault(self, key: Any, default: Any = None) -> Any:
        if not hasattr(self, "_INIT_RAN_NORMALLY"):
            return super().setdefault(key, default)

        raise TypeError(self._SET_ERROR)

    def update(self, *args: Any, **kwargs: Any) -> None:
        if not hasattr(self, "_INIT_RAN_NORMALLY"):
            return super().update(*args, **kwargs)

        raise TypeError(self._SET_ERROR)

    def __ior__(self, other: Any) -> "ProtectedDict":
        if not hasattr(self, "_INIT_RAN_NORMALLY"):
            return super().__ior__(other)

        raise TypeError(self._SET_ERROR)

    def __repr__(self) -> str:
        return self.__class__.__name__ + "(" + super().__repr__() + ")"

    def __str__(self) -> str:
        try:
            formatted = pformat(dict(self), sort_dicts=False)  # sort_dicts apparently not available < python3.8
        except TypeError:
            formatted = pformat(dict(self))

        return self.__class__.__name__ + "(\n" + formatted + "\n)"

    def copy(self) -> "ProtectedDict":
        return self.__class__(super().copy())
