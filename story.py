"""A phone mystery. Only the switchboard can change the outcome."""
from dataclasses import dataclass, field
import wire
import random
import re
from dialogue import classify, REPLIES

LINES = ["carriage", "tower", "ledger"]
COLORS = ["red", "blue", "green"]
SOUNDS = ["whistle", "bell", "drum"]
PLACES = ["pier", "mill", "orchard"]
# Operator, passenger, signalman and clerk each have a separate voice and knowledge boundary.
CAST = {
    "": ("Ada", "Operator", "en-US", "en-US-Standard-C",
         "You run the switchboard. May is your sister. Protective, haunted, quietly hopeful.",
         "I'm Ada. Every midnight I lose my sister. Every minute you give me another chance."),
    "carriage": ("May", "Passenger", "en-GB", "en-GB-Standard-A",
                 "You are Ada's younger sister on the train. Speak in short, breathless images. You know only the sound.",
                 "It's May. Ada stitched my name into my coat. She always said I'd get lost."),
    "tower": ("Ellis", "Signalman", "en-AU", "en-AU-Standard-B",
              "You are a precise signalman who knows only the landmark key. Speak like a clipped radio operator.",
              "Ellis here. Thirty winters in this tower. I can read the fog by ear."),
    "ledger": ("Iris", "Night clerk", "en-IN", "en-IN-Standard-D",
               "You are a meticulous clerk with a dry wit. You know only the ledger routes.",
               "Iris, night clerk. Two sisters booked tickets. Only one name appears in my ledger.")
}
FINAL = ("May is safe, but my clock is stuck. Speak the first sound to bring me through. "
         "Whistle, one. Bell, two. Drum, three. Or press zero to let me stay.")
OPENING = ("Blackwater station, eleven fifty-nine. I'm Ada. My sister's train vanishes at midnight. "
           "Say May, Ellis or Iris. Or say secret knock. For two players say echo lines, twin lines, or join line.")
ACTIONS = LINES + COLORS + SOUNDS + ["stay"] + ["rewind", "repeat", "hint", "talk", "restart"]
KEYS = dict(zip("1234560789", LINES + COLORS + ["rewind", "repeat", "hint", "restart"]))


def parse(text):
    words = re.sub(r"[^a-z0-9 ]", " ", text.lower()).strip()
    if words in KEYS:
        return KEYS[words]
    if re.search(r"\b(who are you|your name|tell me about yourself|how are you|what do you remember)\b", words):
        return "talk"
    for pattern, action in [
        ("may|mae", "carriage"), ("ellis|alice", "tower"), ("iris", "ledger"),
        ("start over|new game|restart", "restart"),
        ("repeat|pardon|say that again|again", "repeat"),
        ("let .*stay|leave ada|stay|leave her", "stay"),
        ("whistle|whistling", "whistle"), ("bell|bells", "bell"), ("drum|drums", "drum"),
        ("rewind|reset|midnight|turn back|go back|next loop|zero", "rewind"),
        ("help|hint|options|eight", "hint"),
        ("red|read track|four", "red"), ("blue|blew|five", "blue"), ("green|six", "green"),
        ("carriage|coach|passenger|sister|train|car|one", "carriage"),
        ("tower|signal box|two", "tower"),
        ("ledger|book|log|records|three", "ledger"),
    ]:
        if re.search(r'\b(' + pattern + r')\b', words):
            return action
    return "talk"


