---
id: 8309faa9-c4f8-4e09-b679-0ba82113e6b7
---

# Setting Up Your Workspace

**A workspace is everything you need set up before the real work starts.**

## Before you start
<!-- bite: 43353e4f-867c-4ad4-891b-9d017df5709e -->

You need a computer (Windows, macOS or Linux) with an internet connection and about 2 GB of free space. You don't need to know how to program yet; every command is given in full. You should have read the four [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning]] lessons, so you know what we're building towards.

After this lesson you will be able to:

- install Python, make a project folder with its own virtual environment, and install the ML libraries into it;
- run a Python script from the terminal, and run code in a Jupyter notebook;
- explain what each piece is for: terminal, Python, pip, PyPI, virtual environment, notebook, kernel, GPU.

**What you'll have at the end:** a folder called `mama-put-ml` on your computer, with Python and the ML libraries installed inside it, and a script that prints "All good."

## What a workspace is
<!-- bite: eb68ffdf-beb3-4e9d-bb01-6cf0f805c2da -->

You know the five types of learning now. But before a computer can learn anything, it needs a place to work. So what does that place look like? For ML, that's four things:

1. **Python**, the programming language every ML library is written for.
2. **A project folder**, where all the Mama Put files will live.
3. **A virtual environment** inside that folder, holding the project's own copy of the libraries.
4. **An editor** to write code in, and **notebooks** to try things out.

This lesson sets up all four, one step at a time. It's the least exciting lesson in the subject, but get it right once and you'll never think about it again. Get it wrong and you'll be fighting "module not found" errors forever. So let's go slowly.

## Think of it like this
<!-- bite: 1a10274d-2b16-4507-8d43-40945d7f7ff0 -->

Before Mama Put cooks, she sets up her kitchen: the stove (Python), her own shelf (the project folder), and **her own set of pots** that nobody else uses (the virtual environment). If she shared pots with the soup seller next door, one day she'd find egusi in her jollof pot.

Programs are the same. Every project gets its own set of libraries, so installing something for one project can't break another.

**Where the picture stops working.** Real pots wear out. Libraries don't; but they do change between versions, so the project writes down exactly which versions it uses (a file called `requirements.txt`) so anyone can set up the same pots later.

## Terms used in setting up a workspace
<!-- bite: be8fe28e-6437-4c8f-887e-ce31a5f83b5a -->

You'll meet all of these in this lesson. Read them once now and come back when one appears.

