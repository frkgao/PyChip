from pychip import *

import pytest


def test_impl_err():
    with pytest.raises(TypeError):
        Module()

    with pytest.raises(TypeError):
        RawModule()

    with pytest.raises(TypeError):
        Bundle()

    with pytest.raises(TypeError):
        Interface()