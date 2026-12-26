"""各章的陣列演示。每個模組用 @scenario 登記自己的演示；新增章節時在下面加一行匯入。"""
import importlib
import os

for _f in sorted(os.listdir(os.path.dirname(__file__))):
    if _f.startswith('ch') and _f.endswith('.py'):
        importlib.import_module(f'{__name__}.{_f[:-3]}')
