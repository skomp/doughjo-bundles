"""Checks for every bundle listed in catalog.json.

The Doughjo plugin is found at $DOUGHJO_REPO or in the sibling directory ../doughjo.
"""

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = Path(os.environ.get("DOUGHJO_REPO") or ROOT.parent / "doughjo").resolve()
CLI = PLUGIN / "bin" / "doughjo"
LANGUAGES = {"en", "de"}
NEEDS_PLUGIN = unittest.skipUnless(
    CLI.is_file(),
    f"Doughjo plugin not found at {PLUGIN}: set DOUGHJO_REPO or check it out beside this repository",
)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


CATALOG = load(ROOT / "catalog.json")


class Bundle:
    def __init__(self, entry):
        self.entry = entry
        self.root = ROOT / entry["source"]["path"]
        self.manifest = load(self.root / "bundle.json")
        self.workflow = load(self.root / self.manifest["workflow"])
        self.recipes = [load(self.root / name) for name in self.manifest["baseline_recipes"]]


def heating(item, recipe):
    """Temperature and oven mode of a step or preparation once the recipe's override applies."""
    override = recipe["step_overrides"].get(item["id"], {})
    settings = item.get("settings", {}) | override.get("settings", {})
    return settings.get("temperature_c"), settings.get("oven_mode")


def wrong_preheats(workflow, recipe):
    """Preparations that heat something differently from the first step that then uses it hot."""
    steps = workflow["steps"]
    order = [step["id"] for step in steps]
    wrong = []
    for item in workflow["preparations"]:
        if heating(item, recipe)[0] is None:
            continue
        user = next((step for step in steps[order.index(item["before_step"]):]
                     if heating(step, recipe)[0] is not None
                     and set(step.get("equipment", [])) & set(item.get("equipment", []))), None)
        if user is None or heating(user, recipe) != heating(item, recipe):
            wrong.append(item["id"])
    return wrong


BUNDLES = [Bundle(entry) for entry in CATALOG["bundles"]]


class BundleCase(unittest.TestCase):
    def each_recipe(self):
        return [(bundle, recipe) for bundle in BUNDLES for recipe in bundle.recipes]

    def assert_translated(self, value, where):
        self.assertIsInstance(value, dict, f"{where} is not a language map")
        self.assertLessEqual(LANGUAGES, set(value), where)
        for language in LANGUAGES:
            self.assertTrue(value[language].strip(), f"{where}/{language} is empty")


