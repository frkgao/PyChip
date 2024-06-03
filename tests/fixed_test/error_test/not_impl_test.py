from pychip import *

import pytest


def test_impl_err():
    with pytest.raises(NotImplementedError):
        Module()

    with pytest.raises(NotImplementedError):
        RawModule()

    with pytest.raises(NotImplementedError):
        Bundle()

    with pytest.raises(NotImplementedError):
        Interface()