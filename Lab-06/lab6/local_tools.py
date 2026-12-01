import ast
import math
import operator
import platform
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path
from . import config

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.UAdd: operator.pos, ast.USub: operator.neg}


def normalise(expression):
    return expression.replace('×', '*').replace('÷', '/').replace('−', '-').strip()


def evaluate(expression):
    expression = normalise(expression)
    if len(expression) > 100 or not re.fullmatch(r'[\d.()+*/\- ]+', expression):
        raise ValueError('Use numbers, parentheses, +, -, * and /.')

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            result = node.value
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            result = OPS[type(node.op)](visit(node.left), visit(node.right))
        elif isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            result = OPS[type(node.op)](visit(node.operand))
        else:
            raise ValueError('Unsupported expression.')
        if abs(result) > 10**15 or not math.isfinite(result):
            raise ValueError('Result exceeds the supported range.')
        return result

    return visit(ast.parse(expression, mode='eval').body)


def calculator(expression: str) -> str:
    """Evaluate an arithmetic expression using numbers, +, -, *, / and parentheses."""
    return str(evaluate(expression))


def _window(title, command):
    if platform.system() != 'Windows':
        raise RuntimeError('This desktop tool requires Windows.')
    import pyautogui as gui
    import pygetwindow as gw
    subprocess.Popen(command)
    for _ in range(40):
        windows = [w for w in gw.getAllWindows() if title.lower() in w.title.lower()]
        if windows:
            window = windows[0]
            if window.isMinimized:
                window.restore()
            try:
                window.activate()
            except Exception:
                gui.click(window.left + window.width // 2, window.top + 10)
            time.sleep(0.3)
            if title.lower() not in (gw.getActiveWindowTitle() or '').lower():
                raise RuntimeError('Could not focus the requested window.')
            return gui
        time.sleep(0.25)
    raise RuntimeError(f'{title} did not open.')


def desktop_calculator(expression: str) -> str:
    """Open Windows Calculator and perform the requested arithmetic expression."""
    result = evaluate(expression)
    gui = _window('Calculator', ['calc.exe'])
    gui.hotkey('alt', '2')
    time.sleep(0.4)
    gui.press('esc')
    gui.write(normalise(expression).replace(' ', ''), interval=0.12)
    gui.press('enter')
    return f'Calculator opened; computed result: {result}'


def current_datetime() -> str:
    """Get the current local date and time."""
    return datetime.now(config.TZ).strftime('%A, %d %B %Y, %H:%M:%S %Z')


def open_notepad(text: str) -> str:
    """Open Windows Notepad and write the exact supplied text."""
    gui = _window('Notepad', ['notepad.exe'])
    # Use a Unicode clipboard for exact text.
    subprocess.run(['powershell', '-NoProfile', '-Command',
                    '$input | Set-Clipboard'], input=text, text=True, check=True)
    gui.hotkey('ctrl', 'n')
    time.sleep(0.3)
    gui.hotkey('ctrl', 'v')
    return 'Text sent to Notepad.'


def safe_path(directory):
    root = config.WORKSPACE.resolve()
    candidate = Path(directory or '.')
    path = (root / candidate).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f'Path must be within {root}.')
    return path


def search_files(directory: str, pattern: str) -> str:
    """Find files by name or extension in an allowed directory. Use *.pdf for PDF files."""
    path = safe_path(directory)
    if not path.is_dir():
        raise ValueError('Directory does not exist.')
    if '/' in pattern or '\\' in pattern or not pattern:
        raise ValueError('Provide a filename or glob such as *.pdf.')
    import fnmatch
    found = [str(p) for p in path.rglob('*') if p.is_file()
             and p.resolve().is_relative_to(path) and fnmatch.fnmatch(p.name.lower(), pattern.lower())]
    return '\n'.join(sorted(found)[:100]) or 'No matching files found.'


def create_text_file(directory: str, filename: str, content: str) -> str:
    """Create a new text file with the given filename and content. Never overwrite files."""
    if Path(filename).name != filename or not filename.lower().endswith('.txt'):
        raise ValueError('Provide a plain .txt filename.')
    folder = safe_path(directory)
    if not folder.is_dir():
        raise ValueError('Directory does not exist.')
    target = safe_path(str(folder / filename))
    with target.open('x', encoding='utf-8') as file:
        file.write(content)
    return f'Created {target}'


def system_information() -> str:
    """Get operating system, processor and installed memory information."""
    import psutil
    return (f'OS: {platform.platform()}\nProcessor: {platform.processor() or platform.machine()}'
            f'\nLogical CPUs: {psutil.cpu_count()}\nRAM: {psutil.virtual_memory().total / 1024**3:.2f} GiB')
