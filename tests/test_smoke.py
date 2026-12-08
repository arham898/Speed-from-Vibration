import speed_demo


def test_package_imports():
    # If this runs, pytest can find the speed_demo package from the repo root.
    assert speed_demo is not None
