import json
from copy import deepcopy
from pathlib import Path

import models


def to_dict(
    changing_object: models.Game|models.Module|models.CrewMember
) -> dict[str, str | int | list[dict[str, str | int]]]:
    """Converts the given object into a json-savable dictionary, differentiataing between the possible Classes"""
    type_of_object: type = type(changing_object)
    dictionary_of_object: dict[str, str | int | list[dict[str, str | int]]] = {}
    if type_of_object == models.CrewMember:
        dictionary_of_object = {
            "name": changing_object.name,
            "role": changing_object.role,
            "health": changing_object.health,
            "energy": changing_object.energy,
        }
    elif type_of_object == models.Module: #Converts a Module into a dictionary
        dictionary_of_object = {
            "name": changing_object.name,
            "kind": changing_object.kind,
            "level": changing_object.level,
            "production_and_consumption": changing_object.production_and_consumption,
        }
    elif type_of_object == models.Game: #Converts a Game into a dictionary
        dictionary_of_object = {
            "day": changing_object.day,
            "resources": changing_object.resources,
            "crew": [to_dict(member) for member in changing_object.crew], #Iterates over the Members in the CrewList
            "modules": [to_dict(module) for module in changing_object.modules], #Iterates over the Modules in the Modulelist
            "event_log": changing_object.event_log,
            "max_days": changing_object.max_days,
        }
    return dictionary_of_object


def crewmember_from_dict(crewmember_data) -> models.CrewMember:
    """Coverts the dictionary entry of a crewmate back into an Object"""
    member: models.CrewMember = models.CrewMember(
        name=crewmember_data["name"],
        role=crewmember_data["role"],
        health=crewmember_data["health"],
        energy=crewmember_data["energy"],
    )
    return member


def module_from_dict(module_data) -> models.Module:
    """Coverts the dictionary entry of a module back into an Object"""
    module: models.Module = models.Module(
        name=module_data["name"],
        kind=module_data["kind"],
        level=module_data["level"],
        production_and_consumption=module_data["production_and_consumption"],
    )
    return module


def game_from_dict(game_data) -> models.Game:
    """Coverts the dictionary entry of a Game back into an Object"""
    game: models.Game = models.Game(
        day=game_data["day"],
        resources=game_data["resources"],
        event_log=game_data["event_log"],
        max_days=game_data["max_days"],
    )
    game.crew = [crewmember_from_dict(member) for member in game_data["crew"]]
    game.modules = [module_from_dict(module) for module in game_data["modules"]]
    return game


def save_game(game, file_path) -> None:
    """Saves the game into a file at the given Path"""
    path: Path = Path(file_path)
    saved_game: dict[str, str | int | list[dict[str, str | int]]] = to_dict(game)
    try:
        with path.open(mode="w", encoding="utf-8") as file:
            json.dump(saved_game, file)
    except OSError:
        print("Etwas ist beim Speichern schiefgelaufen!")
    except TypeError:
        print("Etwas ist beim Umwandeln der Daten schiefgelaufen!")


def load_game(file_path) -> models.Game:
    """Loads a saved Game from the given Path"""
    path: Path = Path(file_path)
    try:
        with path.open(mode="r", encoding="utf-8") as file:
            saved_game: dict = json.load(file)
            saved_game = deepcopy(saved_game)
        print("Die Datei wurde geladen!")
        return game_from_dict(saved_game)
    except FileNotFoundError:
        print("Die angegebene Datei existiert nicht!")
    except json.JSONDecodeError:
        print("Die Datei konnte nicht gelesen werden!")
    return models.Game()


def get_user_input_first() -> int:
    """Gets the first User input determening whether a new Game is created or an old loaded. Only returns a valid Input"""
    user_input: int = None
    while user_input not in [0, 1, 2]:
        try:
            user_input = int(input())
        except ValueError:
            print("Dies ist keine valide Eingabe!")
    return user_input


def get_user_input(game) -> str:
    """Gets the roundly User input determening the next action. Only returns a valid Input"""
    user_input: str = "None"
    while user_input.upper() not in ["", "S", "E", "P", "L", "Q"]:
        if game.day == 0:
            user_input = input(
                "Taste ⏎: nächste Runde ausführen\nS: Status anzeigen (Ressourcen, Crew, Module)\nE: Ereignis-Log ausgeben\nP: Spielstand speichern\nL: Spielstand laden\nQ: Programm beenden \nAuswahl: "
            )
        else:
            user_input = input(
                "⏎: nächste Runde\nS: Status\nE: Ereignis-Log\nP: Speichern\nL: Laden\nQ: Beenden\nAuswahl: "
            )

    return user_input


def clear_console() -> None:
    """Pseudo clears the console"""
    print("\n\n\n\n\n\n")
