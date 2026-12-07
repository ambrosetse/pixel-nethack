## Every NetHack command a player can give in a normal game, as on-screen
## buttons: what each sends, its group, icon and words. Built from NetHack's
## own command table (`extcmdlist` in src/cmd.c); the commands left out are in
## `EXCLUDED` with the reason. tests/hud/command_catalogue_test.gd fails when
## a command in that table is in neither.
##
## An entry is a Dictionary:
##   id      unique name for the button
##   nh      the NetHack commands it gives (extcmdlist names)
##   kind    keys: send `keys`; ext: send the extended command `ext`;
##           dir: ask a direction here, then send `keys` and its vi-key;
##           local: an interface action, not a NetHack command
##   group   one of GROUPS
##   icon    "tile:<NetHack tile name>" (drawn from the chosen tileset) or the
##           name of an icon in CommandIcons
##   badge   a small CommandIcons badge over the icon, or ""
##   label   short, translated
##   desc    what it does, translated (NetHack's own description where it has one)
##   hint    the key or #name, shown in the tooltip
##
## Labels and descriptions are translated when the entries are built, so build
## them again after a language change.
class_name CommandCatalogue
extends RefCounted

const MOVE := "move"
const ACTIONS := "actions"
const ITEMS := "items"
const MAGIC := "magic"
const LOOK := "look"
const GAME := "game"
const GROUPS := [MOVE, ACTIONS, ITEMS, MAGIC, LOOK, GAME]

## Always on screen, in this order.
const DOCK := ["search", "rest", "pickup", "inventory", "eat", "fire", "cast", "down", "up", "log"]

## NetHack commands with no button, and why. Wizard-mode and internal
## commands are left out by their flags in the table.
const EXCLUDED := {
	"whatdoes": "Waits for a key press to describe; with no keyboard there is no key to ask about, and every button's tooltip names what it does and its key.",
	"perminv": "Scrolls a persistent inventory window, which this interface does not have.",
	"shell": "Opens a terminal shell; the app has none (NetHack marks it unavailable without SHELL).",
	"suspend": "Terminal job control; the app saves by itself when it goes to the background.",
	"bugreport": "Only built with CRASHREPORT, which this build does not define.",
	"toggle": "Takes an option name typed on the same line; Options changes the same options from a menu.",
}

const MOVES := ["movewest", "movenorthwest", "movenorth", "movenortheast", "moveeast",
		"movesoutheast", "movesouth", "movesouthwest"]
const RUNS := ["runwest", "runnorthwest", "runnorth", "runnortheast", "runeast",
		"runsoutheast", "runsouth", "runsouthwest"]
const RUSHES := ["rushwest", "rushnorthwest", "rushnorth", "rushnortheast", "rusheast",
		"rushsoutheast", "rushsouth", "rushsouthwest"]


## The group's tab title.
func group_label(group: String) -> String:
	match group:
		MOVE: return tr("Move")
		ACTIONS: return tr("Actions")
		ITEMS: return tr("Items")
		MAGIC: return tr("Magic")
		LOOK: return tr("Look")
		GAME: return tr("Game")
	return group


