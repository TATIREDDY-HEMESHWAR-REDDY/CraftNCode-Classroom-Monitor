import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import matplotlib

matplotlib.use("Agg")  # no display needed for the chart tests
