import os

from sample_app.__main__ import greeting


def test_greeting_comes_from_the_environment():
    assert greeting() == os.environ.get("SAMPLE_GREETING", "hello")


def test_values_with_spaces_reach_the_tests_in_ci():
    if os.environ.get("GITHUB_ACTIONS"):
        assert os.environ["SAMPLE_GREETING"] == "hello from CI"
