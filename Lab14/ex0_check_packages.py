# Exercise 0: check if SciPy, statsmodels and matplotlib are installed.
# AI-generated with the prompt "Write Python code that checks if the SciPy,
# statsmodels, matplotlib packages are installed".
# Fix: the AI used the name "SciPy", but Python import names are lowercase ("scipy"),
# so it wrongly reported SciPy as missing. I changed the names to lowercase.
import importlib.util

for package in ["scipy", "statsmodels", "matplotlib"]:
    if importlib.util.find_spec(package) is None:
        print(package + ": NOT installed  (run: pip install " + package + ")")
    else:
        print(package + ": installed")