@NEEDS_PLUGIN
class ValidatorTest(BundleCase):
    def test_validator_reports_nothing(self):
        for bundle in BUNDLES:
            result = subprocess.run(
                [str(CLI), "bundle", "validate", str(bundle.root)],
                capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            data = json.loads(result.stdout)["data"]
            self.assertEqual(data["findings"], [])
            self.assertEqual((data["id"], data["version"]),
                             (bundle.manifest["id"], bundle.manifest["version"]))


class CatalogTest(BundleCase):
    def test_metadata_matches_the_manifest(self):
        self.assertEqual(CATALOG["catalog_version"], 1)
        ids = [bundle.entry["id"] for bundle in BUNDLES]
        self.assertEqual(len(ids), len(set(ids)))
        for bundle in BUNDLES:
            entry = bundle.entry
            self.assertEqual(entry["id"], bundle.manifest["id"])
            self.assertEqual(entry["version"], bundle.manifest["version"])
            self.assertEqual(entry["title"], bundle.manifest["name"])
            self.assertEqual(entry["source"]["type"], "relative")
            self.assert_translated(entry["description"], "description")

    def test_file_names_are_plain(self):
        for bundle in BUNDLES:
            for path in bundle.root.rglob("*"):
                self.assertRegex(path.name, r"^[A-Za-z0-9._][A-Za-z0-9._-]*$")

    def test_every_bundle_directory_is_listed(self):
        found = {path.parent.name for path in ROOT.glob("*/bundle.json")}
        self.assertEqual(found, {bundle.entry["source"]["path"] for bundle in BUNDLES})


class LanguageTest(BundleCase):
    def test_workflow_text(self):
        for bundle in BUNDLES:
            workflow = bundle.workflow
            self.assert_translated(bundle.manifest["name"], "name")
            self.assert_translated(workflow["title"], "workflow title")
            for table in ("operations", "measurements", "equipment"):
                for name, item in workflow[table].items():
                    self.assert_translated(item["title"], f"{table}/{name}")
            for item in workflow["phases"] + workflow["preparations"]:
                self.assert_translated(item["title"], item["id"])
            for item in workflow["preparations"]:
                self.assert_translated(item["instruction"], f"{item['id']}/instruction")
            for step in workflow["steps"]:
                for key in ("title", "instruction", "check_in"):
                    self.assert_translated(step[key], f"{step['id']}/{key}")
                self.assertTrue(step["readiness"], f"{step['id']} has no readiness sign")
                for sign in step["readiness"]:
                    self.assert_translated(sign, f"{step['id']}/readiness")

    def test_recipe_text(self):
        for _, recipe in self.each_recipe():
            for key in ("title", "goal", "hypothesis"):
                if recipe[key] is not None:
                    self.assert_translated(recipe[key], key)
            for change in recipe["changes"]:
                self.assert_translated(change, "changes")
            for item in recipe["ingredients"]:
                self.assert_translated(item["name"], item["id"])
            for name, override in recipe["step_overrides"].items():
                if "instruction" in override:
                    self.assert_translated(override["instruction"], name)

    def test_question_text(self):
        for bundle in BUNDLES:
            if "profile_questions" not in bundle.manifest:
                continue
            for item in load(bundle.root / bundle.manifest["profile_questions"])["questions"]:
                self.assert_translated(item["question"], item["id"])
                self.assert_translated(item["why"], item["id"])
                for option in item.get("options", []):
                    self.assert_translated(option["title"], f"{item['id']}/{option['id']}")


    def test_settings_and_emergency_text(self):
        for bundle in BUNDLES:
            workflow = bundle.workflow
            titles = workflow["settings"]
            for name, item in titles.items():
                self.assert_translated(item["title"], name)
                for value, title in item.get("values", {}).items():
                    self.assert_translated(title, f"{name}/{value}")
            changes = [change for recipe in bundle.recipes for change in recipe["step_overrides"].values()]
            for item in workflow["steps"] + workflow["preparations"] + changes:
                for name, value in item.get("settings", {}).items():
                    self.assertIn(name, titles)
                    if isinstance(value, str):
                        self.assertIn(value, titles[name]["values"], name)
            self.assertTrue(workflow["emergency"])
            for number, text in enumerate(workflow["emergency"]):
                self.assert_translated(text, f"emergency/{number}")

    def test_formula_titles(self):
        for _, recipe in self.each_recipe():
            for name, item in recipe.get("formula_titles", {}).items():
                self.assertIn(name, recipe["formula"])
                self.assert_translated(item["title"], name)


class ArithmeticTest(BundleCase):
    def test_percentages_match_the_masses(self):
        for _, recipe in self.each_recipe():
            stated = recipe["formula"].get("bakers_percent")
            if stated is None:
                continue
            flour = sum(i["mass_g"] for i in recipe["ingredients"] if i["role"] == "flour")
            self.assertEqual(set(stated), {i["id"] for i in recipe["ingredients"]})
            for item in recipe["ingredients"]:
                self.assertAlmostEqual(stated[item["id"]], item["mass_g"] * 100 / flour, places=2)

    def test_pieces_reconcile_with_the_dough(self):
        for _, recipe in self.each_recipe():
            if recipe["pieces"] is None:
                continue
            dough = sum(i["mass_g"] for i in recipe["ingredients"])
            used = recipe["pieces"]["count"] * recipe["pieces"]["target_mass_g"]
            self.assertLessEqual(used, dough)
            self.assertGreaterEqual(used, dough * 0.95)
            formula = recipe["formula"]
            if "dough_mass_g" in formula:
                self.assertAlmostEqual(formula["dough_mass_g"], dough)
                self.assertAlmostEqual(formula["handling_allowance_g"], dough - used)


class ScheduleTest(BundleCase):
    def test_equipment_is_declared_exactly_when_used(self):
        for bundle in BUNDLES:
            used = {name for item in bundle.workflow["steps"] + bundle.workflow["preparations"]
                    for key in ("equipment", "optional_equipment") for name in item.get(key, [])}
            self.assertEqual(set(bundle.workflow["equipment"]), used)

    def test_every_temperature_names_equipment(self):
        for bundle in BUNDLES:
            for item in bundle.workflow["steps"] + bundle.workflow["preparations"]:
                if "temperature_c" in item.get("settings", {}):
                    self.assertTrue(item.get("equipment"), item["id"])

    def test_preparations_finish_when_steps_end_at_their_earliest(self):
        for bundle, recipe in self.each_recipe():
            start, now = {}, 0
            for step in bundle.workflow["steps"]:
                start[step["id"]] = now
                override = recipe["step_overrides"].get(step["id"], {})
                duration = override.get("duration_minutes") or step.get("duration_minutes")
                if duration:
                    now += duration.get("earliest", duration["min"])
            for item in bundle.workflow["preparations"]:
                item = item | recipe["step_overrides"].get(item["id"], {})
                begin = start[item["start_at"]["step"]] + item["start_at"]["offset_minutes"]
                duration = item["duration_minutes"]
                self.assertLessEqual(begin + duration, start[item["before_step"]],
                                     item["id"])

    def test_preheat_matches_the_bake(self):
        for bundle, recipe in self.each_recipe():
            self.assertEqual(wrong_preheats(bundle.workflow, recipe), [], recipe["id"])


NUMBER = (r"(?:\d+(?:[.,]\d+)?|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty"
          r"|forty|ninety|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|zwölf|fünfzehn|zwanzig"
          r"|dreißig|vierzig|fünfzig|sechzig|neunzig)")
TIME_OR_HEAT = re.compile(
    rf"\b{NUMBER}(?: more| weitere)?[ -]?(?:minut|min\b|°|degree|grad\b)|\bhours?\b|\bstunden?\b", re.I)
LENGTH = re.compile(r"\d+(?: (?:×|or|to|bis|oder) \d+)? cm\b")


def planned_values(item):
    """Every number of minutes and every temperature that a plan can change in ``item``."""
    duration = item.get("duration_minutes")
    values = list(duration.values()) if isinstance(duration, dict) else [duration]
    values += [value for key, value in item.get("settings", {}).items() if key.startswith("temperature")]
    values.append(item.get("start_at", {}).get("offset_minutes"))
    return {f"{value:g}" for value in values if value}


def repeated_plan_values(item, text, allowed=()):
    """What ``text`` says about times and temperatures that belongs in the plan."""
    for phrase in allowed:
        text = text.replace(phrase, "")
    text = LENGTH.sub("", text)
    return ([match.group() for match in TIME_OR_HEAT.finditer(text)]
            + [number for number in re.findall(r"\d+(?:\.\d+)?", text) if number in planned_values(item)])


class BroetchenTest(unittest.TestCase):
    ROOT = ROOT / "broetchen"

    # Pauses between two looks, extra time and a difference. They are not in the plan, so no plan contradicts them.
    INTERVALS = {
        "bulk": ("every 15 minutes", "alle 15 Minuten"),
        "preheat": ("after 15 minutes", "nach 15 Minuten"),
        "knead": ("wait five minutes", "warte fünf Minuten"),
        "final-proof": ("wait ten minutes", "warte zehn Minuten"),
        "bake-finish": ("every two minutes", "alle zwei Minuten",
                        "three more minutes", "noch drei Minuten",
                        "20 °C lower", "20 °C niedriger"),  # a difference, true for every plan
    }

    def test_step_texts_leave_times_and_temperatures_to_the_plan(self):
        workflow = load(self.ROOT / "workflows" / "direct-yeast-dough.json")
        used = set()
        for item in workflow["steps"] + workflow["preparations"]:
            allowed = self.INTERVALS.get(item["id"], ())
            for text in [item[key] for key in ("title", "instruction", "check_in") if key in item] + \
                    item.get("readiness", []):
                for language in LANGUAGES:
                    used |= {phrase for phrase in allowed if phrase in text[language]}
                    self.assertEqual(repeated_plan_values(item, text[language], allowed), [],
                                     f"{item['id']}/{language}")
        self.assertEqual(used, {phrase for phrases in self.INTERVALS.values() for phrase in phrases})

    def test_a_repeated_time_or_temperature_is_noticed(self):
        item = {"duration_minutes": {"earliest": 30, "min": 45, "max": 90},
                "settings": {"temperature_c": 220}}
        for text in ("First look after 30 minutes.", "Sonst nach 45.", "Heat it to 220.",
                     "Wait ten minutes.", "Nach zwanzig Minuten.", "Set 200 °C.", "In an hour."):
            self.assertTrue(repeated_plan_values(item, text), text)
        self.assertEqual(repeated_plan_values(item, "It needs about 45 × 37 cm."), [])

    def test_direct_school_adaptation_preserves_the_reference_formula(self):
        recipe = load(self.ROOT / "recipes" / "saxon-school-direct.json")
        self.assertEqual({i["id"]: i["mass_g"] for i in recipe["ingredients"]},
                         {"flour": 500, "water": 300, "salt": 10, "yeast": 12.5, "improver": 20, "margarine": 7.5})
        self.assertEqual((recipe["status"], recipe["revision"]), ("hypothesis", 1))
        self.assertEqual(recipe["formula"]["yeast_type"], "fresh")

    def test_professional_references_and_home_adaptation_are_separate(self):
        direct = load(self.ROOT / "examples" / "source-records" / "saxon-school-direct.json")
        long = load(self.ROOT / "examples" / "source-records" / "saxon-school-long.json")
        recipe = load(self.ROOT / direct["runnable_adaptation"])
        source_names = {"flour": "flour_type_550", "water": "water", "salt": "salt",
                        "yeast": "yeast", "margarine": "margarine", "improver": "roll_improver"}
        for item in recipe["ingredients"]:
            self.assertEqual(item["mass_g"] * 2, direct["ingredients"][source_names[item["id"]]]["amount"])
        self.assertEqual(recipe["formula"]["target_dough_temperature_c"], {"min": 24, "max": 24})
        self.assertEqual(recipe["step_overrides"]["bulk"]["duration_minutes"]["min"], 60)
        workflow = load(self.ROOT / "workflows" / "direct-yeast-dough.json")
        order = [step["id"] for step in workflow["steps"]]
        self.assertLess(order.index("bulk"), order.index("ball-rest"))
        self.assertLess(order.index("ball-rest"), order.index("divide"))
        self.assertEqual(workflow["steps"][order.index("ball-rest")]["duration_minutes"]["min"], 20)
        self.assertEqual(long["ingredients"]["yeast"], {"amount": 1, "unit": "g"})
        self.assertEqual(long["process"]["bulk_minutes"], 1080)
        self.assertEqual([x["elapsed_minutes"] for x in long["process"]["example_schedule"]
                          if x["operation"] == "degas"], [360, 720])
        self.assertIsNone(long["runnable_adaptation"])

    def test_only_the_runnable_school_adaptation_is_offered(self):
        manifest = load(self.ROOT / "bundle.json")
        self.assertEqual(manifest["baseline_recipes"], ["recipes/saxon-school-direct.json"])

    def test_every_source_tag_is_listed_and_used(self):
        folder = self.ROOT / "knowledge"
        listed = set(re.findall(r"^\| ([a-z-]+) \|", (folder / "references.md").read_text(), re.M))
        used = set()
        for path in folder.glob("*.md"):
            if path.name != "references.md":
                used |= set(re.findall(r"\[([a-z]+(?:-[a-z]+)*)\](?!\()", path.read_text()))
        self.assertEqual(used, listed)

    def test_a_fan_recipe_must_change_the_preheat_too(self):
        workflow = load(self.ROOT / "workflows" / "direct-yeast-dough.json")
        fan = {"settings": {"temperature_c": 200, "oven_mode": "fan"}}
        overrides = {name: fan for name in ("load", "bake-closed", "vent", "bake-finish")}
        self.assertEqual(wrong_preheats(workflow, {"step_overrides": overrides}), ["preheat"])
        overrides["preheat"] = fan
        self.assertEqual(wrong_preheats(workflow, {"step_overrides": overrides}), [])

    def test_baking_paper_is_checked_wherever_the_tray_is_hot(self):
        workflow = load(self.ROOT / "workflows" / "direct-yeast-dough.json")
        for step in workflow["steps"]:
            if "temperature_c" in step.get("settings", {}):
                self.assertIn("baking-paper", step.get("optional_equipment", []), step["id"])

    def test_no_mixer_or_thermometer_is_required(self):
        workflow = load(self.ROOT / "workflows" / "direct-yeast-dough.json")
        needed = {name for item in workflow["steps"] + workflow["preparations"]
                  for name in item.get("equipment", [])}
        self.assertFalse({n for n in needed if "mixer" in n or "thermometer" in n})

    def test_what_goes_into_the_oven_has_its_rating_checked(self):
        equipment = load(self.ROOT / "workflows" / "direct-yeast-dough.json")["equipment"]
        for name in ("oven", "baking-tray", "baking-paper"):
            self.assertTrue(equipment[name].get("heated", True), name)
        for name in ("oven-gloves", "scale", "bowl"):
            self.assertFalse(equipment[name].get("heated", True), name)


@NEEDS_PLUGIN
class BroetchenPlanTest(unittest.TestCase):
    """Real plans, made by the plugin from an installed copy of the bundle."""

    BASIC = ("oven", "baking-tray", "scale", "bowl", "knife", "wire-rack", "oven-gloves", "tea-towel")
    FAN = {"settings": {"temperature_c": 200, "oven_mode": "fan"}}

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.workspace = self.home / "kitchen"
        self.workspace.mkdir()
        self.doughjo("workspace", "init")
        catalog = {"id": "local", "source": {"type": "file", "path": str(ROOT / "catalog.json")}}
        self.doughjo("catalog", "add", "--input", "-", given=catalog)
        source = self.doughjo("bundle", "inspect", "broetchen", "--catalog", "local")["source"]
        self.doughjo("bundle", "install", "broetchen", "--catalog", "local", "--trust-source", source)
        self.doughjo("bundle", "select", "broetchen")

    def doughjo(self, *arguments, given=None):
        environment = {key: value for key, value in os.environ.items()
                       if not key.startswith(("XDG_", "DOUGHJO_"))}
        environment |= {"HOME": str(self.home),
                        **{f"XDG_{kind}_HOME": str(self.home / kind.lower())
                           for kind in ("CONFIG", "CACHE", "DATA", "STATE")}}
        result = subprocess.run(
            [str(CLI), "--workspace", str(self.workspace), *arguments],
            input=None if given is None else json.dumps(given),
            capture_output=True, text=True, timeout=60, env=environment)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)["data"]

    def own(self, **ratings):
        """Record the basic tools as there, and those named with a rating in °C."""
        equipment = {name: {"available": True} for name in self.BASIC}
        for name, rating in ratings.items():
            equipment[name.replace("_", "-")] = {"available": True, "max_temperature_c": rating}
        revision = self.doughjo("profile", "get")["revision"]
        self.doughjo("profile", "update", "--input", "-", "--expect-revision", str(revision),
                     given={"equipment": equipment})

    def plan(self, recipe="saxon-school-direct", overrides=None, language="en"):
        return self.doughjo("plan", "create", "--recipe", recipe, "--language", language,
                            "--input", "-", given={"step_overrides": overrides or {}})

    def codes(self, plan):
        return [(finding["level"], finding["code"]) for finding in plan["findings"]]

    def test_everything_there_and_rated_gives_no_finding(self):
        self.own(oven=250, baking_tray=230, baking_paper=220)
        for language in sorted(LANGUAGES):
            self.assertEqual(self.plan(language=language)["findings"], [])

    def test_a_tray_or_paper_for_200_degrees_stops_the_plan(self):
        for ratings in ({"baking_tray": 200, "baking_paper": 220},
                        {"baking_tray": 230, "baking_paper": 200}):
            self.own(oven=250, **ratings)
            self.assertEqual(self.codes(self.plan()), [("error", "temperature_exceeds_rating")])

    def store_own(self, ident, changes, **parts):
        """Store a personal copy of the baseline with ``changes`` as its overrides and other ``parts``."""
        recipe = self.doughjo("recipe", "get", "saxon-school-direct")
        own = {key: value for key, value in recipe.items() if key != "revision"} | {
            "id": ident, "parent_revision": None, "step_overrides": recipe["step_overrides"] | changes,
            "derived_from": {"id": recipe["id"], "revision": recipe["revision"]}} | parts
        self.doughjo("recipe", "create", "--input", "-", given=own)

    def sheet(self, plan, language):
        target = self.home / f"{plan['id']}-{language}"
        written = self.doughjo("export", "plan", plan["id"], "--language", language, "--to", str(target))
        (name,) = [name for name in written["files"] if name.endswith(".md")]
        return (target / name).read_text(encoding="utf-8")

    def test_the_sheet_can_be_followed_without_the_coach(self):
        self.own(oven=250, baking_tray=230)
        workflow = load(ROOT / "broetchen" / "workflows" / "direct-yeast-dough.json")
        self.store_own("my-fan", {name: self.FAN for name in
                                  ("preheat", "load", "bake-closed", "vent", "bake-finish")})
        codes = set(workflow["settings"]) | {
            value for item in workflow["settings"].values() for value in item.get("values", {}) if "_" in value}
        codes |= {code.replace("_", " ") for code in codes}
        heat = {("saxon-school-direct", "en"): "Heat: top and bottom heat",
                ("saxon-school-direct", "de"): "Heizart: Ober-/Unterhitze",
                ("my-fan", "en"): "Heat: fan", ("my-fan", "de"): "Heizart: Umluft"}
        for (recipe, language), words in heat.items():
            sheet = self.sheet(self.plan(recipe), language)
            for code in codes - {"shelf"}:
                self.assertNotIn(code, sheet)
            self.assertIn(words, sheet)
            box = [line for line in sheet.splitlines() if line.startswith("> - ")]
            self.assertEqual(len(box), len(workflow["emergency"]))
            self.assertIn("112", " ".join(box))
            for word in ("your plan", "deinem Plan", "dein Plan", "laut Plan", "coach", "sag Bescheid", "tell me"):
                self.assertNotIn(word, sheet)

    def test_the_sheet_fits_dried_yeast_and_six_rolls(self):
        self.own(oven=250, baking_tray=230)
        dried = {"en": "Instant dried yeast", "de": "Trockenhefe"}
        shelf = {name: {"settings": {"shelf": "lower"}} for name in ("load", "bake-closed", "vent", "bake-finish")}
        recipe = self.doughjo("recipe", "get", "saxon-school-direct")
        ingredients = [item | ({"name": dried, "mass_g": 4.2} if item["id"] == "yeast" else {})
                       for item in recipe["ingredients"]]
        self.store_own("my-dried", shelf, ingredients=ingredients, pieces={"count": 6, "target_mass_g": 138},
                       formula=recipe["formula"] | {"yeast_type": "instant", "dough_mass_g": 841.7,
                                                   "handling_allowance_g": 13.7,
                                                   "bakers_percent": recipe["formula"]["bakers_percent"] | {"yeast": 0.84}})
        plan = self.plan("my-dried")
        self.assertEqual(plan["findings"], [])
        expected = {
            "en": ("Instant dried yeast: **4.2 g**", "Pieces: 6 of 138 g", "yeast according to its type",
                   "Shelf: lower third", r"\bnine\b", "for example", r"\bmiddle (?:shelf|level)|Shelf: middle"),
            "de": ("Trockenhefe: **4,2 g**", "Stücke: 6 zu je 138 g", "Hefe entsprechend ihrer Art",
                   "Einschubhöhe: unteres Drittel", r"\bneun\b", "zum Beispiel", r"in der Mitte|in die Mitte|mittlere|: Mitte")}
        for language, (yeast, pieces, use, height, nine, example, middle) in expected.items():
            sheet = self.sheet(plan, language)
            for words in (yeast, pieces, use, height):
                self.assertIn(words, sheet)
            self.assertNotRegex(sheet, middle)
            sentences = [s for s in re.split(r"(?<=[.!?:])\s", sheet) if re.search(nine, s, re.I)]
            self.assertEqual(len(sentences), 2)
            for sentence in sentences:
                self.assertIn(example, sentence)

    def test_a_personal_fan_recipe_needs_its_preheat(self):
        self.own(oven=250, baking_tray=200, baking_paper=200)
        overrides = {name: self.FAN for name in ("load", "bake-closed", "vent", "bake-finish")}
        for ident, changes, expected in (
                ("my-fan-forgotten", overrides, [("warning", "preparation_temperature_differs")]),
                ("my-fan", overrides | {"preheat": self.FAN}, [])):
            self.store_own(ident, changes)
            self.assertEqual(self.codes(self.plan(ident)), expected)

    def test_the_cool_kitchen_example_of_the_instructions_works(self):
        text = (ROOT / "broetchen" / "instructions.md").read_text(encoding="utf-8")
        (example,) = re.findall(r"```json\n(.*?)```", text, re.S)
        self.own(oven=250, baking_tray=230)
        plan = self.plan(overrides=json.loads(example)["step_overrides"])
        self.assertEqual(plan["findings"], [])
        times = {entry["id"]: entry for entry in plan["schedule"]["entries"]}
        self.assertEqual(times["score"]["earliest"] - times["preheat"]["earliest"], 30)
        early = times["score"]["usual_min"] - times["preheat"]["usual_min"]
        self.assertTrue(30 <= early <= 40, early)


if __name__ == "__main__":
    unittest.main()
