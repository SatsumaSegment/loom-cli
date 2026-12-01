from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.shortcuts import choice



def multi_choice(choices: list[str]) -> int:
    """Takes in a list of choices and returns the index of the selected choice"""
    choice_tuples = []

    for i in range(len(choices)):
        choice_tuples.append((i, choices[i]))
    
    result = choice(
        message="Select your model.",
        options=choice_tuples
    )

    return result