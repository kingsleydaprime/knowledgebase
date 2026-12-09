"""Set-up pictures for lesson 01 of each game-development build subject: what gets installed, in order.

    python3 scripts/diagrams/gamedev_setup.py      (from the vault root)

No numbers to assert: each picture is the order of the install steps its lesson teaches.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import flowchart  # noqa: E402

OUT = os.path.join('game-development', 'images')

SETUPS = {
    'pygame': ([('Python 3.10+ (python.org, Homebrew or your distro)', 'fixed'),
                ('a project folder + a virtual environment (.venv)', 'data'),
                ('pip install pygame-ce', 'prog'),
                ('check: python -m pygame.examples.aliens', 'prog'),
                ('VS Code + the Python extension, using .venv', 'fixed')],
               'Setting up for Pygame: Python, a virtual environment, pygame-ce, a check that it runs, and an editor'),
    'raylib': ([('a C compiler (gcc, clang or the raylib installer)', 'fixed'),
                ('raylib: a package, Homebrew, the installer, or built from source', 'prog'),
                ('pkg-config finds it', 'data'),
                ('check: compile version.c and print RAYLIB_VERSION', 'prog'),
                ('VS Code + the C/C++ extension, and a Makefile', 'fixed')],
               'Setting up for raylib: a C compiler, raylib itself, pkg-config, a check program, and an editor'),
    'godot': ([('download Godot 4 (standard build)', 'fixed'),
               ('Project Manager: a new project, Compatibility renderer', 'data'),
               ('Project Settings: 640 × 352, stretch canvas_items', 'prog'),
               ('export templates, for shipping later', 'fixed'),
               ('check: F5 runs an empty scene', 'prog')],
              'Setting up Godot: download it, make a project, set the window size, get export templates, and run once'),
    'unity': ([('Unity Hub, and a Unity account', 'fixed'),
               ('Unity 6 LTS editor + Web and desktop build modules', 'fixed'),
               ('a code editor: Visual Studio, VS Code or Rider', 'fixed'),
               ('Hub: new project from the Universal 2D template', 'data'),
               ('check: Play runs the empty scene', 'prog')],
              'Setting up Unity: the Hub and an account, the editor with build modules, a code editor, a 2D project, and Play once'),
    'unreal': ([('an Epic Games account', 'fixed'),
                ('Unreal Engine 5 (Epic Games Launcher, or the Linux download)', 'fixed'),
                ('a C++ toolchain: Visual Studio 2022, Xcode or clang', 'fixed'),
                ('new project: Games → Blank; enable the Paper2D plugin', 'data'),
                ('check: Play in the editor', 'prog')],
               'Setting up Unreal: an Epic account, the engine, a C++ toolchain, a blank project with Paper2D, and Play once'),
}

if __name__ == '__main__':
    for name, (stages, title) in SETUPS.items():
        flowchart(stages, f'gd-setup-{name}.svg', title, OUT)
