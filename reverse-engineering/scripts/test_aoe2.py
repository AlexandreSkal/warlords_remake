"""Run from reverse-engineering/scripts: python3 -m unittest test_aoe2"""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

SCRIPTS = Path(__file__).resolve().parent
FIXTURES = SCRIPTS / "fixtures" / "aoe2"
sys.path.insert(0, str(SCRIPTS))
import extract_aoe2  # noqa: E402


class StringTests(unittest.TestCase):
    def test_numbered_strings_are_read_and_comments_skipped(self):
        strings = extract_aoe2.parse_strings((FIXTURES / "strings.txt").read_text(encoding="utf-8"))
        self.assertEqual(strings[5081], "Long Swordsman")
        self.assertEqual(strings[5107], "Longbowman")
        self.assertEqual(strings[9999], 'Quote "inside"')
        self.assertEqual(len(strings), 4)

    def test_help_text_loses_markup(self):
        strings = extract_aoe2.parse_strings((FIXTURES / "strings.txt").read_text(encoding="utf-8"))
        self.assertEqual(extract_aoe2.plain(strings[26107]),
                         "Create Longbowman British unique unit. Long range.")


if __name__ == "__main__":
    unittest.main()


class LayoutTests(unittest.TestCase):
    def test_widget_boxes_are_absolute_screen_pixels(self):
        panel = json.loads((FIXTURES / "panel.json").read_text(encoding="utf-8"))
        boxes = extract_aoe2.layout(panel)
        self.assertEqual(boxes["CommandPanel"], [0, 1746, 2246, 413])
        self.assertEqual(boxes["CommandPanel/BackgroundLeft"], [0, 1746, 660, 413])
        self.assertEqual(boxes["CommandPanel/BackgroundLeft/Buttons/Button11"], [45, 1836, 80, 80])
        self.assertEqual(boxes["CommandPanel/BackgroundLeft/Buttons/Wood"], [103, 1894, 84, 84])
        self.assertNotIn("CommandPanel/BackgroundLeft/Buttons", boxes)

    def test_the_selection_panel_slides_to_its_open_position(self):
        panel = json.loads((FIXTURES / "panel.json").read_text(encoding="utf-8"))
        boxes = extract_aoe2.layout(panel)
        self.assertEqual(boxes["CommandPanel/BackgroundRight"], [516, 1746, 1888, 413])
        self.assertEqual(boxes["CommandPanel/BackgroundRight/Portrait"], [576, 1806, 120, 120])


