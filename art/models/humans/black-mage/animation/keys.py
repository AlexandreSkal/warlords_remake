"""The BlackMage moves as the White Mage, as in WBC2, where the three mages share every sheet of moves (T607)."""
import os
import runpy

globals().update({k: v for k, v in runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../white-mage/animation/keys.py')).items() if not k.startswith('__')})
