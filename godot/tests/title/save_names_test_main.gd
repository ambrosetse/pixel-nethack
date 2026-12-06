## The save names test as an exported build's main loop, like SmokeTestMain:
## the "Windows save names test" preset sets the `save_names_test` feature,
## and project.godot makes this the main loop for that feature.
class_name SaveNamesTestMain
extends "res://tests/title/save_names_test.gd"
