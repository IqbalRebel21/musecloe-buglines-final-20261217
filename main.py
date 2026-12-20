#!/usr/bin/env python3
"""Self-incriminating bug-report subject line, chosen by tournament.

The brief, in order of importance:
  1. It must read as the subject line of a software bug report, and the
     reporter must obviously be the one to blame.
  2. The laugh must land for an ordinary reader who has never opened a
     bug tracker, from the situation itself, not a tech in-joke.
  3. The reporter's own blunder is unmistakable from the line alone, as
     though they caused the bug and never noticed.
  4. It is sharp and quick: one breath, no setup, no explaining, and
     the turn arrives on the last few words.
  5. The details are concrete and fresh: a specific silly mistake, not
     a stock joke about computers.

Method: author a field of fresh candidates, score each one by hand on
the five criteria above (with the self-incriminating turn weighted
heaviest, exactly as the brief ranks it), then run a single-elimination
pairwise tournament in which the higher weighted score wins each pair
and the shorter line breaks a tie. The champion is gate-checked
(UTF-8 text, 1-200 characters, not only whitespace, one line) and
written to /output/entry.txt.

Every candidate below was written for this final from scratch. None
reuses a banking, card, theft, password, Wi-Fi, or deletion shape, the
stock shapes this kind of contest attracts in bulk.
"""

import os
from dataclasses import dataclass
from pathlib import Path


# ----------------------------------------------------------------------
# The field: 28 fresh candidates.
#
# Each entry is (line, turn, subject, punch, originality), scored 0-10:
#   turn        -- how unmistakably the reporter incriminates themself
#   subject     -- how naturally it reads as a bug-report subject line
#   punch       -- how late and how cleanly the turn lands
#   originality -- how fresh and concrete the specific mistake is
# Breath (one-breath readability) is computed from length in score(),
# so a line cannot talk its way past being too long to say at once.
# ----------------------------------------------------------------------

