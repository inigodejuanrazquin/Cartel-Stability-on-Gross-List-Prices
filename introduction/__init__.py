from otree.api import *

doc = """
Questionnaire after the main experiment
"""


class Constants(BaseConstants):
    name_in_url = 'intro'
    players_per_group = None
    num_rounds = 1


class Subsession(BaseSubsession):
    pass

class Group(BaseGroup):
    pass

class Player(BasePlayer):
    pass

class Introduction(Page):
    pass

class Example(Page):
    pass

class Warning(Page):
    pass

page_sequence = [Introduction, Example, Warning]