1. **Terminal**: This is also called the **command line** or **shell**. It is a window where you type commands instead of clicking. On Windows it's called PowerShell, on macOS and Linux it's called Terminal.
2. **Package**: This is also called a **library**. It is code someone else wrote and shared, which you install and use, like NumPy or scikit-learn.
3. **pip**: This is the program that downloads and installs Python packages. Its name is a joke: "pip installs packages".
4. **PyPI**: The letters stand for Python Package Index. It is the free online store pip downloads packages from.
5. **Dependency**: This is a package your project needs in order to run. Mama Put's project depends on pandas, for example.
6. **Virtual environment**: This is also called a **venv**. It is a folder (we'll call ours `.venv`) holding a private copy of Python and the packages for one project.

## Terms used in setting up a workspace: scripts, notebooks and GPUs
<!-- bite: 17520cc9-9bbe-424a-bfeb-4030b0da48c2 -->

The rest of the terms are about running code, and about speed.

7. **Script**: This is also called a **module**. It is a file ending in `.py` that holds Python code you run from start to finish.
8. **Jupyter notebook**: This is a file ending in `.ipynb` where code is split into small boxes called **cells**, and each cell's result shows right under it.
9. **Kernel**: This is the Python program running behind a notebook. It remembers everything earlier cells created.
10. **GPU**: The letters stand for graphics processing unit. It is the chip that draws your screen, and it's also very fast at the maths deep learning needs.
11. **CUDA**: This is NVIDIA's software that lets programs use an NVIDIA GPU for maths. You only need it for deep learning, from section 08.

## Seeing how the pieces fit
<!-- bite: 804fbc03-9ee5-4f8f-88e2-1743c7eca054 -->

Here's the whole workspace in one picture. Python is installed once on your computer. Each project folder gets its own `.venv`, pip fills it from PyPI, and both notebooks and scripts run with the `.venv`'s Python.

![How the workspace fits together: your computer has Python 3.12 installed once; you make the mama-put-ml project folder; python -m venv .venv makes .venv inside it, this project's own Python and packages; pip install fills .venv from PyPI, the online shop of packages; and both the Jupyter notebook (try things, see plots) and the .py script (the finished version) run from .venv.](../../images/ml-workspace-layers.svg)

Keep this picture in mind. Almost every setup problem is one of these arrows pointing the wrong way: usually, a notebook or a script running with your computer's Python instead of the `.venv`'s.

## Step 1: open a terminal
<!-- bite: 4376f2c7-c5a8-4470-8c4d-e617be21cbdd -->

Every step below is typed in a terminal, so open one now.

- **Windows:** press the Windows key, type `PowerShell`, press Enter.
- **macOS:** press Cmd + Space, type `Terminal`, press Enter.
- **Linux:** press Ctrl + Alt + T, or find Terminal in your apps.

You'll see a line ending in `>` or `$`, waiting for you. That's the **prompt**. Type a command after it and press Enter to run it. Try this one, which prints the folder you're in:

```bash
pwd
```

**Done when:** you see a folder path printed, such as `/home/ada` or `C:\Users\Ada`.

## Step 2: install Python
<!-- bite: 24c565dc-febe-4dc5-ba9b-5dcf2440fae2 -->

Check whether you already have Python 3.12 or newer:

```bash
python3 --version
```

On Windows, type `python --version` instead. If it prints `Python 3.12.x` or a bigger number, skip to step 3. If it says "not found" or prints an older version, install it:

- **Windows:** download the installer from [python.org/downloads](https://www.python.org/downloads/). When it opens, **tick "Add python.exe to PATH"** at the bottom before clicking Install. Then close PowerShell and open a new one.
- **macOS:** download the installer from [python.org/downloads](https://www.python.org/downloads/) and run it.
- **Linux:** Python 3 is usually already there. If it's too old, use your package manager, for example `sudo apt install python3 python3-venv` on Ubuntu or `sudo dnf install python3` on Fedora.

**Done when:** `python3 --version` (or `python --version` on Windows) prints 3.12 or newer.

From here on, the commands say `python`. On macOS and Linux, if `python` isn't found, type `python3` instead.

## Step 3: make the project folder
<!-- bite: a638ca87-dbcf-425c-a2fa-3800685183e9 -->

Make a folder for the project and move into it:

```bash
mkdir mama-put-ml
cd mama-put-ml
```

`mkdir` means "make directory" (a directory is a folder). `cd` means "change directory": it moves the terminal into that folder, so everything you do next happens there.

**Done when:** `pwd` prints a path ending in `mama-put-ml`.

**Every time you come back** to the project, open a terminal and `cd` into this folder first. Most "file not found" errors in this subject come from running a command in the wrong folder.

## Step 4: make the virtual environment
<!-- bite: 9f3aa0cd-59d1-429a-9b12-dc98a61b9b91 -->

Remember Mama Put's own set of pots, the ones nobody else uses? This step makes them. Still inside `mama-put-ml`, make the project's own environment:

```bash
python -m venv .venv
```

Read it as: "Python, run your `venv` tool, and make an environment in a folder called `.venv`." The dot at the front makes it a hidden folder, so it stays out of your way.

Now **activate** it, which tells this terminal to use the `.venv`'s Python and pip instead of your computer's:

- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **macOS and Linux:** `source .venv/bin/activate`

On Windows, if you get an error about "running scripts is disabled", run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, answer `Y`, and try again.

**Done when:** your prompt starts with `(.venv)`. That label is how you always know the environment is on.

## Activating every time
<!-- bite: a3deedac-6d0f-428c-aeb1-c6f7b3a90606 -->

Activation only lasts while that terminal window is open. **Each time you open a new terminal for this project**, do both:

```bash
cd mama-put-ml
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
```

To switch it off, type `deactivate`. Remember this one: **no `(.venv)` in the prompt means you're not in the project's environment**, and anything you install goes to the wrong place.

## Step 5: list the libraries
<!-- bite: 392da5a6-46bc-49f5-8884-29ec60b31178 -->

Make a file called `requirements.txt` in the `mama-put-ml` folder, listing what the project needs. You can make it with any text editor (step 9 sets one up), or by running this:

```bash
python -c "open('requirements.txt','w').write('numpy\npandas\nmatplotlib\nscikit-learn\njupyterlab\nipykernel\n')"
```

It should hold these six lines:

```text
numpy
pandas
matplotlib
scikit-learn
jupyterlab
ipykernel
```

## Step 6: install them
<!-- bite: d5447fb8-3ecd-4e97-b3a2-6c61570d6c8d -->

The list is ready, so now pip can fetch everything on it. With `(.venv)` showing, run:

```bash
pip install -r requirements.txt
```

`-r` means "read the list from this file". pip downloads each package from PyPI, plus the packages *they* depend on, into `.venv`. It takes a few minutes the first time and prints a lot. The line that matters is the last one, starting `Successfully installed`.

**Done when:** you see `Successfully installed …` and no red `ERROR` lines.

## What you just installed
<!-- bite: 9613a7f0-3554-4dd2-a894-41dab526d0a1 -->

Each of the six packages has one job. [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|Lesson 09]] shows each one working, so this is just so the names mean something:

1. **numpy**: fast arrays of numbers; everything else is built on it.
2. **pandas**: tables of data, like a spreadsheet you control with code.
3. **matplotlib**: draws charts.
4. **scikit-learn**: the classic ML models (you import it as `sklearn`).
5. **jupyterlab**: the notebook app.
6. **ipykernel**: lets notebooks run with this `.venv`'s Python.

PyTorch, for deep learning, is big (about 1 GB), so we leave it until section 08, when you need it.

## Step 7: write a check script
<!-- bite: 9848c8d3-ea76-46dc-b894-b50191359d70 -->

Make a file called `check_setup.py` in `mama-put-ml` with this inside:

```python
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
```

## Step 8: run the check
<!-- bite: e85d62c0-05e7-4686-8a3f-e2e253f06bc5 -->

Now run the file you just made, from the terminal, with `(.venv)` on:

```bash
python check_setup.py
```

You should see five lines of version numbers (yours may be newer) and then `All good. The workspace is ready.`

**If you see `ModuleNotFoundError: No module named 'sklearn'`**, the script ran with the wrong Python. Check the prompt shows `(.venv)`, and run step 6 again.

## Step 9: an editor and your first notebook
<!-- bite: 8219bdb8-6149-4b40-964c-79c0504e3f92 -->

You can write code in any text editor, but **VS Code** is free and makes notebooks easy.

1. Install it from [code.visualstudio.com](https://code.visualstudio.com/).
2. Open it, click the Extensions icon on the left (four squares), and install **Python** and **Jupyter**, both by Microsoft.
3. Choose **File → Open Folder** and open `mama-put-ml`.
4. Make a folder called `notebooks`, and inside it a file called `explore.ipynb`.
5. At the top right of the notebook, click **Select Kernel**, then **Python Environments**, then the one with `.venv` in its name.
6. In the first cell type `1 + 1` and press Shift + Enter.

**Done when:** `2` appears under the cell.

If you'd rather not use VS Code, type `jupyter lab` in the terminal (with `(.venv)` on). It opens the notebook app in your web browser instead.

## Notebooks and scripts: why we use both
<!-- bite: d4f3d31d-9aa5-4b66-817d-72b50032814b -->

A notebook and a script both run Python, but they're for different jobs.

![A Jupyter notebook called explore.ipynb with three cells: cell 1 reads the CSV into df, cell 2 shows df.shape with the output (731, 7), and cell 3 shows the mean of plates_sold with the output 75.1. An arrow points to the kernel, the Python running behind the page, which remembers df and pd.](../../images/ml-notebook-kernel.svg)

The kernel remembers everything, so in cell 3 you can use `df` without loading the file again. That makes notebooks perfect for **exploring**: try a line, look at the result, try another.

## The notebook trap, and the rule
<!-- bite: 8420e7a6-c846-40e1-8f2d-b6dc262d32a3 -->

That same memory is the trap. If you run cell 3, then change cell 1, then run cell 3 again without re-running cell 1, the kernel is mixing old and new. A notebook can end up "working" in a way nobody can repeat. So the rule in this subject is:

1. **Explore in a notebook.**
2. **When something works, move it into a `.py` script**, which always runs top to bottom, the same way every time.

In the notebook menu, **Restart Kernel and Run All** runs every cell fresh from the top. Do it before trusting any result.

## Step 10: keep the folder tidy
<!-- bite: 1d82bdb8-e7bf-4578-8a8f-a6a16b0257d2 -->

Some things shouldn't be shared or saved in version control ([[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|lesson 09]] makes data you can regenerate any time, and `.venv` is big and different on every computer). Make a file called `.gitignore` in `mama-put-ml` with these lines:

```text
.venv/
data/
.ipynb_checkpoints/
__pycache__/
```

If you use git, this tells it to skip those folders. If you don't use git yet, it does no harm, and it'll be ready when you do.

## Your project so far
<!-- bite: 981f0f8f-b57a-49eb-8024-d804b854422f -->

```text
mama-put-ml/
├── .venv/               the project's own Python and packages (never edit by hand)
├── notebooks/
│   └── explore.ipynb    your scratch pad
├── .gitignore           what not to save in version control
├── check_setup.py       prints the versions, then "All good."
└── requirements.txt     the six packages the project needs
```

**Done when:** all of these are true.

1. A new terminal, `cd mama-put-ml`, activate, and the prompt shows `(.venv)`.
2. `python check_setup.py` ends with `All good. The workspace is ready.`
3. `explore.ipynb` runs `1 + 1` with the `.venv` kernel and shows `2`.

## About GPUs: you don't need one yet
<!-- bite: 0c91ea8c-564a-4f87-8386-297c8d7c1fa8 -->

You'll read online that ML needs a powerful GPU. For this subject, **it doesn't, until deep learning in section 08**, and even then small models train fine on an ordinary laptop's CPU, just slower.

When you do want a GPU:

1. **If your computer has an NVIDIA GPU**, PyTorch can use it through CUDA. The CUDA version must match what PyTorch was built for, which is the most common setup headache in ML. Never guess: use the exact install command from the [PyTorch "Get Started" page](https://pytorch.org/get-started/locally/), which asks about your computer and gives you the right one.
2. **If it doesn't**, Google Colab gives you a notebook with a free GPU in the browser, at [colab.research.google.com](https://colab.research.google.com/). Upload your notebook and data, and run.

You'll also see **conda** mentioned a lot. It's another way to make environments, popular in data science because it can also install non-Python things like CUDA. You don't need it: `venv` and pip do everything this subject needs.

## Common problems and their fixes
<!-- bite: 2a8f023a-3845-4f72-bb99-2d8cc72c78cb -->

1. **"python is not recognised" (Windows).** The installer's "Add to PATH" box wasn't ticked. Run the installer again, choose Modify, and tick it, or type `py` instead of `python`.
2. **"externally-managed-environment" when you `pip install` (Linux, macOS).** You're not in the `.venv`. Activate it first. Never force pip to install into your computer's own Python.
3. **`ModuleNotFoundError` in a notebook, but the script works.** The notebook is using the wrong kernel. Click the kernel name at the top right and pick the `.venv` one.
4. **It worked yesterday, not today.** You opened a new terminal and didn't activate. Look for `(.venv)`.

## Check your understanding
<!-- bite: 5796000c-057f-4ed7-a93d-6c70e109f18e -->

Try each one before you open the answer.

1. <!-- q: mcq id="04bf5819" -->
   Why does each project get its own virtual environment?

   - [ ] Because Python can only be installed once per folder
   - [x] So installing or upgrading a package for one project can't break another project
   - [ ] Because pip only works inside a virtual environment
   - [ ] To make the code run faster

   <details><summary>Answer</summary>

   Each project gets its own copy of its packages, at the versions it needs. Upgrading pandas for one project then can't break another that needs the old version.

   </details>

2. <!-- q: gap id="afa0d6e5" answers="pip;PyPI|pypi" -->
   Fill in the gaps. The program that installs Python packages is called ___, and it downloads them from an online store called ___.

   <details><summary>Answer</summary>

   pip, then PyPI (the Python Package Index).

   </details>

3. <!-- q: mcq id="9ed05eb9" -->
   Ada opens a new terminal, goes into her project folder and runs `python train.py`. It fails with `ModuleNotFoundError: No module named 'pandas'`, though it worked yesterday. What's the most likely cause?

   - [ ] pandas was uninstalled overnight
   - [x] She didn't activate the virtual environment in the new terminal
   - [ ] The file has a typo
   - [ ] Her computer needs a GPU

   <details><summary>Answer</summary>

   Activation only lasts for the terminal it was done in. In a new terminal, `python` is the computer's own Python, which doesn't have pandas. Activate the `.venv` and run it again; the prompt should show `(.venv)`.

   </details>

4. <!-- q: mcq id="0e50e57b" -->
   In a notebook, Tunde runs cell 1 (`price = 1500`), then cell 2 (`print(price * 2)`), which shows 3000. He edits cell 1 to `price = 2000` but doesn't run it, and runs cell 2 again. What does cell 2 show?

   - [x] 3000
   - [ ] 4000
   - [ ] An error, because `price` changed

   <details><summary>Answer</summary>

   3000. The kernel still remembers `price = 1500`, because the edited cell 1 was never run. This is why you restart the kernel and run all cells before trusting a result.

   </details>

5. <!-- q: open id="f77efaa2" -->
   Your project works on your laptop. A classmate wants to run it on theirs. What file lets them install the same packages, and what command do they run?

   <details><summary>Answer</summary>

   `requirements.txt`, which lists the packages the project needs. After making and activating their own virtual environment, they run `pip install -r requirements.txt`. (The `.venv` folder itself isn't shared: each computer makes its own.)

   </details>

## Before moving on
<!-- bite: 1b59f5de-10c6-4d9b-8b61-b5b066dab282 -->

Python is installed once; each project gets its own `.venv`, which you activate in every new terminal (look for `(.venv)`). pip installs packages from PyPI, listed in `requirements.txt`. Explore in notebooks, keep finished work in `.py` scripts, and restart and run all before trusting a notebook. You don't need a GPU until section 08.

**Next:** [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit|The ML Toolkit]]. The workspace is ready but empty. Next, you make Mama Put's two years of sales data and look at it with the libraries you just installed.

## Related
<!-- bite: 09ac8c35-8369-40c0-8ebe-b38247cbb55e -->

- [[machine-learning/02-python-and-data-tools/01-python-for-data/index|Python for Data]]: the Python you'll be typing
- [[devops/index|DevOps]]: environments and dependencies, from the operations side
- [[machine-learning/13-mlops/index|MLOps]]: where this workspace grows into a reproducible pipeline

## About this lesson
<!-- bite: d257b5f5-e2aa-49c1-b68d-a14e4d3d15cd -->

**Level:** Beginner. **Covers:** the terminal, installing Python, a project folder, virtual environments and activation, pip and `requirements.txt`, checking the install, VS Code and Jupyter, notebooks versus scripts, `.gitignore`, GPUs, CUDA, Colab and conda, and the common setup problems. **Position:** lesson 8 of section 01, and the first step of the Mama Put project that runs through the whole subject. **Source:** written for this subject; the commands follow the Python and VS Code documentation. **Lab:** `check_setup.py` and `requirements.txt` are in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/01-foundations-of-ml/08-setting-up-your-workspace/labs/python)); `python3 labs/run.py setting-up-your-workspace` runs it and checks this page still shows the same files. The run is still to do.
