from os import environ

SESSION_CONFIGS = [
    dict(
        name = "Duopoly",
        app_sequence = ["introduction", "main_part", "postsurvey", "summary"],
        num_demo_participants = 2,
    ),
    dict(
        name = "test_survey",
        app_sequence = ["postsurvey"],
        num_demo_participants = 1,
    )
]

# if you set a property in SESSION_CONFIG_DEFAULTS, it will be inherited by all configs
# in SESSION_CONFIGS, except those that explicitly override it.
# the session config can be accessed from methods in your apps as self.session.config,
# e.g. self.session.config['participation_fee']

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point = 1.00,
    participation_fee = 10,
    doc = "",
    num_rounds_part_1 = 3, # Block 1 number of rounds
    allow_chat = True, # Allow communication in Block 2
    num_rounds_part_2 = 10, # Block 2 number of rounds if not fixed partner
    fixed_partner = True, # Fixed partner in Block 2
    num_rounds_fixed_list = "5, 10, 2, 10, 3, 8, 9" # Number of rounds for each partner in Block 2 if fixed partner
)

PARTICIPANT_FIELDS = []
SESSION_FIELDS = []

ROOMS = [
    dict(
        name='econlab',
        display_name='Experimental Economics Lab',
        participant_label_file='rooms/econlab_participant.txt',
        #use_secure_urls=True
    ),
]

# ISO-639 code
# for example: de, fr, ja, ko, zh-hans
LANGUAGE_CODE = "en"

# e.g. EUR, GBP, CNY, JPY
REAL_WORLD_CURRENCY_CODE = "USD"
USE_POINTS = False

ADMIN_USERNAME = "admin"
# for security, best to set admin password in an environment variable
ADMIN_PASSWORD = "admin"

DEMO_PAGE_INTRO_HTML = """ """

SECRET_KEY = "6872091911674"

DEBUG = False

AUTH_LEVEL = "STUDY"
