## The smoke test as an exported build's main loop. Export templates ignore
## `--script`, so the "Linux smoke test" preset sets the `smoke_test`
## feature, and project.godot makes this the main loop for that feature.
class_name SmokeTestMain
extends "res://tests/smoke_test.gd"
