"""The BlackMage is the White Mage in another robe (T607): his measures, see ../../white-mage/rig/unit.py and ../../white-mage/recolour.py."""
import os
import runpy

U = {**runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../white-mage/rig/unit.py'))['U'], 'name': 'BlackMage', 'slug': 'black-mage', 'wbc2': 'AHGB'}
U['sheets'] = {**U['sheets'], 'f': 21}