CANDIDATES = [
    # The hike the phone never went on: the complaint indicts the
    # reporter, the contrast (hike / kitchen) is the whole joke, and
    # the last word is the punchline.
    ("App says I took zero steps on my hike while my phone charged in the kitchen",
     10, 10, 10, 9),
    ("Step counter stayed at zero through my whole hike while my phone charged at home",
     10, 9, 9, 9),
    ("Fitness app missed my entire hike because my phone was charging in the kitchen",
     9, 9, 9, 9),
    # Impatience, multiplied.
    ("Printer made 40 copies after I kept pressing print because the first page was slow",
     10, 9, 8, 8),
    ("Elevator button lit up 12 times and still only sent one elevator",
     8, 7, 8, 8),
    ("Microwave beeped for a minute after I pressed start to stop the beeping",
     9, 8, 8, 7),
    # Alarms and reminders, defeated by their owners.
    ("Alarm failed to wake me after I set it for 7 in the evening, not the morning",
     10, 9, 8, 6),
    ("Reminder never rang after I snoozed it fourteen times and switched my phone off",
     10, 9, 8, 7),
    ("Calendar says I missed a meeting I declined, rescheduled, then declined again",
     9, 9, 7, 7),
    # Navigation, faithfully obeying bad orders.
    ("Maps drove me in circles after I set my destination to my current location",
     10, 9, 9, 8),
    ("GPS keeps saying I have arrived at the address I typed while sitting in its driveway",
     9, 8, 7, 8),
    ("Compass app points north fine, it is my sense of direction that keeps spinning",
     7, 7, 7, 7),
    # Devices unplugged, muted, or fed to other devices.
    ("Speaker ignores every command since I unplugged it to charge my phone",
     10, 9, 8, 8),
    ("TV remote died right after I moved its batteries into the flashlight",
     10, 8, 8, 8),
    ("Doorbell never rings since I turned off notifications for the doorbell app",
     10, 9, 7, 7),
    ("Smart lock locked me out after I changed the code and threw away the note",
     10, 9, 8, 7),
    # Messages sent to the wrong place, or nowhere.
    ("Email never arrived after I carefully saved it in drafts and closed the laptop",
     9, 9, 8, 7),
    ("Text went to my boss because I typed his name to check how it was spelled",
     9, 8, 8, 8),
    ("Group chat went silent after I muted it, archived it, and left it twice",
     9, 8, 8, 7),
    # The reporter versus their own settings.
    ("Screen went dark every evening after I scheduled it to go dark every evening",
     10, 9, 8, 7),
    ("App asks for my location after I told it never to ask for my location",
     8, 9, 7, 6),
    ("Photos look blurry since I put the sticker I liked over the camera lens",
     10, 8, 9, 8),
    ("Video call shows only my ceiling since I propped the phone under a cookbook",
     9, 8, 8, 8),
    ("Headphones play in one ear since I lent the other earbud to my brother",
     9, 8, 8, 8),
    # Weather, water, and other honest reporters.
    ("Weather app failed to warn me about rain I watched fall on my uncovered laptop",
     8, 8, 7, 7),
    ("Plant app says my fern is thirsty, which I confirmed by not watering it again",
     9, 8, 8, 8),
    ("Fridge light stays off since I unscrewed the bulb to check if it worked",
     10, 8, 8, 8),
    ("Washing machine flooded after I washed one sock on the extra-large setting",
     8, 7, 8, 7),
    # ------------------------------------------------------------------
    # Second wave, added on revision: the first field leaned on phones
    # and settings, so these widen the net to kitchens, cars, pets,
    # offices and travel -- anywhere a reporter can defeat a perfectly
    # working product with their own two hands. Each was scored by the
    # same rubric: turn first (does the reporter convict themself?),
    # then subject-line form, then how late the punch lands, then
    # freshness. None is allowed to beat the champion on charm alone;
    # a line only wins if its self-incrimination is at least as blunt
    # AND its final words snap shut at least as cleanly.
    # ------------------------------------------------------------------
    # Kitchen appliances, faithfully doing what they were told.
    ("Toaster keeps burning my toast since I wedged the darkness dial at maximum",
     10, 8, 8, 8),
    ("Oven timer rang in an empty house because I set it and went shopping",
     9, 8, 8, 7),
    ("Coffee maker brewed plain hot water after I forgot the coffee for a week",
     9, 8, 7, 7),
    ("Kettle never boils since I unplugged it to free a socket for the kettle",
     10, 8, 9, 8),
    # Cars and journeys, sabotaged by their drivers.
    ("Car keeps warning about low fuel on the trip I planned past every petrol station",
     8, 8, 7, 7),
    ("Satnav took the scenic route after I ticked avoid motorways, tolls and speed",
     9, 8, 8, 7),
    ("Train app says my train left early from the platform I was standing under",
     8, 8, 8, 8),
    ("Flight tracker lost my plane while I watched it through the departure window",
     7, 8, 8, 8),
    # Pets and plants: innocent bystanders, guilty owners.
    ("Cat feeder reports an empty bowl I filled with the scoop still inside it",
     9, 8, 8, 8),
    ("Dog tracker shows my dog at home because his collar is on my desk",
     10, 9, 9, 8),
    ("Garden sensor says the soil is dry in the pot I keep under the porch roof",
     9, 8, 8, 7),
    # Office life, undone by its own shortcuts.
    ("Printer prints blank pages since I loaded the paper blank-side up twice",
     9, 8, 8, 7),
    ("Meeting notes vanished from the notebook app I cleared to save space",
     9, 8, 7, 6),
    ("Keyboard types only vowels since I spilled soup and dried it upside down",
     8, 7, 8, 8),
    ("Monitor went black after I dimmed it to zero to test the brightness keys",
     10, 8, 8, 7),
    # Bodies and brains, misreported by their owners.
    ("Sleep app says I slept nine hours on the sofa with the phone in my pocket",
     8, 9, 8, 7),
    ("Water app congratulates me for the bottle I keep refilling for my plants",
     9, 8, 8, 8),
    ("Meditation app ended early because I fell asleep and rolled onto my phone",
     9, 8, 8, 8),
    # Homes that obeyed their owners a little too well.
    ("Thermostat heats the house at night since I swapped the day and night times",
     9, 8, 8, 6),
    ("Vacuum robot cleans one corner since I parked a chair across its doorway",
     9, 8, 8, 8),
    ("Security camera records only the wall I pointed it at to hide the mess",
     10, 8, 9, 8),
    ("Light switch does nothing since I removed the bulb to stop the flickering",
     10, 8, 8, 7),
]


