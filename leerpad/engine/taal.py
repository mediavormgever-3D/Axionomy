# SPDX-License-Identifier: GPL-3.0-or-later
"""Taal van de interface (D-63). Nederlands is de brontaal: T("Verder") geeft de vertaling.

De teksten van de lessen staan per hoofdstuk in teksten.<taal>.yaml; hier staat alleen wat de motor
en de leerpadbalk zelf zeggen. Zonder bpy, zodat de validator en de tests dit overal kunnen gebruiken.
"""

TALEN = {"nl": "Nederlands", "en": "English"}

_huidig = "nl"

EN = {
    # Leerpadbalk
    "Fout in de lessen": "Error in the lessons",
    "Hoofdstukken": "Chapters",
    "Stap {} van {}": "Step {} of {}",
    "Demo overslaan": "Skip Demo",
    "Terug naar leerpad": "Back to Path",
    "Verder": "Next",
    "Beginbeeld": "Start View",
    "Hint": "Hint",
    "Herhaal uitleg": "Repeat",
    "Reset stap": "Reset Step",
    "Vorig hoofdstuk": "Previous Chapter",
    "Bekijk demo": "Watch Demo",
    "Herhaling en verdieping": "Review and Explore",
    "Herhaling": "Review",
    "Verdieping (opent in je browser)": "Explore (opens in your browser)",
    "Vrij spelen": "Free Play",
    "Voortgangskaart": "Progress Card",
    # Feedback in een testversie (D-78)
    "Feedback": "Feedback",
    "Opmerking maken": "Write a Comment",
    "Feedback versturen ({})": "Send Feedback ({})",
    "Map met feedback openen": "Open Feedback Folder",
    "Iets werkt niet": "Something is broken",
    "Onduidelijk": "Unclear",
    "Idee": "Idea",
    "Anders": "Other",
    "Bewaar": "Save",
    "Wat wil je kwijt? Hoofdstuk, stap en een schermafdruk gaan vanzelf mee.":
        "What do you want to tell us? The chapter, the step and a screenshot are added automatically.",
    "Daarna: Feedback, Feedback versturen. Dan krijg je één zip om te mailen.":
        "Afterwards: Feedback, Send Feedback. That gives you one zip file to email.",
    "Feedback bewaard ({} klaar om te versturen).": "Feedback saved ({} ready to send).",
    "Klaar: {}. Mail dit bestand naar je docent.": "Done: {}. Email this file to your teacher.",
    "Schrijf op wat je opvalt. Hoofdstuk, stap en een schermafdruk gaan vanzelf mee":
        "Write down what you notice. The chapter, the step and a screenshot are added automatically",
    "Maak één zip van alle opmerkingen en open de map. Mail die zip naar je docent":
        "Put all comments into one zip file and open the folder. Email that zip to your teacher",
    "Open de map Afbeeldingen, Axionomy, Feedback": "Open the folder Pictures, Axionomy, Feedback",
    # Uitleg bij de knoppen
    "Ga naar de volgende stap": "Go to the next step",
    "Zet het beeld terug zoals het was bij het begin (handig als je verdwaald bent)":
        "Put the view back as it was at the start (handy if you are lost)",
    "Een extra tip voor deze stap": "An extra tip for this step",
    "Laat de uitleg van deze stap nog een keer zien en horen": "Show and play the explanation of this step again",
    "Zet de scene terug zoals die was bij het begin van deze stap": "Put the scene back as it was at the start of this step",
    "Ga terug naar het vorige hoofdstuk; wat je al kon, blijft open": "Go back to the previous chapter; what you already learned stays available",
    "Sla de demo over en begin met het hoofdstuk (of druk op Esc)": "Skip the demo and start the chapter (or press Esc)",
    "Bekijk de demo van dit hoofdstuk nog een keer": "Watch the demo of this chapter again",
    "Probeer vrij uit wat je tot nu toe hebt geleerd, zonder opdrachten": "Freely try out what you have learned so far, without tasks",
    "Ga verder waar je was": "Continue where you were",
    "Doe dit stuk nog een keer": "Do this part again",
    "Ga naar dit hoofdstuk, met precies de knoppen die je daar hoort te kennen. Je voortgang blijft bewaard":
        "Go to this chapter, with exactly the buttons you should know there. Your progress is kept",
    "Maak een afbeelding van je voortgang om in Canvas in te leveren; de map gaat open":
        "Make an image of your progress to hand in on Canvas; the folder opens",
    "Kies de taal van de uitleg en de knoppen": "Choose the language of the explanations and the buttons",
    # Eerste start
    "Welkom bij {}": "Welcome to {}",
    "Hoe heet je? Je naam komt op je voortgangskaart.": "What is your name? It goes on your progress card.",
    "Je hebt een muis met scrollwiel nodig.": "You need a mouse with a scroll wheel.",
    # Ondertitels en meldingen
    "Goed zo!": "Well done!",
    "Hint: ": "Hint: ",
    " · stap {} van {}": " · step {} of {}",
    "Voortgang opslaan lukte niet: {}": "Saving your progress failed: {}",
    "Lessen inlezen mislukt: {}": "Reading the lessons failed: {}",
    "Er zit een fout in de lessen; vraag je docent om hulp.": "There is an error in the lessons; ask your teacher for help.",
    "Je hebt alle hoofdstukken gedaan. Knap werk!": "You have done all the chapters. Great work!",
    "Je voortgangskaart staat in je map Afbeeldingen.": "Your progress card is in your Pictures folder.",
    "Voortgangskaart maken lukte niet: {}": "Making the progress card failed: {}",
    "Er klopt iets niet meer in de scene. Klik op Reset stap om deze stap opnieuw te doen.":
        "Something in the scene is no longer right. Click Reset Step to do this step again.",
    "Vrij spelen: probeer alles uit wat je tot nu toe hebt geleerd.": "Free play: try out everything you have learned so far.",
    "Klik op Terug naar leerpad als je verder wilt.": "Click Back to Path when you want to continue.",
    "Interne fout: {}": "Internal error: {}",
    # Verdieping
    "Verdieping": "Explore",
    "Meer gereedschap": "More Tools",
    "Workflow": "Workflow",
    "Best practice": "Best Practice",
    "Inspiratie": "Inspiration",
    "Ga dieper op dit onderwerp in. Je voortgang en je scene blijven bewaard, en je kunt altijd terug":
        "Go deeper into this topic. Your progress and your scene are kept, and you can always go back",
    "Deze verdieping is klaar. Probeer gerust nog iets uit in deze scene.": "This part is done. Feel free to try more in this scene.",
    # Creatieve opdracht
    "creatieve opdracht": "creative task",
    "Geef me een tip": "Give Me a Tip",
    "Herhaal opdracht": "Repeat Task",
    "Volgend hoofdstuk": "Next Chapter",
    "Kijk wat er al staat en krijg een tip. Dit telt niet mee voor je voortgang":
        "Check what is already there and get a tip. This does not count towards your progress",
    "Ga verder met het volgende hoofdstuk. Je werk wordt bewaard in Afbeeldingen, map Eigen werk":
        "Go on to the next chapter. Your work is saved in Pictures, folder Eigen werk",
    "Tip: ": "Tip: ",
    "De computer kan het mis hebben. Jij beslist.": "The computer can be wrong. You decide.",
    "Maak eerst af waar je mee bezig bent; druk dan nog een keer.": "Finish what you are doing first, then press again.",
    "Er is nu te weinig geheugen vrij om naar je werk te kijken. Kijk daarom zelf:":
        "There is too little free memory right now to look at your work. So check it yourself:",
    "Kijken naar je werk lukte nu niet. Kijk daarom zelf:": "Looking at your work did not work this time. So check it yourself:",
    "Ik maak me klaar om naar je werk te kijken. Je kunt gewoon doorwerken.":
        "Getting ready to look at your work. You can keep working.",
    "Ik kijk naar je werk vanuit jouw kijkrichting ({} van {}). Je kunt gewoon doorwerken.":
        "Looking at your work from your viewing direction ({} of {}). You can keep working.",
    "Je voortgang was beschadigd; de vorige versie is teruggezet.": "Your progress was damaged; the previous version has been restored.",
    "Je voortgang kon niet worden gelezen; je begint opnieuw. Het oude bestand is bewaard.":
        "Your progress could not be read; you are starting over. The old file has been kept.",
    # Voortgangskaart
    "{} · voortgangskaart": "{} · progress card",
    "(naam onbekend)": "(name unknown)",
    "voltooid": "completed",
    "bezig: {} van {} stappen": "in progress: {} of {} steps",
    "Nog geen eindopdracht gemaakt": "Final task not done yet",
    "Leerdoel": "Goal",
    "Tijd": "Time",
    "Stappen": "Steps",
    "Hints": "Hints",
    "Resets": "Resets",
    "{} van {}": "{} of {}",
    "minder dan een minuut": "less than a minute",
}


def zet(taal):
    global _huidig
    _huidig = taal if taal in TALEN else "nl"


def huidig():
    return _huidig


def T(tekst):
    """De vertaling van een Nederlandse interface-tekst; onbekend blijft zoals het is."""
    return EN.get(tekst, tekst) if _huidig == "en" else tekst
