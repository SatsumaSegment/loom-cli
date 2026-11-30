from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.shortcuts import choice



def multi_choice(choices: list[str]) -> int:
    """Takes in a list of choices and returns the index of the selected choice"""
    choice_tuples = []

    i = 0
    for choice in choices:
        choice_tuples.append((i, choice))
        i += 1
    
    result = choice(
        message="Select your model.",
        options=choices
    )

    return result