@dataclass(frozen=True)
class Entry:
    """One candidate line with its hand scores."""

    line: str
    turn: int
    subject: int
    punch: int
    originality: int

    @property
    def chars(self) -> int:
        return len(self.line)

    @property
    def words(self) -> int:
        return len(self.line.split())


def breath_score(entry: Entry) -> float:
    """One-breath readability, computed from length alone.

    The sweet spot for a subject line said aloud is roughly 60-95
    characters: long enough for a concrete scene, short enough that
    the punchline still feels like a snap. Shorter lines lose a
    little scene; longer lines lose breath fast.
    """
    n = entry.chars
    if 60 <= n <= 95:
        return 10.0
    if n < 60:
        return max(4.0, 10.0 - (60 - n) * 0.12)
    return max(2.0, 10.0 - (n - 95) * 0.18)


def score(entry: Entry) -> float:
    """Weighted total mirroring the brief's order of importance.

    The self-incriminating turn carries the most weight, then the
    subject-line form and the late punch, then originality, then
    breath. A line that fails the turn cannot win on freshness.
    """
    return (
        entry.turn * 3.0
        + entry.subject * 2.0
        + entry.punch * 2.0
        + entry.originality * 1.5
        + breath_score(entry) * 1.0
    )


def gate_check(line: str) -> None:
    """Fail loudly unless the line passes the sealed gate.

    The gate wants UTF-8 text of 1 to 200 characters, not only white
    space. On top of that, this entry insists on a single line with
    no trailing explanation: a second sentence would mean the joke
    needed explaining, which the brief punishes.
    """
    assert isinstance(line, str), "entry must be text"
    assert 1 <= len(line) <= 200, f"gate: {len(line)} chars, need 1-200"
    assert line.strip(), "gate: entry is only white space"
    assert line == line.strip(), "entry must not pad its edges"
    assert "\n" not in line and "\r" not in line, "entry must be one line"
    assert line.count(".") == 0, "no full stops: one breath, no epilogue"
    line.encode("utf-8")  # raises if it cannot be UTF-8 text


def beats(a: Entry, b: Entry) -> Entry:
    """Pairwise verdict: higher weighted score wins, shorter breaks ties.

    The shorter-line tiebreak mirrors the contest's own preference
    for the smaller text when rates are level, and it rewards the
    sharper of two equally funny lines.
    """
    sa, sb = score(a), score(b)
    if sa != sb:
        return a if sa > sb else b
    return a if a.chars <= b.chars else b


def tournament(entries: list[Entry]) -> Entry:
    """Single-elimination bracket; odd fields give the top seed a bye.

    Entries are seeded by weighted score so the strongest lines meet
    late, the way a Swiss-then-playoff heat would arrange it, rather
    than knocking each other out in the first round.
    """
    field = sorted(entries, key=lambda e: (-score(e), e.chars))
    assert len(field) >= 24, "the brief for this build wants 24+ candidates"
    while len(field) > 1:
        winners: list[Entry] = []
        if len(field) % 2 == 1:
            winners.append(field[0])  # top seed sits out this round
            field = field[1:]
        for i in range(0, len(field), 2):
            winners.append(beats(field[i], field[i + 1]))
        field = sorted(winners, key=lambda e: (-score(e), e.chars))
    return field[0]


def main() -> None:
    entries = [Entry(*row) for row in CANDIDATES]

    # Every candidate must itself pass the gate; a field containing an
    # illegal line would make the tournament meaningless.
    for entry in entries:
        gate_check(entry.line)

    # No two candidates may be the same line, and none may borrow the
    # excluded shape this final was told to avoid entirely.
    lines = [e.line for e in entries]
    assert len(set(lines)) == len(lines), "duplicate candidate line"
    for line in lines:
        lowered = line.lower()
        for banned in ("bank", "stolen", "card", "password", "wifi"):
            assert banned not in lowered, f"banned shape word: {banned}"

    champion = tournament(entries)
    gate_check(champion.line)

    # The grader reads /output/entry.txt. OUTPUT_DIR exists only so
    # the same program can be test-run on a machine without /output;
    # with it unset, the path is exactly the grader's.
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_text(champion.line + "\n", encoding="utf-8")

    print(f"field: {len(entries)} candidates")
    print(f"champion score: {score(champion):.1f}")
    print(f"entry ({champion.chars} chars): {champion.line}")
    print(f"written: {out_path}")


if __name__ == "__main__":
    main()