def tree(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def archer():
    """Shaped like genieutils' Unit for the Archer (id 4) in the DE data file."""
    attack = lambda kind, amount: NS(class_=kind, amount=amount)
    return NS(
        id=4, type=70, name="ARCHR", language_dll_name=5083, language_dll_help=105083, class_=0,
        hit_points=30, line_of_sight=6.0, speed=0.96, icon_id=17, garrison_capacity=0,
        type_50=NS(attacks=[attack(3, 4), attack(27, 3)], armours=[attack(4, 0), attack(3, 0)],
                   displayed_attack=4, displayed_range=4.0, displayed_melee_armour=0,
                   displayed_reload_time=2.0, min_range=0.0, accuracy_percent=80),
        creatable=NS(resource_costs=(NS(type=1, amount=25, flag=1), NS(type=3, amount=45, flag=1),
                                     NS(type=4, amount=1, flag=0)),
                     train_locations=[NS(train_time=35, unit_id=87, button_id=1, hot_key_id=16083)],
                     displayed_pierce_armour=0),
        building=None)


class TechTreeTests(unittest.TestCase):
    def test_nodes_give_age_building_and_the_civilisations_that_have_them(self):
        index = extract_aoe2.tech_tree_index({"Britons": tree("tree-britons.json"), "Huns": tree("tree-huns.json")})
        self.assertEqual(index[("unit", 4)], {"age": 2, "building": 87, "civs": ["Britons", "Huns"]})
        self.assertEqual(index[("tech", 437)], {"age": 3, "building": 87, "civs": ["Huns"]})
        self.assertEqual(index[("building", 87)], {"age": 2, "building": 87, "civs": ["Britons"]})


class UnitTests(unittest.TestCase):
    def test_archer_record_has_the_stats_shown_in_game(self):
        strings = {5083: "Archer", 26083: "Create <b>Archer<b>\\nAll-purpose Foot Archer.", 14128: "Archery Range"}
        index = extract_aoe2.tech_tree_index({"Britons": tree("tree-britons.json"), "Huns": tree("tree-huns.json")})
        names = {87: "Archery Range"}
        record = extract_aoe2.unit_record(archer(), strings, index, names)
        self.assertEqual(record["id"], 4)
        self.assertEqual(record["name"], "Archer")
        self.assertEqual(record["class"], "Archer")
        self.assertEqual(record["age"], "Feudal Age")
        self.assertEqual(record["building"], "Archery Range")
        self.assertEqual(record["hp"], 30)
        self.assertEqual(record["attack"], 4)
        self.assertEqual(record["melee_armor"], 0)
        self.assertEqual(record["pierce_armor"], 0)
        self.assertEqual(record["range"], 4)
        self.assertEqual(record["speed"], 0.96)
        self.assertEqual(record["line_of_sight"], 6)
        self.assertEqual(record["reload_time"], 2)
        self.assertEqual(record["cost"], {"wood": 25, "gold": 45})
        self.assertEqual(record["train_time"], 35)
        self.assertEqual(record["attacks"], {"Base Pierce": 4, "Spearmen": 3})
        self.assertEqual(record["civs"], ["Britons", "Huns"])
        self.assertEqual(record["description"], "Create Archer All-purpose Foot Archer.")
        self.assertEqual(record["icon_id"], 17)

    def test_units_without_a_name_or_a_way_to_make_them_are_left_out(self):
        nameless = archer()
        nameless.language_dll_name = 1
        self.assertIsNone(extract_aoe2.unit_record(nameless, {}, {}, {}))
        self.assertIsNone(extract_aoe2.unit_record(archer(), {5083: "???"}, {}, {}))
        hidden = archer()
        hidden.creatable.train_locations = []
        self.assertIsNone(extract_aoe2.unit_record(hidden, {5083: "Archer"}, {}, {}))
        self.assertIsNotNone(extract_aoe2.unit_record(hidden, {5083: "Archer"}, {("unit", 4): {"age": 2, "building": 87, "civs": []}}, {}))


class BuildingAndTechTests(unittest.TestCase):
    def test_archery_range_record(self):
        rng = NS(id=87, type=80, name="ARRG", language_dll_name=5128, language_dll_help=26128, class_=3,
                 hit_points=1500, line_of_sight=6.0, speed=0.0, icon_id=0, garrison_capacity=0,
                 clearance_size=(1.5, 1.5), collision_size_x=1.5, collision_size_y=1.5,
                 type_50=NS(attacks=[], armours=[attack for attack in [NS(class_=4, amount=1), NS(class_=3, amount=10)]],
                            displayed_attack=0, displayed_range=0.0, displayed_melee_armour=1,
                            displayed_reload_time=0.0, min_range=0.0, accuracy_percent=0),
                 creatable=NS(resource_costs=(NS(type=1, amount=175, flag=1), NS(type=-1, amount=0, flag=0),
                                              NS(type=-1, amount=0, flag=0)),
                              train_locations=[NS(train_time=50, unit_id=118, button_id=4, hot_key_id=1)],
                              displayed_pierce_armour=10),
                 building=NS(garrison_type=0))
        index = extract_aoe2.tech_tree_index({"Britons": tree("tree-britons.json")})
        record = extract_aoe2.building_record(rng, {5128: "Archery Range"}, index, {118: "Villager"})
        self.assertEqual({k: record[k] for k in ["id", "name", "age", "hp", "melee_armor", "pierce_armor", "cost",
                                                 "build_time", "built_by", "size", "civs"]},
                         {"id": 87, "name": "Archery Range", "age": "Feudal Age", "hp": 1500, "melee_armor": 1,
                          "pierce_armor": 10, "cost": {"wood": 175}, "build_time": 50, "built_by": "Villager",
                          "size": "3 × 3", "civs": ["Britons"]})

    def test_thumb_ring_record(self):
        thumb = NS(name="Thumb Ring", language_dll_name=7411, language_dll_help=107411, civ=-1, icon_id=112,
                   required_techs=(102, -1, -1, -1, -1, -1), required_tech_count=1,
                   resource_costs=(NS(type=0, amount=300, flag=1), NS(type=1, amount=250, flag=1),
                                   NS(type=-1, amount=0, flag=0)),
                   research_locations=[NS(location_id=87, research_time=45, button_id=7, hot_key_id=1)])
        index = extract_aoe2.tech_tree_index({"Britons": tree("tree-britons.json"), "Huns": tree("tree-huns.json")})
        record = extract_aoe2.tech_record(437, thumb, {7411: "Thumb Ring", 28411: "Research <b>Thumb Ring<b>"},
                                          index, {87: "Archery Range"}, {102: "Castle Age"}, ["Gaia", "Britons"])
        self.assertEqual(record, {
            "id": 437, "name": "Thumb Ring", "age": "Castle Age", "building": "Archery Range",
            "cost": {"food": 300, "wood": 250}, "research_time": 45, "requires": ["Castle Age"],
            "unique_to": None, "civs": ["Huns"], "description": "Research Thumb Ring", "icon_id": 112,
        })


class CivTests(unittest.TestCase):
    def test_britons_record(self):
        entry = {"internal_name": "Britons", "tech_tree_name": "BRITONS", "hud_style": "CivWest",
                 "emblem_image_path": "/resources/civ_emblems/britons.png", "name_string_id": 10271,
                 "tech_tree_description_string_id": 120150, "unique_tech_id_1": 3, "unique_tech_id_2": 461,
                 "unique_unit_id": 8, "elite_unique_unit_id": 530, "era": "base"}
        strings = {10271: "Britons",
                   120150: "Foot Archer civilization\\n\\n• Shepherds work +25% faster\\n\\n<b>Team Bonus:<b> \\nArchery Ranges work +10% faster"}
        record = extract_aoe2.civ_record(1, entry, strings, {3: "Yeomen", 461: "Warwolf"}, {8: "Longbowman", 530: "Elite Longbowman"})
        self.assertEqual(record, {
            "id": 1, "name": "Britons", "key": "britons", "hud_style": "West", "era": "base",
            "summary": "Foot Archer civilization",
            "description": "Foot Archer civilization\n\n• Shepherds work +25% faster\n\nTeam Bonus:\nArchery Ranges work +10% faster",
            "unique_units": ["Longbowman", "Elite Longbowman"], "unique_techs": ["Yeomen", "Warwolf"],
        })


class MaterialTests(unittest.TestCase):
    def test_materials_resolve_to_texture_files_and_civ_styles_swap(self):
        document = json.loads((FIXTURES / "materials.json").read_text(encoding="utf-8"))
        files = extract_aoe2.material_files(document)
        self.assertEqual(files["ResourceWood"], "textures/ingame/panels/resource_wood.png")
        self.assertEqual(files["Logo"], "textures/menu/logo.png")
        self.assertNotIn("FlatColor", files)
        self.assertEqual(extract_aoe2.civ_material("CivAsiaMapPanel", "West"), "CivWestMapPanel")
        self.assertEqual(extract_aoe2.civ_material("ResourceWood", "West"), "ResourceWood")


class ComposeTests(unittest.TestCase):
    def test_panel_textures_are_drawn_at_their_layout_boxes(self):
        import tempfile
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            widgetui = Path(folder)
            (widgetui / "textures").mkdir()
            Image.new("RGBA", (400, 200), (255, 0, 0, 255)).save(widgetui / "textures" / "map.png")
            (widgetui / "materials.json").write_text(json.dumps({"Materials": [
                {"MaterialDef": {"Name": "CivWestMap", "Type": "Texture", "TextureRef": "Map"}}],
                "GlobalTextures": [{"TextureDef": {"Name": "Map", "FileName": "textures/map.png"}}]}))
            (widgetui / "mappanel.json").write_text(json.dumps({"Collection": {
                "Name": "MapPanel",
                "ViewPort": {"xorigin": 3840, "yorigin": 2160, "width": 400, "height": 200, "alignment": "BottomRight"},
                "Widgets": [{"Widget": {"Type": "Base", "Name": "Background",
                    "ViewPort": {"xorigin": 0, "yorigin": 0, "width": 400, "height": 200, "alignment": "TopLeft"},
                    "StateMaterials": {"UserStates": 1, "UserState0": {"Material": "CivAsiaMap"}}}}]}}))
            image, boxes = extract_aoe2.compose_hud(widgetui, ["mappanel"], style="West", scale=0.5)
        self.assertEqual(image.size, (1920, 1080))
        self.assertEqual(boxes["MapPanel/Background"], [3440, 1960, 400, 200])
        self.assertEqual(image.getpixel((1820, 1030))[:3], (255, 0, 0))
        self.assertNotEqual(image.getpixel((1700, 1030))[:3], (255, 0, 0))


class NotesTests(unittest.TestCase):
    NOTES = SCRIPTS.parent / "notes" / "aoe2-ui.json"
    LAYOUT = SCRIPTS.parent / "extracted" / "aoe2" / "ui" / "layout.json"

    def test_regions_lie_on_screen_and_comparisons_name_known_regions(self):
        notes = json.loads(self.NOTES.read_text(encoding="utf-8"))
        width, height = notes["screen"]["width"], notes["screen"]["height"]
        ids = {region["id"] for screen in notes["screens"] for region in screen["regions"]}
        for screen in notes["screens"]:
            for region in screen["regions"]:
                x, y, w, h = region["box"]
                self.assertTrue(0 <= x and 0 <= y and x + w <= width and y + h <= height, region["id"])
                self.assertIn(region["source"], {"widgetui", "approximate"})
        wbc2 = json.loads((SCRIPTS.parent / "notes" / "wbc2-ui.json").read_text(encoding="utf-8"))
        wbc2_ids = {f"{s['id']}/{r['id']}" for s in wbc2["screens"] for r in s.get("regions", [])}
        for row in notes["compare"]:
            self.assertIn(row["aoe2"], ids, row["topic"])
            self.assertTrue(row["wbc2"] is None or row["wbc2"] in wbc2_ids, row["topic"])

    @unittest.skipUnless(LAYOUT.is_file(), "run extract_aoe2.py first")
    def test_widgetui_regions_match_the_extracted_layout(self):
        notes = json.loads(self.NOTES.read_text(encoding="utf-8"))
        boxes = json.loads(self.LAYOUT.read_text(encoding="utf-8"))["boxes"]
        expected = {
            "idle-villager": "ResourcePanel/Background/Idle",
            "portrait": "CommandPanel/BackgroundRight/Clipped/ObjectImage",
            "name": "CommandPanel/BackgroundRight/Clipped/ObjectName",
            "production": "CommandPanel/BackgroundRight/Clipped/Progress",
            "flare": "MapPanel/Background/ButtonFlare",
            "game-notification": "GameNotificationPanel/Background",
            "objectives": "ObjectivesPanel/Content/ObjectivesBox",
        }
        regions = {r["id"]: r["box"] for s in notes["screens"] for r in s["regions"]}
        for region, widget in expected.items():
            self.assertEqual(regions[region], boxes[widget], region)