async def interpret(text, scene, line=""):
    words = text.lower().strip(" .!?")[:450]
    phase = scene.partition(":")[0]
    words = re.sub(r"[^a-z0-9' ]+", " ", words.replace("’", "'"))
    words = " ".join(words.split())
    # A physical key is unambiguous. A person's name is never a sound.
    if words in KEYS:
        return KEYS[words], ""
    if re.search(r"\b(didn't catch|did not catch|couldn't hear|could not hear|say that again|repeat the clue)\b", words):
        return "repeat", ""
    if re.search(r"\b(no|not|never|don.t|dont|instead|maybe|or|unsure|isn't|wasn't|cancel)\b", words) and words != "you are not alone":
        return "talk", "Take your time. Tell me just one choice."
    questions = re.match(r"(who|why|what|where|when|how|is|are|was|were|should|would|could it|does|do you|did|tell me about|if)\b", words)
    names = [p for p in ("may|mae|carriage", "ellis|tower", "iris|ledger") if re.search(r"\b("+p+r")\b", re.sub("^may i ", "", words))]
    colors = [c for c in COLORS if re.search(r"\b"+c+r"\b",words)]
    sounds = [s for s,p in zip(SOUNDS,("whistl(e|ing)","bells?","drums?")) if re.search(r"\b"+p+r"\b",words)]
    if max(map(len, (names, colors, sounds))) > 1:
        return "talk", "Two signals crossed. Give me just one."
    if words in ("who are you", "what is your name", "your name", "tell me about yourself"):
        return "talk", CAST[line][5]
    if phase == "echo":
        if words in ("one","two","three","zero"):
            return {"one":"whistle","two":"bell","three":"drum","zero":"stay"}[words], ""
        if len(sounds)==1 and re.fullmatch(
            r"(?:(?:i think |i believe )?(?:that was|it was|it's|it is|i heard|may heard|i remember hearing|i choose|i pick|the (?:first )?sound was) )?"
            r"(?:a |the )?(?:whistle|whistling|bells?|drums?)(?: please)?", words
        ):
            return sounds[0], ""
        if re.fullmatch(r"(please )?(let (her|ada) stay|leave (her|ada)( here)?|stay)",words):
            return "stay", ""
        if words in ("hint","help","repeat","restart","new game","start over","again"):
            return parse(words), ""
        intent = classify(words)
        if intent in REPLIES and not sounds and not names:
            return "talk", REPLIES[intent][0]
        return "talk", "The lines are gone. I need the sound you heard."
    if words in ("may","mae","ellis","iris"):
        return parse(words), ""
    if not line and re.search(r"\b(remember me|remember my voice|remember our last call|called before)\b", words):
        return "talk", REPLIES["memory"][0]
    if line and re.search(r"\b(hear|heard|sound|landmark|track|route|key|clue|noise)\b", words) and questions:
        return "repeat", ""
    if questions and not re.search(r"\b(connect|speak to|talk to|put me through|repeat|hint|help)\b",words):
        if re.search(r"\b(what do i do|how do i play|what next)\b",words):
            return "hint", ""
        if re.search(r"\b(who is|who's|where is|why|what happened to)\b",words) and re.search(r"\b(may|sister|train)\b",words) and not line:
            return "talk", "May is my little sister. Every midnight her train vanishes between two stations."
        intent = classify(words)
        if intent in REPLIES:
            return "talk", REPLIES[intent][([""] + LINES).index(line)]
        return "talk", "I can explain the lines. Say help, or tell me your choice."
    if phase == "route" and colors:
        if not re.fullmatch(r"(?:(?:i |we )?(?:choose|pick|send it down|let us take|set the points to|switch to|take|want|select|open|let's go with|would like to pick|go with) )?(?:the )?(red|blue|green)(?: track| line| route)?(?: please)?",words):
            return "talk", "Which track should I open?"
        return colors[0], ""
    if re.search(r"\b(restart|new game|start over)\b",words) and not re.fullmatch(r"(?:please )?(restart|new game|start over)(?: please)?",words):
        return "talk", "Say restart to clear your ticket."
    if words in ACTIONS:
        return words, ""
    words = re.sub(r"^may i ", "", words)
    if re.fullmatch(r"(please )?(help|help me|i need help)", words):
        return "hint", ""
    if re.search(r"\b(operator|ada)\b", words) and re.search(r"\b(connect|talk to|speak to|return to|back to|patch|put me through)\b", words) and "signal operator" not in words:
        # In the final choice, rewind means leaving Ada. Never infer that here.
        return ("rewind" if line else "talk"), ""
    if re.search(r"\b(connect|speak to|talk to|patch|put me through|call)\b", words):
        target = parse(words)
        if target in LINES:
            return target, ""
    intent = classify(words)
    if intent in REPLIES:
        return "talk", REPLIES[intent][([""] + LINES).index(line)]
    action = parse(words)
    if phase == "route" and action in COLORS and words not in ("four","five","six","blew","read track"):
        return "talk", "Which track should I open?"
    if action in COLORS + SOUNDS + ["stay", "restart"] and re.match(r"(why|what|how|is|should|would|could|if)\b", words):
        return "talk", "I need a definite choice before I move the points."
    if action == "talk" and intent:
        action = intent
    return action, ""