func entries() -> Array:
	return [
		# Move
		_dir("move", "", MOVE, "move", tr("Move"), tr("Step one square in a direction"), MOVES),
		_dir("run", "G", MOVE, "run", tr("Run"),
				tr("prefix: run until something interesting is seen"), RUNS + ["run"]),
		_dir("rush", "g", MOVE, "rush", tr("Rush"),
				tr("prefix: rush until something interesting is seen"), RUSHES + ["rush"]),
		_dir("reqmenu", "m", MOVE, "careful", tr("Move only"),
				tr("prefix: request menu or modify command"), ["reqmenu"]),
		_k("travel", "_", MOVE, "travel", tr("Travel"), tr("travel to a specific location on the map")),
		_x("retravel", MOVE, "travel", tr("Travel again"),
				tr("travel to previously selected travel location"), "again"),
		_k("up", "<", MOVE, "tile:staircase up", tr("Up"), tr("go up a staircase")),
		_k("down", ">", MOVE, "tile:staircase down", tr("Down"), tr("go down a staircase")),
		_x("jump", MOVE, "jump", tr("Jump"), tr("jump to another location")),
		_x("teleport", MOVE, "teleport", tr("Teleport"), tr("teleport around the level")),
		_x("ride", MOVE, "tile:saddle", tr("Ride"), tr("mount or dismount a saddled steed")),

		# Actions
		_k("search", "s", ACTIONS, "search", tr("Search"), tr("search for traps and secret doors")),
		_k("rest", "20.", ACTIONS, "rest", tr("Rest"),
				tr("Rest up to 20 turns, or until something happens"), "", []),
		_k("wait", ".", ACTIONS, "wait", tr("Wait"), tr("rest one move while doing nothing")),
		_dir("fight", "F", ACTIONS, "fight", tr("Fight"),
				tr("prefix: force fight even if you don't see a monster"), ["fight"]),
		_x("kick", ACTIONS, "kick", tr("Kick"), tr("kick something")),
		_k("open", "o", ACTIONS, "tile:horizontal open door", tr("Open"), tr("open a door")),
		_k("close", "c", ACTIONS, "tile:horizontal closed door", tr("Close door"), tr("close a door")),
		_x("force", ACTIONS, "tile:lock pick", tr("Force"), tr("force a lock")),
		_x("untrap", ACTIONS, "tile:bear trap", tr("Untrap"), tr("untrap something")),
		_x("loot", ACTIONS, "tile:large box", tr("Loot"), tr("loot a box on the floor")),
		_x("tip", ACTIONS, "tile:bag / sack", tr("Tip"), tr("empty a container"), "out"),
		_x("chat", ACTIONS, "chat", tr("Chat"), tr("talk to someone")),
		_k("pay", "p", ACTIONS, "tile:gold piece", tr("Pay"), tr("pay your shopping bill")),
		_x("sit", ACTIONS, "tile:throne", tr("Sit"), tr("sit down")),
		_k("engrave", "E", ACTIONS, "engrave", tr("Engrave"), tr("engrave writing on the floor")),
		_x("wipe", ACTIONS, "tile:towel", tr("Wipe"), tr("wipe off your face")),
		_x("herecmdmenu", ACTIONS, "here", tr("Here"), tr("show menu of commands you can do here")),
		_x("therecmdmenu", ACTIONS, "there", tr("There"),
				tr("menu of commands you can do from here to adjacent spot")),
		_x("repeat", ACTIONS, "repeat", tr("Repeat"), tr("repeat a previous command")),

		# Items
		_k("inventory", "i", ITEMS, "tile:bag / sack", tr("Inventory"), tr("show your inventory")),
		_k("inventtype", "I", ITEMS, "tile:bag / sack", tr("By type"),
				tr("show inventory of one specific item class"), "class"),
		_k("pickup", ",", ITEMS, "pickup", tr("Pick up"), tr("pick up things at the current location")),
		_k("drop", "d", ITEMS, "drop", tr("Drop"), tr("drop an item")),
		_k("droptype", "D", ITEMS, "drop", tr("Drop many"), tr("drop specific item types"), "all"),
		_k("eat", "e", ITEMS, "tile:food ration", tr("Eat"), tr("eat something")),
		_k("quaff", "q", ITEMS, "tile:ruby / gain ability", tr("Drink"), tr("quaff (drink) something")),
		_k("read", "r", ITEMS, "tile:ZELGO MER / enchant armor", tr("Read"), tr("read a scroll or spellbook")),
		_k("zap", "z", ITEMS, "tile:glass / light", tr("Zap"), tr("zap a wand")),
		_k("apply", "a", ITEMS, "tile:pick-axe", tr("Apply"), tr("apply (use) a tool (pick-axe, key, lamp...)")),
		_k("wear", "W", ITEMS, "tile:leather armor", tr("Wear"), tr("wear a piece of armor")),
		_k("takeoff", "T", ITEMS, "tile:leather armor", tr("Take off"), tr("take off one piece of armor"), "off"),
		_k("takeoffall", "A", ITEMS, "tile:leather armor", tr("Take off all"), tr("remove all armor"), "all"),
		_k("wield", "w", ITEMS, "tile:long sword", tr("Wield"), tr("wield (put in use) a weapon")),
		_k("swap", "x", ITEMS, "tile:long sword", tr("Swap"), tr("swap wielded and secondary weapons"), "swap"),
		_k("twoweapon", "X", ITEMS, "tile:long sword", tr("Two weapons"), tr("toggle two-weapon combat"), "two"),
		_k("fire", "f", ITEMS, "tile:arrow", tr("Fire"), tr("fire ammunition from quiver")),
		_k("quiver", "Q", ITEMS, "tile:arrow", tr("Quiver"), tr("select ammunition for quiver"), "in"),
		_k("throw", "t", ITEMS, "tile:dagger", tr("Throw"), tr("throw something")),
		_k("puton", "P", ITEMS, "tile:wooden / adornment", tr("Put on"), tr("put on an accessory (ring, amulet, etc)")),
		_k("remove", "R", ITEMS, "tile:wooden / adornment", tr("Remove"), tr("remove an accessory (ring, amulet, etc)"), "off"),
		_x("dip", ITEMS, "tile:ruby / gain ability", tr("Dip"), tr("dip an object into something"), "in"),
		_x("rub", ITEMS, "tile:lamp / oil lamp", tr("Rub"), tr("rub a lamp or a stone")),
		_x("adjust", ITEMS, "adjust", tr("Adjust"), tr("adjust inventory letters")),
		_k("call", "C", ITEMS, "call", tr("Call"), tr("name a monster, specific object, or type of object")),
		_x("name", ITEMS, "call", tr("Name"), tr("same as call; name a monster or object or object type"), "pen"),
		_k("seeall", "*", ITEMS, "equipment", tr("In use"), tr("show all equipment in use")),
		_k("seeweapon", ")", ITEMS, "tile:long sword", tr("Weapon"), tr("show the weapon currently wielded"), "eye"),
		_k("seearmor", "[", ITEMS, "tile:leather armor", tr("Armour"), tr("show the armor currently worn"), "eye"),
		_k("seerings", "=", ITEMS, "tile:wooden / adornment", tr("Rings"), tr("show the ring(s) currently worn"), "eye"),
		_k("seeamulet", "\"", ITEMS, "tile:circular / amulet of ESP", tr("Amulet"), tr("show the amulet currently worn"), "eye"),
		_k("seetools", "(", ITEMS, "tile:pick-axe", tr("Tools"), tr("show the tools currently in use"), "eye"),
		_k("showgold", "$", ITEMS, "tile:gold piece", tr("Gold"), tr("show gold, possibly shop credit or debt"), "eye"),

		# Magic
		_k("cast", "Z", MAGIC, "cast", tr("Cast"), tr("zap (cast) a spell")),
		_k("showspells", "+", MAGIC, "tile:parchment / dig", tr("Spells"), tr("list and reorder known spells")),
		_x("enhance", MAGIC, "enhance", tr("Enhance"), tr("advance or check weapon and spell skills")),
		_x("pray", MAGIC, "tile:lawful altar", tr("Pray"), tr("pray to the gods for help")),
		_x("offer", MAGIC, "tile:lawful altar", tr("Offer"), tr("offer a sacrifice to the gods"), "in"),
		_x("turn", MAGIC, "turn", tr("Turn undead"), tr("turn undead away")),
		_x("invoke", MAGIC, "tile:glass orb / crystal ball", tr("Invoke"), tr("invoke an object's special powers")),
		_x("monster", MAGIC, "ability", tr("Ability"), tr("use monster's special ability")),

		# Look
		_k("look", ":", LOOK, "look", tr("Look here"), tr("look at what is here")),
		_k("glance", ";", LOOK, "glance", tr("Look there"), tr("show what type of thing a map symbol corresponds to")),
		_k("whatis", "/", LOOK, "whatis", tr("What is"), tr("show what type of thing a symbol corresponds to")),
		_x("lookaround", LOOK, "lookaround", tr("Look around"), tr("describe what you can see")),
		_x("terrain", LOOK, "terrain", tr("Terrain"), tr("view map without monsters or objects obstructing it")),
		_x("overview", LOOK, "map", tr("Overview"), tr("show a summary of the explored dungeon")),
		_x("annotate", LOOK, "map", tr("Annotate"), tr("name current level"), "pen"),
		_k("showtrap", "^", LOOK, "tile:bear trap", tr("Trap"), tr("describe an adjacent, discovered trap"), "eye"),
		_x("attributes", LOOK, "attributes", tr("Attributes"), tr("show your attributes")),
		_k("known", "\\", LOOK, "known", tr("Discoveries"), tr("show what object types have been discovered")),
		_k("knownclass", "`", LOOK, "known", tr("By class"),
				tr("show discovered types for one class of objects"), "class"),
		_x("conduct", LOOK, "conduct", tr("Conduct"), tr("list voluntary challenges you have maintained")),
		_x("vanquished", LOOK, "skull", tr("Vanquished"), tr("list vanquished monsters")),
		_x("genocided", LOOK, "skull", tr("Genocided"),
				tr("list monsters that have been genocided or become extinct"), "off"),
		_k("chronicle", "v", LOOK, "chronicle", tr("Chronicle"), tr("show journal of major events")),
		_local("log", "", LOOK, "log", tr("Log"), tr("view recent game messages"), ["prevmsg"]),

		# Game
		_k("help", "?", GAME, "help", tr("Help"), tr("give a help message")),
		_k("extcmd", "#", GAME, "hash", tr("Extended"), tr("enter and perform an extended command"), "", ["#"]),
		_x("extlist", GAME, "list", tr("Commands"), tr("list all extended commands"), "", "?"),
		_k("options", "O", GAME, "options", tr("Options"), tr("show option settings")),
		_x("optionsfull", GAME, "options", tr("All options"),
				tr("show all option settings, possibly change them"), "all"),
		_x("saveoptions", GAME, "options", tr("Save options"), tr("save the game configuration"), "in"),
		_k("autopickup", "@", GAME, "autopickup", tr("Autopickup"), tr("toggle the 'autopickup' option on/off")),
		_x("redraw", GAME, "redraw", tr("Redraw"), tr("redraw screen")),
		_k("versionshort", "V", GAME, "info", tr("Version"), tr("show version and date+time program was built")),
		_x("version", GAME, "info", tr("Build info"),
				tr("list compile time options for this version of NetHack"), "all"),
		_x("history", GAME, "history", tr("History"), tr("show a summary of the game's development")),
		_x("exploremode", GAME, "explore", tr("Explore mode"), tr("enter explore (discovery) mode")),
		_k("save", "S", GAME, "save", tr("Save"), tr("save the game and exit")),
		_x("quit", GAME, "quit", tr("Quit"), tr("exit without saving current game")),
	]


