from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.shortcuts import choice
from prompt_toolkit import prompt



def multi_choice(choices: list[str], msg: str) -> int:
    """Takes in a list of choices and returns the index of the selected choice"""
    choice_tuples = []

    for i in range(len(choices)):
        choice_tuples.append((i, choices[i]))
    
    result = choice(
        message=msg,
        options=choice_tuples
    )
    print() # This space is good.

    return result


def get_user_chat_message():
    user_message = prompt(HTML("<ansigreen>[You]</ansigreen>\n"))
    return {"role": "user", "content": user_message}