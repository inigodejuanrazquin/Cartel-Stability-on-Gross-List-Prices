from otree.api import *
import random
import time

doc = """
Your app description
"""


class C(BaseConstants):

    NAME_IN_URL = "main"
    PLAYERS_PER_GROUP = 2
    NUM_ROUNDS = 60

    PRICE_MAX = 160
    PRICE_MIN = 0

    # part 2 timeout seconds is SECONDS_H if it is the first CUT_H rounds with the same participant
    #                        is SECONDS_M if it is (CUT_H + 1) to CUT_M rounds with the same participant
    #                        is SECONDS_L otherwise
    # part 1 timeout seconds is SECONDS_H if it is the first CUT_CHANGE rounds
    #                        is SECONDS_M otherwise
    SECONDS_H = 180
    SECONDS_M = 60
    SECONDS_L = 30
    CUT_H = 1
    CUT_M = 4
    CUT_CHANGE = 3

class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):

    buyer_value = models.IntegerField()
    id_first_visit = models.IntegerField()
    id_winner = models.IntegerField(initial=0)
    num_chat_leave = models.IntegerField(initial=0)

class Player(BasePlayer):

    list_price = models.IntegerField(min=C.PRICE_MIN, max=C.PRICE_MAX, label="Choose an initial price. (Enter a whole number from " + str(C.PRICE_MIN) + " to " + str(C.PRICE_MAX) + ")")
    discount = models.IntegerField(min=C.PRICE_MIN)

def discount_max(player):
    return player.list_price

# for data input use
class InputForm(ExtraModel):
    subsession = models.Link(Subsession)
    n = models.IntegerField()
    val = models.IntegerField()

# for chat history storage and output use
class ChatHistory(ExtraModel):
    player = models.Link(Player)
    send_time = models.FloatField()
    send_text = models.LongStringField()

def creating_session(subsession):

    sc = subsession.session.config
    round = subsession.round_number
    n1 = sc["num_rounds_part_1"]
    list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
    
    # random group
    if (not sc["fixed_partner"]):
        subsession.group_randomly()
    else:
        list_n_rand = [n1 + 1]
        for i in list_n2:
            list_n_rand.append(list_n_rand[-1] + i)
        if (round <= n1) or (round in list_n_rand):
            subsession.group_randomly()
        else:
            subsession.group_like_round(round - 1)

    # set buyer value
    value_list = read_csv("inputs/value.csv", InputForm) # import buyer value list
    groups = subsession.get_groups()
    for g in groups:
        g.buyer_value = value_list[round - 1]["val"]

# PAGES

class BeforeStart(WaitPage):

    wait_for_all_groups = True

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max)
    
class ChangePartnerInfo(Page):

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max)
    
    def vars_for_template(player):
        sc = player.session.config
        n1 = sc["num_rounds_part_1"]
        if sc["fixed_partner"]:
            list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
            list_n_rand = [n1 + 1]
            for i in list_n2:
                list_n_rand.append(list_n_rand[-1] + i)
            partner_changed = (player.round_number in list_n_rand) or (player.round_number <= n1)
        else:
            partner_changed = True
        return {
            "partner_changed": partner_changed, # True if the partner is different from the previous round
            "start_part_1": 1,
            "start_part_2": sc["num_rounds_part_1"] + 1,
        }

class BeforeChat(WaitPage):
    
    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        if (round > n1) and (round <= n_max) and (sc["allow_chat"]):
            return 1
        else:
            return 0

class Chat(Page):

    timeout_seconds = 60

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        if (round > n1) and (round <= n_max) and (sc["allow_chat"]):
            return 1
        else:
            return 0
    
    def live_method(player, data):
        # proceed leave chat request
        if data["leave_request"]:
            player.group.num_chat_leave += 1
            n_leave = player.group.num_chat_leave
            if (n_leave == 1):
                return {
                    p.id_in_group: {
                        "num_leave": n_leave,
                    } for p in player.get_others_in_group()
                }
            elif (n_leave == 2):
                return {
                    0: {
                        "num_leave": n_leave,
                    }
                }
        # update chat message for both
        else:
            ChatHistory.create(
                player = player,
                send_time = time.time(),
                send_text = data["text"],
            )
            return {
                0: {
                    "num_leave": 0,
                    "id_sender": data["id_sender"],
                    "text": data["text"],
                }
        }
    
    def js_vars(player):
        return dict(
            my_id = player.id_in_group
        )

class ChoosePrice(Page):

    form_model = "player"
    form_fields = ["list_price"]

    def get_timeout_seconds(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        if (round <= n1):
            if (round <= C.CUT_CHANGE):
                seconds = C.SECONDS_H
            else:
                seconds = C.SECONDS_M
        else:
            if sc["fixed_partner"]:
                list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
                tmp = n1
                for i in list_n2:
                    if (round <= tmp + i):
                        if (round == tmp + C.CUT_H):
                            seconds = C.SECONDS_H
                            break
                        elif (round <= tmp + C.CUT_M):
                            seconds = C.SECONDS_M
                            break
                        else:
                            seconds = C.SECONDS_L
                            break
                    else:
                        tmp += i
            else:
                if (round <= n1 + C.CUT_CHANGE):
                    seconds = C.SECONDS_H
                else:
                    seconds = C.SECONDS_M
        return seconds

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max)
    
    def before_next_page(player, timeout_happened):
        if timeout_happened:
            player.list_price = C.PRICE_MAX # default price C.MAX

