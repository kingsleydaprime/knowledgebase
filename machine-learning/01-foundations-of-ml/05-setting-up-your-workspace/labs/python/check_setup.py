"""Check the workspace: every library imports, and prints its version."""
import sys

import matplotlib
import numpy
import pandas
import sklearn

print("Python      ", sys.version.split()[0])
print("NumPy       ", numpy.__version__)
print("pandas      ", pandas.__version__)
print("Matplotlib  ", matplotlib.__version__)
print("scikit-learn", sklearn.__version__)
print("All good. The workspace is ready.")