## The entry with id `id`, or {}.
func find(id: String) -> Dictionary:
	for e in entries():
		if e["id"] == id:
			return e
	return {}


## A command NetHack reads as plain keys.
func _k(id: String, keys: String, group: String, icon: String, label: String, desc: String,
		badge := "", nh: Variant = null) -> Dictionary:
	return _entry(id, "keys", keys, "", group, icon, label, desc, badge,
			nh if nh is Array else [id], keys)


## An extended command, sent as #name; `ext` defaults to the id.
func _x(id: String, group: String, icon: String, label: String, desc: String, badge := "",
		ext := "") -> Dictionary:
	var name := ext if ext != "" else id
	return _entry(id, "ext", "", name, group, icon, label, desc, badge, [name], "#" + name)


## A prefix that NetHack follows with a direction key; the direction is asked here.
func _dir(id: String, prefix: String, group: String, icon: String, label: String, desc: String,
		nh: Array) -> Dictionary:
	return _entry(id, "dir", prefix, "", group, icon, label, desc, "", nh,
			(prefix + " + " if prefix != "" else "") + "hjklyubn")


## Handled by the interface, not sent to NetHack.
func _local(id: String, keys: String, group: String, icon: String, label: String, desc: String,
		nh: Array = []) -> Dictionary:
	return _entry(id, "local", keys, "", group, icon, label, desc, "", nh, keys)


func _entry(id: String, kind: String, keys: String, ext: String, group: String, icon: String,
		label: String, desc: String, badge: String, nh: Array, hint: String) -> Dictionary:
	return {
		"id": id, "kind": kind, "keys": keys, "ext": ext, "group": group, "icon": icon,
		"badge": badge, "label": label, "desc": desc, "nh": nh, "hint": hint,
	}
