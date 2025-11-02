"""Tests for haystack_protocol main module."""


def test_main_exists():
    """Test that main function exists."""
    from haystack_protocol import main as main_module
    
    assert hasattr(main_module, "main")
    assert callable(main_module.main)

