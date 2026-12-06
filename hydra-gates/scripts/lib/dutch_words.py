#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
"""
Curated Dutch word lists for the i18n-dutch-key and dutch-identifier gates.

ADR-137 Decisions 7 and 8: UI keys, identifiers and comments are English.
These lists decide when a string or a name "is Dutch". They are curated, not
a dictionary, and every entry obeys one rule: it is NOT also an English word
or a common English token. `van`, `met`, `die`, `is`, `in`, `op`, `over`,
`was`, `per`, `door`, `taken`, `datum`, `burgers`, `agenda`, `dossier` and
`status` are left out on purpose, because a key such as "Met", "Over budget"
or "Taken by" is English. `de` is left out as the particle of Dutch names
("e.g. Roos de Vries"), and `catalogi` as part of the product name Open
Catalogi.

STOPWORDS are function words. A string that contains one reads as a Dutch
sentence. VOCABULARY is the Dutch domain and UI vocabulary the fleet actually
used as keys and names (measured on the fleet in 2026-12): it catches the
single-word key, "Besluiten", that no stopword list sees.

ALLOWED holds the exceptions of ADR-137 Decision 8 that apply everywhere:
standard-mandated ZGW, StUF and BRP names (exceptions 1 and 2) and Dutch legal
terms (exception 4). Frozen slugs (exception 3) are per app and live in the
app's own allow file.
"""

import re

STOPWORDS = frozenset("""
het een niet geen deze dit dat wordt worden werd zijn heeft hebben
naar bij uit voor nog ook maar wel kan kunnen moet moeten mogen
alle alles iets niets wie waar wanneer waarom welke welk
je jouw jij uw wij onze ons zij hun mij mijn
aan zonder tussen tegen onder boven achter naast tijdens
omdat zodat terwijl indien wanneer zal zullen zou zouden willen gaat gaan
eerst daarna hier daar er nooit altijd vandaag morgen gisteren
""".split())

VOCABULARY = frozenset("""
aanmaken toevoegen opslaan annuleren verwijderen bewerken wijzigen zoeken
sluiten openen bevestigen versturen verzenden indienen goedkeuren afwijzen
terug volgende vorige ja nee welkom bezig mislukt gelukt opgeslagen
verwijderd bijgewerkt aangemaakt ongeldig verplicht onbekend leeg
instellingen overzicht gebruiker gebruikers medewerker medewerkers afdeling
naam titel omschrijving beschrijving toelichting opmerking opmerkingen
bijlage bijlagen documenten bestand bestanden taak melding meldingen bericht berichten
klant klanten contactpersoon contactpersonen organisatie organisaties
vergadering vergaderingen besluit besluiten besluitvorming aanvraag aanvragen verzoek verzoeken termijn termijnen behandelaar
inwoner inwoners gemeente gemeenten provincie
begroting factuur facturen betaling betalingen kosten bedrag bedragen
rapportage rapportages rapporten publicatie publicaties
catalogus archief archiveren vernietigen bewaartermijn
registratie registraties inschrijving inschrijvingen
leerling leerlingen docenten cursus cursussen opleiding opleidingen
verlof ziekmelding salaris werknemer werknemers werkgever
zaak zaken zaaktype zaaktypen besluittype resultaat resultaten
eigenschap eigenschappen behandeling afhandeling afgehandeld
lopend lopende afgerond afgesloten gesloten nieuw nieuwe actief
huidige eigen gegevens instelling beheer beheerder
""".split())

# ADR-137 Decision 8, exceptions 1, 2 and 4. Lower-case words; an identifier
# word in this set is never counted as Dutch.
ZGW_STANDARD = frozenset("""
zaak zaken zaaktype zaaktypen zaakobject zaakinformatieobject hoofdzaak deelzaak
besluit besluiten besluittype besluitinformatieobject
informatieobject informatieobjecttype enkelvoudiginformatieobject
catalogus catalogi rol roltype resultaat resultaattype statustype
eigenschap eigenschappen zaakeigenschap klantcontact verzending gebruiksrechten
bronorganisatie verantwoordelijke verantwoordelijkeorganisatie identificatie
omschrijving toelichting archiefnominatie archiefactiedatum archiefstatus
startdatum einddatum registratiedatum publicatiedatum betrokkene betrokkenetype
vertrouwelijkheidaanduiding bewaartermijn selectielijst procestype
ingeschrevenpersoon burgerservicenummer geslachtsnaam voornamen voorvoegsel
geboortedatum verblijfplaats huisnummer postcode woonplaats
""".split())

LEGAL_TERMS = frozenset("""
cao bbv awb woo wob wmo iwmo wkb wabo omgevingswet jeugdwet participatiewet
avg bag brp bsn kvk btw tmlo mdto vth bopa wkpb
""".split())

ALLOWED = ZGW_STANDARD | LEGAL_TERMS

# A UI key: placeholders and interpolations are not words.
_PLACEHOLDER = re.compile(r"\{\{?[^{}]*\}?\}|%(?:\d+\$)?[sdnf]|%n|<[^>]+>")
_WORD = re.compile(r"[A-Za-zÀ-ÿ]+(?:[-'][A-Za-zÀ-ÿ]+)*")


def key_words(text):
    """
    The lower-case words of a UI key, placeholders and acronyms removed.

    :param text: the key.
    :return: list of words.
    """
    words = _WORD.findall(_PLACEHOLDER.sub(" ", text))
    # An all-capitals token is an acronym or a code ("NL or DE"), not a word.
    return [w.lower() for w in words if not (len(w) > 1 and w.isupper())]


def dutch_words_in_key(text):
    """
    The Dutch words a UI key contains.

    :param text: the key.
    :return: sorted list of the words that mark it Dutch; empty means English.
    """
    hits = set()
    for word in key_words(text):
        if word in STOPWORDS or word in VOCABULARY:
            hits.add(word)
    return sorted(hits)


_CAMEL = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")


def identifier_words(name):
    """
    Split an identifier into lower-case words (camelCase, PascalCase, snake, kebab).

    :param name: the identifier.
    :return: list of words.
    """
    words = []
    for part in re.split(r"[_\-$]+", name):
        words.extend(w.lower() for w in _CAMEL.findall(part) if not w.isdigit())
    return words