@dataclass
class Story:
    routes: list = field(default_factory=lambda: random.sample(COLORS, 3))
    target: int = field(default_factory=lambda: random.randrange(3))
    loop: int = 1
    plugged: str = ""
    clues: dict = field(default_factory=dict)
    signal: str | None = None
    heard: int = 0
    answer: str = ""
    narrator: str = ""
    won: bool = False
    last: str = OPENING

    routed: bool = False
    ending: str = ""
    mistakes: int = 0
    landmarks: list = field(default_factory=lambda: random.sample(PLACES, 3))

    @property
    def phase(self):
        if self.won:
            return "ending"
        if self.routed:
            return "echo"
        if len(self.clues) == 3 and not self.plugged:
            return "route"
        return "listen"

    def guide(self):
        if self.signal is not None:
            return wire.guide(self)
        if self.ending == wire.KEEPER:
            return wire.INVITE
        if self.won:
            return "Press nine for a new mystery."
        if self.routed:
            return FINAL
        if self.plugged:
            return "Zero to rewind. Seven repeats the clue."
        missing = [f"{name}, {i}" for i, name in enumerate(LINES, 1) if name not in self.clues]
        if missing:
            return "Try " + " or ".join(missing) + "."
        return "Match the sound to the route. Red is four, blue five, green six. Before switching, try saying compare red and blue."

    def evidence(self):
        sound = ["a " + name for name in SOUNDS]
        locations = PLACES
        # A second permutation prevents a fixed sound-to-landmark shortcut.
        order = self.landmarks
        return {
            "carriage": f"Ada? It's May. I'm tapping on the glass. I hear {sound[self.target]}. Remember the sound.",
            "tower": "Ellis, signal tower. Copy this key: " + ". ".join(
                f"{s} at the {order[i]}" for i, s in enumerate(sound)) + ".",
            "ledger": "Iris speaking. Night routes: " + ". ".join(
                f"{place} takes {self.routes[locations.index(place)]}" for place in locations) + "."
        }



    @property
    def solution(self):
        return self.routes[PLACES.index(self.landmarks[self.target])]

    def resolve_echo(self, action):
        if action in LINES:
            action = SOUNDS[LINES.index(action)]
        if action in ("rewind", "stay"):
            self.won = True
            self.ending = "The night keeper"
            return ("The train pulls away. May is home. I stay at the board. "
                    "Somewhere another telephone rings. Blackwater station, eleven fifty-nine. "
                    "" + wire.INVITE)
        if action == SOUNDS[self.target]:
            self.won = True
            self.ending = "The thirteenth chime"
            return (f"The {action}. That's what I heard the night I disappeared. "
                    "Twelve oh one. I can see May. She's holding two tickets. "
                    "One of them has my name on it. Thank you for remembering me. Press nine to play again.")
        if action in SOUNDS:
            self.mistakes += 1
            return "That sound is fading. Listen again. " + self.clues["carriage"] + " " + FINAL
        if action == "hint":
            return self.clues["carriage"] + " " + FINAL
        return FINAL

    def advance(self, action, aside=""):
        if action == "restart":
            self.__init__()
        elif self.signal is not None:
            self.last = wire.step(self, action)
        elif self.ending == wire.KEEPER and action == "wire":
            self.signal = ""
            self.last = "Ada here. Send a tune to the minute before we met. " + self.guide()
        elif action == "repeat":
            if self.plugged:
                self.last = self.clues[self.plugged] + " " + self.guide()
            return self.last
        elif self.won:
            return self.last
        elif action == "talk":
            if not aside:
                aside = "The wire crackled. Say that another way, or press eight for help."
            if not self.plugged and aside == REPLIES["memory"][0] and self.clues:
                last_name = CAST[next(k for k in LINES if k in self.clues)][0]
                aside = f"I forget your voice. But I wrote {last_name} beside a little drawing of a phone. Was that you? May would knock twice, then once."
            # A repeat always recovers the clue. Keep conversation turns short.
            self.last = aside if self.plugged else aside + " " + self.guide()
        elif self.routed:
            self.last = self.resolve_echo(action)
        elif action == "rewind":
            self.loop += 1
            self.plugged = ""
            echoes = ["Blackwater. Eleven fifty-nine. Have we spoken?",
                      "Blackwater. I knew you would call. How did I know that?",
                      "Your handwriting is on my desk. Three lines. One train."]
            if self.clues:
                self.last = echoes[len(self.clues) - 1] + " " + self.guide()
            else:
                self.last = OPENING
        elif action == "hint":
            self.last = "Match a sound to a place, then a track. Say nudge for a hint, or daily mystery for today’s puzzle. Star saves. Hash restores. " + self.guide()
        elif action in LINES and not self.plugged:
            self.plugged = action
            self.clues[action] = self.evidence()[action]
            self.last = self.clues[action] + " " + self.guide()
        elif action in COLORS and len(self.clues) == 3 and not self.plugged:
            if action == self.solution:
                self.routed = True
                self.last = f"The {action} points lock. Wait. There's a second ticket. " + FINAL
            else:
                self.mistakes += 1
                self.loop += 1
                self.last = "Empty rails. The clock slipped back. " + self.guide()
        elif self.plugged:
            self.last = "Only one patch per minute. " + self.guide()
        else:
            self.last = self.guide()
        return self.last


