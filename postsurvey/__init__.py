from otree.api import *
from markupsafe import Markup

doc = """
Your app description
"""


class C(BaseConstants):
    NAME_IN_URL = 'postsurvey'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    q1a = models.LongStringField(
        label = Markup("(a) Please explain how you were making your choices of the <em>list price</em> (first choice)."),
    )
    q1b = models.LongStringField(
        label = Markup("(b) Please explain how you were making your choices of the <em>discount</em> (when you had a chance to make it)."),
    )
    q2 = models.LongStringField(
        label = Markup("In regards to your answer to (a) above, did <em>how you were making your choices</em> change over the course of the experiment in any way, and if so how? "),
    )
    q3 = models.LongStringField(
        label = Markup("In regards to your answer to (b) above, did <em>how you were making your choices</em> change over the course of the experiment in any way, and if so how?"),
    )
    q4 = models.IntegerField(
        choices = [
            [1, "1 - no thought at all"], 
            [2, "2"], 
            [3, "3"], 
            [4, "4"], 
            [5, "5"], 
            [6, "6"], 
            [7, "7 - a great deal of thought"]],
        label = Markup("On a scale of 1 to 7, how much <em>thought</em> did you put into the choices you made in the experiment today, where 1 means no thought at all, and 7 indicates a great deal of thought?"),
        widget = widgets.RadioSelect,
    )
    q5 = models.IntegerField(
        choices = [
            [1, "1 - no effort at all"],
            [2, "2"], 
            [3, "3"], 
            [4, "4"], 
            [5, "5"], 
            [6, "6"],
            [7, "7 - a great deal of effort"]],
        label = Markup("On a scale of 1 to 7, how much <em>effort</em> did you put into the choices you made in the experiment today, where 1 means no effort at all, and 7 indicates a great deal of effort?"),
        widget = widgets.RadioSelect,
    )
    q6 = models.IntegerField(
        choices = [
            [1, Markup("1 - my earnings would have been the <em>same</em> regardless of effort/thought")],
            [2, "2"], 
            [3, "3"], 
            [4, "4"], 
            [5, "5"], 
            [6, "6"],
            [7, Markup("7 - my earnings would have been <em>a lot greater</em> had you put a lot of effort/thought")]],
        label = Markup("On a scale of 1 to 7, how much do you think your earnings for participating in today’s experiment would have increased if you put a great deal of effort and thought into the choices you made compared to no effort or thought at all, where 1 means your payoffs would have been the same no matter how little or much effort and thought you put into your choices, and 7 means you believe your earnings would have been a lot greater had you put a lot of effort and thought into your decisions?"),
        widget = widgets.RadioSelect,
    )
    demo1 = models.StringField(
        choices = [
            "Male",
            "Female",
            "Non-binary",
            "Other",
            "Prefer not to answer",
        ],
        label = Markup("With what gender do you identify most with?"),
        widget = widgets.RadioSelect,
    )
    demo2 = models.StringField(
        choices = [
            "Your answer:",
            "Prefer not to answer",
        ],
        label = Markup("What is your country of birth?"),
        widget = widgets.RadioSelect,
    )
    demo2_tb = models.StringField(blank=True)
    demo3 = models.StringField(
        choices = [
            "Christian: Catholic",
            "Christian: other",
            "Muslim",
            "Hindu",
            "Buddhist ",
            "Jewish",
            "Other:",
            "Agnostic ",
            "Non-religious",
            "Prefer not to answer",
        ],
        label = Markup("What is your religion?"),
        widget = widgets.RadioSelect,
    )
    demo3_tb = models.StringField(blank=True)
    demo4 = models.StringField(
        choices = [
            "Your answer:",
            "Prefer not to answer",
        ],
        label = Markup("What degree/program are you currently enrolled in at university? (i.e., degree and major)"),
        widget = widgets.RadioSelect,
    )
    demo4_tb = models.StringField(blank=True)
    demo5 = models.StringField(
        choices = [
            "First",
            "Second",
            "Third",
            "Fourth",
            "Fifth or more",
        ],
        label = Markup("In what year of your degree are you currently?"),
        widget = widgets.RadioSelect,
    )

# PAGES
class questions(Page):
    
    form_model = "player"
    form_fields = ["q1a", "q1b", "q2", "q3", "q4", "q5", "q6"]

class demographics(Page):
    form_model = "player"
    form_fields = ["demo1", "demo2", "demo2_tb", "demo3", "demo3_tb", "demo4", "demo4_tb", "demo5"]


page_sequence = [questions, demographics]
