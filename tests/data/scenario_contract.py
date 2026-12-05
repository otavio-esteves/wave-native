"""Exercise the scenario contract through the headless executable."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    executable, source = sys.argv[1:]
    yard = json.loads(Path(source).read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "scenario.json"

        def simulate(ticks):
            return subprocess.run([executable, path, str(ticks)], text=True, capture_output=True)

        # Repeating the same key in separate keyframe objects is valid. Within
        # one object even escaped variants resolving to that key are duplicates.
        encoded = json.dumps(yard).replace('"throttle": 0', r'"throttl\u0065": 1, "throttle": 0', 1)
        path.write_text(encoded + "\n", encoding="utf-8")
        invalid = simulate(0)
        if invalid.returncode != 2 or str(path) not in invalid.stderr or "throttle" not in invalid.stderr:
            raise AssertionError(f"duplicate key was not diagnosed: {invalid}")

        yard["id"] = "scenario." + "a" * 150
        first, second = yard["input_keyframes"][:2]
        first["actions"].update(gear_request="reverse", throttle=1)
        second["actions"].update(gear_request="hold", throttle=1, reset_vehicle=True)
        del yard["input_keyframes"][2:]
        path.write_text(json.dumps(yard) + "\n", encoding="utf-8")

        def snapshot(ticks):
            result = simulate(ticks)
            result.check_returncode()
            return json.loads(result.stdout)

        spawn = snapshot(0)
        assert spawn["scenario_id"] == yard["id"]
        reset_tick = second["tick"]
        before = snapshot(reset_tick)
        reset = snapshot(reset_tick + 1)
        resumed = snapshot(reset_tick + 361)
        assert before["speed_mps"] < -0.5, before
        assert abs(reset["position_m"][2] - spawn["position_m"][2]) < 0.02, reset
        assert abs(reset["speed_mps"]) < 0.05, reset
        assert resumed["position_m"][2] > spawn["position_m"][2] + 2, resumed
        assert resumed["speed_mps"] < -1, resumed

        # The same input sequence must reach the Jolt rear brake through JSON.
        second["actions"].update(throttle=0, reset_vehicle=False, handbrake=0)
        path.write_text(json.dumps(yard), encoding="utf-8")
        coasting = snapshot(reset_tick + 45)
        second["actions"]["handbrake"] = 0.8
        path.write_text(json.dumps(yard), encoding="utf-8")
        slowed = snapshot(reset_tick + 45)
        assert abs(slowed["speed_mps"]) < abs(coasting["speed_mps"]) - 0.25, slowed

        second["actions"]["handbrake"] = 1.1
        path.write_text(json.dumps(yard), encoding="utf-8")
        invalid = simulate(0)
        assert invalid.returncode == 2 and "/actions/handbrake" in invalid.stderr, invalid


if __name__ == "__main__":
    main()