class AfterChoosePrice(WaitPage):
    
    body_text = "Please wait for the other player to choose the list price."

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max)

class PublicInfo(Page):

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max)

    def vars_for_template(player):
        competitor = player.get_others_in_group()[0]
        return dict(
            my_price = player.list_price,
            competitor_price = competitor.list_price,
        )

class AfterPublicInfo(WaitPage):

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max)

    def after_all_players_arrive(group):
        price1 = group.get_player_by_id(1).list_price
        price2 = group.get_player_by_id(2).list_price
        if (price1 < price2):
            group.id_first_visit = 1
        elif (price1 > price2):
            group.id_first_visit = 2
        else:
            group.id_first_visit = random.choice([1,2])


class ChooseDiscount1(Page):

    form_model = "player"
    form_fields = ["discount"]

    def get_timeout_seconds(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        if (round <= n1):
            if (round <= C.CUT_CHANGE):
                seconds = C.SECONDS_H
            else:
                seconds = C.SECONDS_M
        else:
            if sc["fixed_partner"]:
                list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
                tmp = n1
                for i in list_n2:
                    if (round <= tmp + i):
                        if (round == tmp + C.CUT_H):
                            seconds = C.SECONDS_H
                            break
                        elif (round <= tmp + C.CUT_M):
                            seconds = C.SECONDS_M
                            break
                        else:
                            seconds = C.SECONDS_L
                            break
                    else:
                        tmp += i
            else:
                if (round <= n1 + C.CUT_CHANGE):
                    seconds = C.SECONDS_H
                else:
                    seconds = C.SECONDS_M
        return seconds

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max) and (player.id_in_group == player.group.id_first_visit)

    def js_vars(player):
        return dict(
            list_price = player.list_price
        )
    
    def before_next_page(player, timeout_happened):
        if timeout_happened:
            player.discount = C.PRICE_MIN # default discount C.MIN

class AfterVisit1(WaitPage):

    body_text = "The buyer is visiting your competitor's store. Please wait."

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max)

    def after_all_players_arrive(group):
        p = group.get_player_by_id(group.id_first_visit)
        if (p.list_price - p.discount <= group.buyer_value):
            group.id_winner = p.id_in_group
            p.payoff = p.list_price - p.discount

class ChooseDiscount2(Page):

    form_model = "player"
    form_fields = ["discount"]

    def get_timeout_seconds(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        if (round <= n1):
            if (round <= C.CUT_CHANGE):
                seconds = C.SECONDS_H
            else:
                seconds = C.SECONDS_M
        else:
            if sc["fixed_partner"]:
                list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
                tmp = n1
                for i in list_n2:
                    if (round <= tmp + i):
                        if (round == tmp + C.CUT_H):
                            seconds = C.SECONDS_H
                            break
                        elif (round <= tmp + C.CUT_M):
                            seconds = C.SECONDS_M
                            break
                        else:
                            seconds = C.SECONDS_L
                            break
                    else:
                        tmp += i
            else:
                if (round <= n1 + C.CUT_CHANGE):
                    seconds = C.SECONDS_H
                else:
                    seconds = C.SECONDS_M
        return seconds

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max) and (player.id_in_group != player.group.id_first_visit) and (player.group.id_winner == 0)

    def js_vars(player):
        return dict(
            list_price = player.list_price
        )
    
    def before_next_page(player, timeout_happened):
        if timeout_happened:
            player.discount = C.PRICE_MIN # default discount C.MIN
    
class AfterVisit2(WaitPage):

    body_text = "The buyer is visiting the other store. Please wait."

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max) and (player.group.id_winner == 0)

    def after_all_players_arrive(group):
        p = group.get_player_by_id(3 - group.id_first_visit)
        if (p.list_price - p.discount <= group.buyer_value):
            group.id_winner = p.id_in_group
            p.payoff = p.list_price - p.discount

class Results(Page):

    def is_displayed(player):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        return (round <= n_max)
    
    def before_next_page(player, timeout_happened):
        sc = player.session.config
        round = player.round_number
        n1 = sc["num_rounds_part_1"]
        n2 = sc["num_rounds_part_2"]
        list_n2 = list(map(int, sc["num_rounds_fixed_list"].replace("", "").split(",")))
        if sc["fixed_partner"]:
            n_max = n1 + sum(list_n2)
        else:
            n_max = n1 + n2
        # calculate average payoff at the end of the last round
        if (round == n_max):
            player.participant.payoff /= n_max

page_sequence = [BeforeStart, ChangePartnerInfo, BeforeChat, Chat, ChoosePrice, AfterChoosePrice, PublicInfo, AfterPublicInfo, ChooseDiscount1, AfterVisit1, ChooseDiscount2, AfterVisit2, Results]

def custom_export(players):
    yield ["session.code", "participant.code", "subsession.round_number", "group.id_in_subsession", "player.id_in_group", "send_time", "send_text"]
    for p in players:
        chats = ChatHistory.filter(player=p)
        for c in chats:
            yield[p.session.code, p.participant.code, p.round_number, p.group.id_in_subsession, p.id_in_group, c.send_time, c.send_text]
