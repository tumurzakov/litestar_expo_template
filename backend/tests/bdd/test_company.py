"""BDD tests for Company."""
from pathlib import Path
from pytest_bdd import scenarios

feature_dir = Path(__file__).parent / "features"
scenarios(feature_dir / "company.feature")