def crosscheck(game, text):
    """Answer bounded evidence questions without moving the points or revealing unseen facts."""
    if game.routed:
        return
    words = re.findall(r"[a-z]+", text.lower())
    if not words or words[0] not in {"where","what","does","is","which","did","would","was","can"}:
        return
    if set(words) & {"not","never","or","call","connect","patch","repeat","speak","talk","help","who"}:
        return
    groups = [[x for x in vocab if x in words] for vocab in (SOUNDS, PLACES, COLORS)]
    if max(map(len,groups))>1:
        return
    sounds, places, colors = groups
    if sounds and colors and not places:
        return "There are two links in that question. Ask where the sound came from first."
    if not (sounds or places or ('may' in words and ('hear' in words or 'heard' in words))):
        return
    if sounds and ('may' in words or game.plugged=='carriage') and not places and 'where' not in words:
        source='carriage'
    elif sounds:
        source='tower'
    elif places:
        source='ledger'
    else:
        source='carriage'
    if game.plugged and game.plugged!=source:
        return f"That's {CAST[source][0]}'s part of the story. Rewind and ask on line {LINES.index(source)+1}."
    if source not in game.clues:
        return f"I haven't heard that line yet. Call {CAST[source][0]} on {LINES.index(source)+1}."
    if source=='carriage':
        fact=SOUNDS[game.target]
        guess=sounds
        detail=("I heard" if game.plugged else "May heard")+f" a {fact} against the glass."
    elif source=='tower':
        fact=game.landmarks[SOUNDS.index(sounds[0])]
        guess=places
        detail=f"The {sounds[0]} carries from the {fact}."
    else:
        fact=game.routes[PLACES.index(places[0])]
        guess=colors
        detail=f"The {places[0]} is on the {fact} track."
    return (("Yes. " if guess[0]==fact else "No. ") if guess else "")+detail


def casebook(game, command):
    """Spoken clue chain. Never read a mapping before its witness was heard."""
    if command not in {"read my notes", "my notes", "recap", "what do we know",
                       "what have i learned", "catch me up", "walk me through it",
                       "what did i miss", "read the clues", "review my clues"}:
        return None
    if game.signal is not None or game.won:
        return game.guide()
    if game.routed:
        return "The train is safe. What sound did May hear? " + game.guide()
    if "carriage" not in game.clues:
        return "We need May's sound first. " + ("Zero to rewind, then one." if game.plugged else "Say carriage, or press one.")
    sound = SOUNDS[game.target]
    evidence = f"May heard a {sound}. "
    if "tower" not in game.clues:
        return evidence + ("Zero, then two for Ellis." if game.plugged else "Ask Ellis where it came from. Press two.")
    landmark = game.landmarks[game.target]
    evidence += f"Ellis places it at the {landmark}. "
    if "ledger" not in game.clues:
        return evidence + ("Zero, then three for Iris." if game.plugged else "Ask Iris for the ledger. Press three.")
    return evidence + ("Zero to rewind. " if game.plugged else "") + f"Which color did Iris give the {landmark}? Say red, blue or green."
