#!/usr/bin/env python3
"""
UniBox — Universal Emulator, Multi-Store & .ubox Runner for Linux
Run with: python3 main.py [optional_file_path]
"""
import os
import sys
import signal

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def main():
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    if sys.version_info < (3, 7):
        print("✗ Python 3.7 or higher is required.")
        sys.exit(1)

    # CLI direct launch if a .ubox / game / app file is passed
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        from core.ubox_format import launch_any_file
        ok, msg = launch_any_file(sys.argv[1])
        print(msg)
        if not ok:
            sys.exit(1)
        return

    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("✗ python3-tk is not installed. Run: ./setup.sh")
        sys.exit(1)

    try:
        import customtkinter  # noqa: F401
    except ImportError:
        print("✗ customtkinter not installed. Run: ./setup.sh")
        sys.exit(1)

    from ui.app import UniBoxApp

    app = UniBoxApp()
    app.mainloop()


if __name__ == "__main__":
    main()
