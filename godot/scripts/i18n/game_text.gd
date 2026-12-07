## NetHack's text as the player sees it: messages, menus, prompts, text
## windows and status values, translated into the language the game was
## started in (CoreText, the game-nethack-client catalogue). Lines with no
## translation, and every line of an English game, are shown as NetHack wrote
## them.
##
## Only what is shown goes through here. Code that reads NetHack's text (the
## letters a prompt offers, the depth in a level name) reads the English.
class_name GameText
extends RefCounted

## NetHack's status-line condition abbreviations, and the interface string
## (godot/locale) each is shown as in a translated game.
const CONDITIONS := {
	"Bare": "Bare-handed", "Blind": "Blind", "Busy": "Busy", "Conf": "Confused",
	"Deaf": "Deaf", "Iron": "Iron burns", "Fly": "Flying", "FoodPois": "Food poisoning",
	"Glow": "Glowing hands", "Grab": "Grabbed", "Hallu": "Hallucinating", "Held": "Held",
	"Icy": "On ice", "InLava": "In lava", "Lev": "Levitating", "Parlyz": "Paralyzed",
	"Ride": "Riding", "Zzz": "Asleep", "Slime": "Slimed", "Slip": "Slippery fingers",
	"Stone": "Stoning", "Strngl": "Strangled", "Stun": "Stunned", "Submrg": "Underwater",
	"TermIll": "Terminally ill", "Teth": "Tethered", "Trap": "Trapped", "Out": "Unconscious",
	"WLegs": "Wounded legs", "UHold": "Holding",
}

## The current game's language, one of Language.CODES; set when a game starts.
static var language := "en"


## A status condition ("Conf") as shown in the game's language.
static func condition(abbrev: String) -> String:
	if language == "en" or not CONDITIONS.has(abbrev):
		return abbrev
	var catalogue := TranslationServer.get_translation_object(language)
	var shown: String = catalogue.get_message(CONDITIONS[abbrev]) if catalogue else ""
	return shown if shown != "" else abbrev


static func t(text: String) -> String:
	if language == "en" or text.is_empty():
		return text
	return CoreText.translate(text, language)


## A text window's lines as one page: each line translated on its own, and a
## paragraph NetHack wrapped translated whole when none of its lines is.
static func page(texts: PackedStringArray) -> String:
	return t("\n".join(texts))
