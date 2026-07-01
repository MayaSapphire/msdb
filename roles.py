"""Module containing all the roles and logic for how they interact.
"""

results = {
    "TARGET_NOT_INGAME": "Your target must be ingame.",
    "NEED_5_TARGETS": "You need to choose 5 targets.",
    "NEED_2_TARGETS": "You need to choose 2 targets.",
    "DUPLICATE_SELECTION": "You may not select the same target twice.",
    "ADMIN_ODD_SUSPICIOUS": "SUSPICIOUS: At least one of your targets appear to be conspiring against the server.",
    "ADMIN_ODD_INNOCENT": "INNOCENT: All of your targets appear to be innocent!",
    "ADMIN_EVEN_SUSPICIOUS": "SUSPICIOUS: Both of your targets appear to be conspiring against the server!",
    "ADMIN_EVEN_INNOCENT": "INNOCENT: One or both of your targets appear to be innocent.",
    "SLEUTH_POSSIBLE_ROLES": "Your target is one of the following:"
}


class InvalidInput(ValueError):
    """Target selection is not appropriate.
    """
    pass

class Role():
    """Base class for all other roles. Not to be used for a game.
    """
    def __init__(self):
        self.faction = "Unknown Faction"
        self.roleName = "Unknown Role"
        self.naturalImmunityLevel = 0
        self.openChatrooms = ['general']
        #self.user = user
        self.results = []
        self.rolePriority = None
        self.publicResults = []
        self.abilitiesRemaining = None
        self.winConditionMet = False
        self.suspiciousToAdmin = False
        self.unique = False
        self.biases = 0 # adjusts the likelihood of a role spawning

    def __str__(self):
        return self.roleName
    def submitAction(self, pendingTarget:list): # runs as soon as input is given to determine if it's valid or not
        if pendingTarget[0].isIngame == False:
            raise InvalidInput("Your target must be ingame.")
        self.user.target = pendingTarget
        self.user.priority = self.rolePriority

    def prepare(self): # runs immediately before phase processing
        pass
    def onVisit(self, visitor, visitType=""): 
        pass
    def onKickAttempt(self, kicker):
        pass
    def act(self):
        pass
    def visit(self, target: list):
        for selectedTarget in list:
            selectedTarget.onVisit(self)
    def result(self, result):
        self.user.results.append(result)
    def publicResult(self, result:str, subresults: list):
        self.publicResults.append(result)
    def endOfPhase(self):
        pass
    def cleanup(self):
        self.results = []
        self.publicResults = []

class UndefinedRole(Role):
    def __init__(self):
        self.faction = "Unknown Faction"
        super().__init__()


class NetworkModerator(Role):
    """Base class for all Network Moderators. Not to be used for a game.
    """
    def __init__(self):
        super().__init__() # import all properties/methods from parent classes
        self.faction="Network Moderator"
        self.suspiciousToAdmin = False
        
class DataBreacher(Role): # base class for data breachers
    """Base class for all Data Breachers. Not to be used for a game.
    """
    def __init__(self):
        super().__init__() # import all properties/methods from parent classes
        self.faction="Data Breacher"
        self.suspiciousToAdmin = True
        self.openChatrooms = ['general', 'databreachers']       
    def promoteToSaboteur(self):
        for user in self.user.game.ingamePlayerList:
            if user.roleName == "Saboteur":
                raise InvalidInput("A Saboteur already exists in the game.")
        self.user.convertRole(roles.Saboteur())

class Neutral(Role): # base class for neuts
    """Base class for neutral roles. Not to be used for a game.
    """
    def __init__(self):
        super().__init__() # import all properties/methods from parent classes
        self.faction="Neutral"


class Administrator(NetworkModerator):
    """Network Moderator role that checks 5 people for innocence on odd phases,
    and checks 2 people for suspicion on even phases."""
    def __init__(self):
        super().__init__()
        self.roleName = "Administrator"
        self.rolePriority = 10
        self.unique = True
        self.subalignment = "Network Moderator Investigating"
    def submitAction(self, pendingTarget:list):
        if self.user.game.phase % 2 == 1: # odd phase
            if len(pendingTarget) != 5:
                raise InvalidInput("You must select 5 targets.")
        else: # even phase
            if len(pendingTarget) != 2:
                raise InvalidInput("You must select 2 targets.")
        if len(pendingTarget) > len(set(pendingTarget)): # if there are two of the same users in the list
            raise InvalidInput("You may not select the same user twice.")
        super().submitAction(pendingTarget)
    def act(self): 
        for visiting in self.user.target:
            visiting.onVisit(self.user)
        if len(self.user.target) == 5:
            if self.user.target[0].suspiciousToAdmin or self.user.target[1].suspiciousToAdmin or self.user.target[2].suspiciousToAdmin or self.user.target[3].suspiciousToAdmin or self.user.target[4].suspiciousToAdmin: # if any targets are suspicious to admin
                self.result("SUSPICIOUS: At least one of your targets is conspiring against the server.")
            else:
                self.result("INNOCENT: All of your targets are innocent!")
        elif len(self.user.target) == 2:
            if self.user.target[0].suspiciousToAdmin and self.user.target[1].suspiciousToAdmin: # if both the targets are suspicious to admin
                self.result("SUSPICIOUS: Both of your targets are conspiring against the server!")
            else:
                self.result("INNOCENT: One or both of your targets are innocent.")
        else:
            raise InvalidInput(f"Administrator's act() received {len(self.user.target)} targets, expected 2 or 5")
    
class Sleuth(NetworkModerator):
    """Network Moderator role that investigates a person and gets a small, predefined 
    list of possible roles they could be."""
    def __init__(self):
        super().__init__()
        self.roleName = "Sleuth"
        self.rolePriority = 10
        self.subalignment = "Network Moderator Investigating"

    def submitAction(self, pendingTarget):
        if pendingTarget == self.user:
            raise InvalidInput("You may not attempt to visit yourself.")
        super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user, visitType="investigate")
        if (self.user.target[0].revealedRole == "Reinviter" or 
              self.user.target[0].revealedRole == "Loner" or
              self.user.target[0].faction == "Botnet" or
              self.user.target[0].revealedRole == "Ultimate Shine"):
            self.result("Your target is one of the following: Reinviter, Loner, Botnet, Ultimate Shine.")
        elif (self.user.target[0].revealedRole == "Administrator" or
            self.user.target[0].revealedRole == "Sleuth" or
            self.user.target[0].revealedRole == "Clyde" or
            self.user.target[0].revealedRole == "Lore"):
            self.result("Your target is one of the following: Administrator, Sleuth, Clyde, Lore.")
        elif (self.user.target[0].revealedRole == "Tracker" or
              self.user.target[0].revealedRole == "Bomberator" or
              self.user.target[0].revealedRole == "Troll" or
              self.user.target[0].revealedRole == "Ping Pong"):
            self.result("Your target is one of the following: Tracker, Bomberator, Troll, Ping Pong.")
        elif (self.user.target[0].revealedRole == "Analyst" or 
              self.user.target[0].revealedRole == "Security Insurance" or
              self.user.target[0].revealedRole == "Little Timmy" or
              self.user.target[0].revealedRole == "Initiative"):
            self.result("Your target is one of the following: Analyst, Security Insurance, Little Timmy, Initiative.")
        elif (self.user.target[0].revealedRole == "Boolean" or 
              self.user.target[0].revealedRole == "Trainer" or
              self.user.target[0].revealedRole == "Terminator" or
              self.user.target[0].revealedRole == "Masquerade"):
            self.result("Your target is one of the following: Boolean, Trainer, Terminator, Masquerade.")
        elif (self.user.target[0].revealedRole == "Sentinel" or
              self.user.target[0].revealedRole == "IP Locker" or
              self.user.target[0].revealedRole == "Virus" or
              self.user.target[0].revealedRole == "Black Firewall"):
            self.result("Your target is one of the following: Sentinel, IP Locker, Virus, Black Firewall.")
        elif (self.user.target[0].revealedRole == "Moderator" or
              self.user.target[0].revealedRole == "Corrupted Moderator" or
              self.user.target[0].revealedRole == "Saboteur" or
              self.user.target[0].revealedRole == "Successor"):
            self.result("Your target is one of the following: Moderator, Corrupted Moderator, Successor, Saboteur.")
        elif (self.user.target[0].revealedRole == "Account Manager" or
              self.user.target[0].revealedRole == "Martyr" or
              self.user.target[0].revealedRole == "IP" or
              self.user.target[0].revealedRole == "Nuker" or
              self.user.target[0].revealedRole == "Signal Splitter"):
            self.result("Your target is one of the following: Account Manager, Martyr, IP, Nuker, Signal Splitter.")
        else:
            self.result("You were unable to investigate your target's role.")
                    
class Analyst(NetworkModerator):
    """Network Moderator role that sees who their target visits.
    Equivalent to Town of Salem Tracker (as opposed to ToS Lookout)."""
    def __init__(self):
        super().__init__()
        self.roleName = "Analyst"
        self.rolePriority = 10
        self.subalignment = "Network Moderator Investigating"
    def submitAction(self, pendingTarget):
        super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user, visitType = "investigate")
        if self.user.target[0].target == None:
            self.result("Your target didn't visit anyone.")
        else:
            self.result(f"Your target visited {self.user.target[0].target[0]}.")


class Tracker(NetworkModerator):
    """Network Moderator role that sees who their target is visited by.
    Equivalent to Town of Salem Lookout (as opposed to ToS Tracker)."""
    def __init__(self):
        super().__init__()
        self.roleName = "Tracker"
        self.rolePriority = 10
        self.subalignment = "Network Moderator Investigating"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user, visitType="investigate")
        listOfVisitors = self.user.target[0].visitorList
        shuffle(listOfVisitors) # randomizes the order of visitors
        for visitor in listOfVisitors:
            self.result(f"Your target was visited by user number {visitor.number}.")
    
class Boolean(NetworkModerator):
    """Network Moderator role that asks if their target was 
    visited, attacked, investigated, protected, or idle.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Boolean"
        self.rolePriority = 10
        self.subalignment = "Network Moderator Investigating"
    def submitAction(self, pendingTarget):
        if len(pendingTarget) != 2:
            raise InvalidInput("You need to specify a user and an action type.")
        self.actionType = self.user.target[1].lower()
        if (self.actionType != 'visited' and
            self.actionType != 'investigated' and
            self.actionType != 'attacked' and
            self.actionType != 'protected' and
            self.actionType != 'idle'):
            raise InvalidInput(f"Invalid action type: {self.actionType}. Must be visited, investigated, attacked, protected, or idle.")
        super().submitAction(pendingTarget)

    def act(self):
        if self.user.priority == 10:
            self.user.target[0].onVisit(self.user, visitType='investigate')
            self.user.priority = 12 # slightly higher than the rest of the kicking roles
            self.user.game.playerQueue.put(self.user) # re-add the player to the priority queue
            return
        elif self.user.priority == 12:
            if self.actionType == 'visited':
                if len(self.user.target[0].visitorList) != 1:
                    self.result("TRUE: Another user other than yourself visited your target.")
                else:
                    self.result("FALSE: You were the only one who visited your target.")
            elif self.actionType == 'attacked':
                if self.user.target[0].attackerList == []:
                    self.result("FALSE: Your target was not attacked.")
                else:
                    self.result("TRUE: Your target was attacked.")
            elif self.actionType == 'investigated':
                if self.user.target[0].investigatorList == [self]:
                    self.result("TRUE: Another user other than yourself investigated your target.")

                else:
                    self.result("FALSE: You were the only one who investigated your target.")

            elif self.actionType == 'protected':
                if self.user.target[0].protectorList == []:
                    self.result("FALSE: Your target was not protected.")
                else:
                    self.result("TRUE: Your target was protected.")
            elif self.actionType == 'idle':
                if self.user.target[0].target == None:
                    self.result("TRUE: Your target idled.")
                else:
                    self.result("FALSE: Your target used an action on someone.")

class Moderator(NetworkModerator):
    """Network Moderator role that attacks their target.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Moderator"
        self.rolePriority = 7
        self.abilitiesRemaining = 3
        self.subalignment = "Network Moderator Kicking"
    def submitAction(self, pendingTarget):
        super().submitAction(pendingTarget)
    def act(self):
        # kick their target
        self.user.target[0].onVisit(self.user)
        self.user.target[0].kick(kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, kickStrength=1, pin=self.user.pin)
        self.user.abilitiesRemaining = self.user.abilitiesRemaining - 1
    def endOfPhase(self):
        self.result(f"You have {self.user.abilitiesRemaining} kick(s) remaining.")

class Reinviter(NetworkModerator):
    """Network Moderator role that attacks their first target and revives their second.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Reinviter"
        self.rolePriority = 8
        self.abilitiesRemaining = 2
        self.unique = True
        self.subalignment = "Network Moderator Kicking"
    def submitAction(self, pendingTarget):
        if len(pendingTarget) != 2:
            raise InvalidInput("You need to specify a target to kick and a target to reinvite.")
        if pendingTarget[1] == self.user:
            raise InvalidInput("You may not attempt to kick yourself.")
        if pendingTarget[0].isIngame == False:
            raise InvalidInput("Your first target must be ingame.")
        if pendingTarget[1].isIngame == True:
            raise InvalidInput("Your second target must be kicked.")
        if pendingTarget[1].isCorrupted == True:
            raise InvalidInput("You may not reinvite someone who is corrupted.")
        if pendingTarget[1].faction != "Network Moderator":
            raise InvalidInput("You may only reinvite Network Moderators.")
        super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user)
        kickOk = self.user.target[0].kick(kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, kickStrength=1, pin=self.user.pin)
        if kickOk:
            self.user.target[1].isIngame = True
            self.user.target[1].kickedThisPhase = False
            self.user.target[1].reinvitedThisPhase = True
            self.user.target[1].role.result("Welcome back to the OCCTN.")
            self.result("You successfully reinvited your target.")
            self.user.abilitiesRemaining = self.user.abilitiesRemaining - 1
    def endOfPhase(self):
        self.result(f"You have {self.user.abilitiesRemaining} reinvitation(s) remaining.")

class Bomberator(NetworkModerator):
    """Network Moderator role that places a bomb on their target.
    
    Bombs explode after one phase, dealing a very strong corruption attack
    on the user and everyone who visits them."""
    def __init__(self):
        super().__init__()
        self.roleName = "Bomberator"
        self.rolePriority = 9
        self.abilitiesRemaining = 2
        self.subalignment = "Network Moderator Kicking"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user, visitType="")
        if self.user.target[0].bombDetonationPhase != None:
            # can't place bombs on users who are already bombed
            self.result("Your action failed to complete.")
            return
        currentPhase = self.user.game.phase
        self.user.target[0].bombDetonationPhase = currentPhase + 1
        self.user.target[0].role.result(f"You discovered a bomb on your account. It will detonate at the end of Phase {currentPhase+1} if no action is taken.")
        self.result("You successfully planted a bomb on your target.")
        self.user.abilitiesRemaining = self.user.abilitiesRemaining - 1
    def endOfPhase(self):
        super().endOfPhase()
        self.result(f"You have {self.user.abilitiesRemaining} bomb(s) remaining.")

class Sentinel(NetworkModerator):
    """Network Moderator role that provides protection to their target
    in addition to removing any bombs and virus infections.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Sentinel"
        self.rolePriority = 6
        self.abilitiesRemaining = 1 # gives the one self-protect
        self.subalignment = "Network Moderator Protecting"
    def submitAction(self, pendingTarget):
        self.targetingSelf = False
        if pendingTarget == self.user and self.abilitiesRemaining == 0:
            raise InvalidInput("You cannot attempt to target yourself.")
        if pendingTarget == self.user:
            self.targetingSelf = True
        super().submitAction(pendingTarget)
    def act(self):
        if self.targetingSelf:
            if self.user.effectiveImmunityLevel >= 2:
                self.result("Your action failed to complete.")
                return
            self.user.effectiveImmunityLevel = 2
            self.user.bombDetonationPhase = None # remove any bombs
            self.user.infectionStage = None # remove any virus infections
            self.result("You successfully protected yourself.")
            self.abilitiesRemaining = 0
        self.user.target[0].onVisit(self.user, visitType="protect")
        if self.user.target[0].effectiveImmunityLevel >= 2:
            self.result("Your action failed to complete.")
            return
        self.user.target[0].effectiveImmunityLevel = 2
        self.user.target[0].bombDetonationPhase = None # remove any bombs
        self.user.target[0].infectionStage = None # remove any virus infections
        self.result("You successfully protected your target.")
    def endOfPhase(self):
        if self.abilitiesRemaining == 1:
            self.result("You have one self protection remaining.")

class SecurityInsurance(NetworkModerator):
    """Network Moderator role that provides protection to their target
    and counterattacks anyone who tries to attack their target.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Security Insurance"
        self.priority = 6
        self.abilitiesRemaining = 3
        self.subalignment = "Network Moderator Protecting"
    def submitAction(self, pendingTarget):
        if self.user.abilitiesRemaining == 0:
            raise InvalidInput("You have no protections remaining.")
        self.user.priority = 6
        self.user.target = pendingTarget
    def act(self):
        if self.user.priority == 6: # protecting time
            self.user.target[0].onVisit(self.user, visitType="protect")
            self.user.target[0].effectiveImmunityLevel = 1
            self.result("You successfully protected your target.")
            self.user.priority = 7 # slightly higher than the rest of the kicking roles
            self.user.game.playerQueue.put(self.user) # re-add the player to the priority queue
            return
        elif self.user.priority == 7: # kicking time
            for target in self.user.target[0].attackerList:
                target.kick(kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, kickStrength=1, pin=self.user.pin, result=False)
            self.user.abilitiesRemaining = self.user.abilitiesRemaining - 1

    def endOfPhase(self):
        self.result(f"You have {self.user.abilitiesRemaining} protection(s) remaining.")
    
class AntiCorrupter(NetworkModerator):
    """Network Moderator role that provides strong protection to their target
    as well as roleblocking them for a phase.

    Chooses target on odd phases. Protects and roleblocks them on even phases.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Anti-Corrupter"
        self.rolePriority = 5
        self.encasing = None
        self.subalignment = "Network Moderator Protecting"
    def submitAction(self, pendingTarget):
        if self.user.game.currentPhase % 2 == 1: # odd phase
            raise InvalidInput("You may only select targets on even phases.")
        if pendingTarget == self.user:
            raise InvalidInput("You may not encase yourself.")
        return super().submitAction(pendingTarget)
    def act(self):
        pass

class IPLocker(NetworkModerator):
    """Network Moderator role that provides protection to their target(s).
    Can target up to 5 people with locks that expire if the target is not attacked.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "IP Locker"
        self.rolePriority = 6
        self.abilitiesRemaining = 5
        self.subalignment = "Network Moderator Protecting"
    def submitAction(self, pendingTarget:list):
        if len(pendingTarget) >= self.user.abilitiesRemaining:
            raise InvalidInput("You do not have enough locks.")
        if self.user in pendingTarget:
            raise InvalidInput("You may not attempt to lock yourself.")
        self.user.priority = 6
        self.user.target = pendingTarget
        if len(pendingTarget) > len(set(pendingTarget)): # if there are two of the same users in the list
            raise InvalidInput("You may not select the same user twice.")
        super().submitAction(pendingTarget)
    def act(self):
        if self.user.priority == 6:
            for target in self.user.target:
                target.onVisit(self.user, visitType="protect")
                target.effectiveImmunityLevel = 1
                self.result("You successfully protected your target.")
            self.user.priority = 12
            self.user.game.playerQueue.put(self.user) # re-add the player to the priority queue
        elif self.user.priority == 12:
            for target in self.user.target:
                if target.attackerList == []:
                    self.user.abilitiesRemaining = self.user.abilitiesRemaining - 1
                    self.result("Your lock expired.")

    def endOfPhase(self):
        self.result(f"You have {self.user.abilitiesRemaining} locks remaining.")

class AccountSuspender(NetworkModerator):
    """Network Moderator role that prevents their target's action from being completed.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Account Suspender"
        self.rolePriority = 4
        self.subalignment = "Network Moderator Supporting"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        if self.user.target[0].priority <= 4:
            self.result("Your action failed to complete.")
            return
        self.user.target[0].onVisit(self.user)
        self.user.target[0].roleblocked = True
        self.result("You successfully roleblocked your target.")

class AccountManager(NetworkModerator):
    """Network Moderator role that swaps the visitors between two targets.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Account Manager"
        self.rolePriority = 4
        self.unique = True
        self.subalignment = "Network Moderator Supporting"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        pass

class Saboteur(DataBreacher): # data breacher role that kicks one player per phase
    """Data Breacher role that attacks their target.
    """
    def __init__(self):
        super().__init__() # import all properties/methods from parent classes
        self.roleName = "Saboteur"
        self.rolePriority = 7
        self.unique = True
        self.subalignment = "Data Breacher Kicking"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user)
        self.user.target[0].kick(kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, kickStrength=1, pin=self.user.pin)
    
class PingPong(DataBreacher):
    """Data Breacher role that can either ping a user or unping 2 users.
    
    Pings affect one specified target and two other random targets.
    The second ping deals an attack.

    Unpings remove pings from 2 specified targets.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Ping Pong"
        self.rolePriority = None # priority depends on action type
        self.subalignment = "Data Breacher Kicking"
    def submitAction(self, pendingTarget:list):
        #super().submitAction(pendingTarget)
        if len(pendingTarget) == 1:
            # ping
            self.user.target = pendingTarget
            self.user.priority = 7
        elif len(pendingTarget) == 2:
            # unping
            self.user.target = pendingTarget
            self.user.priority = 6
        else:
            raise InvalidInput("You may only have one or two targets.")
    def prepare(self):
        pass
    def act(self):
        target = self.user.target
        playerList = self.user.game.ingamePlayerList
        if len(target) == 1:
            # ping
            chosenTargets = [target[0]]
            #target[1].pop(target[0][0].number)
            unchosenTarget1 = None
            unchosenTarget2 = None
            while unchosenTarget1 == unchosenTarget2 or unchosenTarget1 == target[0] or unchosenTarget2 == target[0]:
                unchosenTarget1 = choice(playerList)
                unchosenTarget2 = choice(playerList)
            chosenTargets = [chosenTargets[0], unchosenTarget1, unchosenTarget2]
            for chosenTarget in chosenTargets:
                chosenTarget.onVisit(self.user)
                if chosenTarget.pinged == False:
                    chosenTarget.pinged = True
                    chosenTarget.role.result("You have been pinged.")
                    self.result(f"You pinged {chosenTarget}.")
                else:
                    chosenTarget.kick(kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, kickStrength=1, pin=self.user.pin)
                    self.result(f"You ponged {chosenTarget}.")
        elif len(self.user.target[0]) == 2:
            # unpings
            for chosenTarget in self.user.target[0]:
                chosenTarget.onVisit(self.user)
                chosenTarget.pinged = False
            self.result("You have successfully unpinged your targets.")
        else:
            raise InvalidInput("Ping Pong had more than 2 targets")
    def endOfPhase(self):
        # print list of pinged players
        pingedPlayers = []
        for user in self.user.game.ingamePlayerList:
            if user.pinged:
                pingedPlayers.append(str(user))
        if len(pingedPlayers) == 0:
            self.result("There are no pinged users.")
            return
        self.result(f"List of pinged users: {', '.join(pingedPlayers[:])}.")

class BlackFirewall(DataBreacher):
    """Data Breacher role that protects their target and
    attacks everyone else who visits them."""
    def __init__(self):
        super().__init__()
        self.roleName = "Black Firewall"
        self.rolePriority = 1
        self.subalignment = "Data Breacher Kicking"
    def submitAction(self, pendingTarget):
        self.user.priority = 1
        return super().submitAction(pendingTarget)
    def act(self):
        if self.user.priority == 1:
            self.user.target[0].onVisit(self.user, visitType="protect")
            self.user.target[0].effectiveImmunityLevel = 1
            self.result("You successfully placed a firewall on your target.")
            self.user.priority = 11
            self.user.game.playerQueue.put(self.user) # re-add the player to the priority queue
            return
        elif self.user.priority == 11:
            for target in self.user.target[0].visitorList:
                if target.faction != "Data Breacher":
                    target.kick(kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, 
                                         kickStrength=1, pin=self.user.pin)


class Initiative(DataBreacher):
    """Data Breacher role that attacks their target.
    The attack will seem as if it came from the Saboteur.
    
    The Initiative doesn't know who their teammates are,
    nor do their teammates know who the Initiative is."""
    def __init__(self):
        super().__init__()
        self.roleName = "Initiative"
        self.naturalImmunityLevel = 1
        self.openChatrooms = ['general']
        self.rolePriority = 7
        self.subalignment = "Data Breacher Kicking"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user)
        self.user.target[0].kick(kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, kickStrength=1, pin=self.user.pin)

class Lore(DataBreacher):
    """Data Breacher role that gets the role of their target.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Lore"
        self.rolePriority = 10
        self.subalignment = "Data Breacher Supporting"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user, visitType="investigate")
        self.result(f"Your target's role is {self.user.target[0].revealedRole}.")

class Adwarist(DataBreacher):
    """Data Breacher role that prevents their target's action from being completed.
    """
    def __init__(self):
        super().__init__()    
        self.roleName = "Adwarist"
        self.rolePriority = 4
        self.subalignment = "Data Breacher Supporting"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        if self.user.target[0] == self.user:
            self.result("You roleblocked yourself. Nice.")
            self.result("Your action failed to complete.")
            return
        if self.user.target[0].priority <= 4:
            self.result("Your target's priority was greater than or equal to yours.")
            self.result("Your action failed to complete.")
            return
        self.user.target[0].onVisit(self.user)
        self.user.target[0].roleblocked = True
        self.result("You successfully roleblocked your target.")

class UltimateShine(DataBreacher):
    """Data Breacher role that makes all visits to their teammates deflect.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Ultimate Shine"
        self.rolePriority = 0
        self.abilitiesRemaining = 2
        self.unique = True
        self.subalignment = "Data Breacher Supporting"
    def submitAction(self, pendingTarget):
        if self.user.abilitiesRemaining == 0:
            raise InvalidInput("You have no shines remaining.")
        return super().submitAction(pendingTarget)
    def act(self):
        for player in self.user.game.ingamePlayerList:
            if player.faction == "Data Breacher":
                player.deflecting = True
        self.result("You successfully shined.")
        self.user.abilitiesRemaining = self.user.abilitiesRemaining - 1
    def endOfPhase(self):
        self.result(f"You have {self.user.abilitiesRemaining} shine(s) remaining.")

class SignalSplitter(DataBreacher):
    """Data Breacher role that redirects their first target to their second target."""
    def __init__(self):
        super().__init__()
        self.roleName = "Signal Splitter"
        self.rolePriority = 4
        self.subalignment = "Data Breacher Supporting"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        pass

class Terminator(DataBreacher):
    """Data Breacher role that replaces the results of the visitors of
    their target with "Your action failed to complete."
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Terminator"
        self.rolePriority = 2
        self.subalignment = "Data Breacher Deceiving"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        pass

class Masquerade(DataBreacher):
    """Data Breacher role that makes their target appear as a different role.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Masquerade"
        self.rolePriority = 3
        self.subalignment = "Data Breacher Deceiving"
    def submitAction(self, pendingTarget:list):
        try:
            kickedCauses[pendingTarget[1]]
        except KeyError:
            raise InvalidInput("Your second target must be the name of a role.")
        return super().submitAction(pendingTarget)
    def act(self):
        print(self.user.target[0])
        self.user.target[0].onVisit(self.user)
        self.user.target[0].revealedRole = self.user.target[1]
        self.result(f"You disguised your target as a(n) {self.user.target[1]}.")

class Virus(Neutral): 
    """Neutral Rogue role that seeks to spread a virus to everyone.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Virus"
        self.faction = "Virus"
        self.suspiciousToAdmin = True
        self.naturalImmunityLevel = 1
        self.rolePriority = 7
        self.subalignment = "Neutral Rogue"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user, visitType="")
        if self.user.target[0].infectionStage != None:
            self.result("Your target was already infected.")
            self.result("Your action failed to complete.")
            return
        self.user.target[0].infectionStage = 0
        self.result("You successfully infected your target.")
    def endOfPhase(self):
        # print list of infected players
        infectedPlayers = []
        for user in self.user.game.ingamePlayerList:
            if user.infectionStage != None:
                infectedPlayers.append(str(user))
        if len(infectedPlayers) == 0:
            self.result("There are no infected users.")
            return
        self.result(f"List of infected users: {', '.join(infectedPlayers[:])}.")
        
class CorruptedModerator(Neutral): 
    """Neutral Rogue role that can attack the defender(s) of their target.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Corrupted Moderator"
        self.faction = "Corrupted Moderator"
        self.suspiciousToAdmin = True
        self.naturalImmunityLevel = 1
        self.rolePriority = 7
        self.subalignment = "Neutral Rogue"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        self.user.target[0].onVisit(self.user)
        kickSuccessful = self.user.target[0].kick(kickedCause=kickedCauses[self.user.revealedRole], 
                                                           kicker=self.user, kickStrength=1, pin=self.user.pin)
        if not kickSuccessful:
            for protector in self.user.target[0].protectorList:
                protector.kick(kickedCause=kickedCauses[self.user.revealedRole], 
                                        kicker=self.user, kickStrength=1, pin=self.user.pin)

class LittleTimmy(Neutral): 
    """Neutral Rogue role that grows in power as the game progresses.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Little Timmy"
        self.faction = "Little Timmy"
        self.suspiciousToAdmin = True
        self.canProtect = False
        self.canKick = False
        self.ultimate = False
        self.unique = True
        self.subalignment = "Neutral Rogue"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def prepare(self):
        if self.user.target == None:
            return
        if self.user.target[0] == self.user:
            if self.ultimate:
                # firewall
                self.priority = 1
            elif self.ultimate == False:
                # protect
                self.priority = 6
        else: # target isn't self, so a kick is being made
            if self.ultimate:
                # corruption
                self.priority = 7
            elif self.ultimate == False:
                # kick
                self.priority = 7
        

    def act(self):
        # need to find a way to distinguish between a self-protect/firewall and a kick/corruption
        pass

class BotnetAlpha(Neutral): 
    """Neutral Rogue role that converts others to its team.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Alpha Botnet"
        self.faction = "Botnet"
        self.suspiciousToAdmin = True
        self.canConvertBeta = True
        self.memberConverted = False
        self.naturalImmunityLevel = 1
        self.rolePriority = 9
        self.unique = True
        self.subalignment = "Neutral Rogue"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        pass

class BotnetBeta(Neutral): 
    """Neutral Rogue role that is the replacement for the Botnet Alpha.
    
    Cannot spawn under normal circumstances."""
    def __init__(self):
        super().__init__() 
        self.roleName = "Beta Botnet"
        self.faction = "Botnet"
        self.suspiciousToAdmin = True
        self.rolePriority = 9
        self.unique = True
        self.subalignment = "Neutral Rogue"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        pass

class Martyr(Neutral): 
    """Neutral Rogue role that seeks to be kicked by trial.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Martyr"
        self.faction = "Neutral"
        self.suspiciousToAdmin = True
        self.subalignment = "Neutral Rogue"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        # martyr has no actions...
        pass

class IP(Neutral): 
    """Neutral Chaos role that must swap roles with another player to win.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "IP"
        self.faction = "Neutral"
        self.rolePriority = 9
        self.suspiciousToAdmin = True
        self.subalignment = "Neutral Chaos"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def act(self):
        if self.user.target[0] == self.user:
            self.result("You attempted to swap roles with yourself.")
            self.result("Your action failed to complete.")
            return
        self.user.target[0].onVisit(self.user, visitType="")
        self.user.convertToRole(self.user.target[0].role)
        self.user.target[0].convertToRole(IP())
        self.result(f"You swapped with a(n) {self.user.role}.")
        self.user.target[0].role.result("You became an IP. You must swap roles with another player to win.")


class Clyde(Neutral): 
    """Neutral Chaos role that forces their target to visit them.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Clyde"
        self.faction = "Neutral"
        self.suspiciousToAdmin = False
        self.rolePriority = 5
        self.visits = 0
        self.subalignment = "Neutral Chaos"
    def submitAction(self, pendingTarget):
        raise NotImplementedError("Clyde action not implemented.")
        return super().submitAction(pendingTarget)
    def act(self):
        if self.user.target[0] == self.user:
            self.result("You attempted to redirect yourself.")
            self.result("Your action failed to complete.")
            return
        self.user.target[0].onVisit(self.user, visitType="")
        self.user.target[0].target[0] = self.user
        

    def endOfPhase(self):
        for visitor in self.user.visitorList:
            self.visits = self.visits + 1
        if self.visits >= 5:
            self.result("You have been visited enough times! You have met your win condition.")
            self.user.winConditionMet = True
            return
        self.result(f"You have been visited {self.visits} out of 5 times.")

class Troll(Neutral):
    """Neutral Chaos role that attacks whoever attacks them.
    """
    def __init__(self):
        super().__init__()
        self.roleName = "Troll"
        self.faction = "Neutral"
        self.suspiciousToAdmin = True
        self.subalignment = "Neutral Chaos"
    def submitAction(self, pendingTarget):
        raise InvalidInput("You have no actions.")
    def onKickAttempt(self, kicker):
        self.winConditionMet = True
        if kicker == None:
            return
        kicker.kick(kickStrength=3, kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, pin=self.user.pin)
        return super().kick(kicker)
    def act(self):
        # troll has no actions
        pass

class Fisher(Neutral): 
    """Neutral Chaos role that must catch 2 fish to win.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Fisher"
        self.faction = "Neutral"
        self.suspiciousToAdmin = False
        self.subalignment = "Neutral Chaos"
    def submitAction(self, pendingTarget):
        if pendingTarget == self.user:
            raise InvalidInput("You may not attempt to fish yourself.")
        return super().submitAction(pendingTarget)
    def act(self):
        pass

class Nuker(Neutral): 
    """Neutral Chaos role that wins at the end of the fourth phase, ending the game.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Nuker"
        self.faction = "Neutral"
        self.suspiciousToAdmin = True
        self.rolePriority = 11
        self.unique = True
        self.subalignment = "Neutral Chaos"
    def submitAction(self, pendingTarget):
        raise InvalidInput("You have no actions.")
    def act(self):
        # nuker has no actions...
        pass

class Trainer(Neutral): 
    """Neutral Benign role that converts others to trainees.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Trainer"
        self.faction = "Neutral"
        self.suspiciousToAdmin = False
        self.rolePriority = None
        self.openChatrooms = ['general', 'trainer']
        self.trainees = [None, None]
        self.unique = True # might be undone in the future
        self.subalignment = "Neutral Benign"
    def submitAction(self, pendingTarget):
        return super().submitAction(pendingTarget)
    def prepare(self):
        if len(self.user.target) == 2: # converting
            self.priority = 9
        elif len(self.user.target) == 1: # protecting
            self.priority = 6
    def act(self):
        if len(self.user.target) == 2:
            # convert to trainees
            pass
        elif len(self.user.target) == 1:
            # protect trainee
            pass

class Successor(Neutral): 
    """Neutral Benign role that must avenge a target of their choosing.
    """
    def __init__(self):
        super().__init__() 
        self.roleName = "Successor"
        self.faction = "Neutral"
        self.suspiciousToAdmin = False
        self.avenging = None
        self.subalignment = "Neutral Benign"
    def submitAction(self, pendingTarget):
        if self.avenging == None:
            if pendingTarget.isIngame:
                raise InvalidInput("You must avenge a kicked target.")
            if pendingTarget.kickers == []:
                raise InvalidInput("Your target seems to have not been kicked by anyone.")
        return super().submitAction(pendingTarget)
    def act(self):
        pass

class Loner(Neutral): # neutral benign role that wants to stay alive
    """Neutral Benign role that must stay alive to win.
    """
    def __init__(self):
        super().__init__() # import all properties/methods from parent classes
        self.roleName = "Loner" 
        self.faction = "Neutral"
        self.suspiciousToAdmin = False    
        self.rolePriority = None
        self.winConditionMet = True
        self.abilitiesRemaining = 3
        self.firewallsRemaining = 1
        self.subalignment = "Neutral Benign"
    def submitAction(self, pendingTarget: list):
        if pendingTarget[0] == 'firewall':
            if self.firewallsRemaining == 0:
                raise InvalidInput("You have no firewalls remaining.")
            self.user.target = 'firewall'
            self.user.priority = 1
        elif pendingTarget[0] == 'protect':
            if self.user.abilitiesRemaining == 0:
                raise InvalidInput("You have no protections remaining.")
            self.user.target = 'protect'
            self.user.priority = 6
        else:
            raise InvalidInput("Your target must be 'firewall' or 'protect',")
    def prepare(self):
        if self.user.target == 'firewall':
            self.priority = 1
        elif self.user.target == 'protect':
            self.priority = 6
    def act(self):
        if self.user.target == 'firewall':
            if self.user.priority == 1:
                self.user.effectiveImmunityLevel = 2
                self.result("You successfully placed a firewall on yourself.")
                self.firewallsRemaining = 0
                self.user.priority = 11
                self.user.game.playerQueue.put(self.user) # re-add the player to the priority queue
                return
            elif self.user.priority == 11:
                for target in self.user.visitorList:
                    target.kick(kickedCause=kickedCauses[self.user.revealedRole], kicker=self.user, 
                                         kickStrength=3, pin=self.user.pin)
        elif self.user.target == 'protect':
            self.user.effectiveImmunityLevel = 1
            self.user.abilitiesRemaining = self.user.abilitiesRemaining - 1
            self.result("You used a protection.")
    def endOfPhase(self):
        if self.user.isIngame == False:
            self.user.winConditionMet = False
            self.result("You have been kicked and can no longer win...")
            return
        self.result(f"You have {self.abilitiesRemaining} protections remaining.")
        if self.firewallsRemaining == 1:
            self.result("You have 1 firewall remaining.")
        

kickedCauses = {
    'Administrator': "kicked by the Administrator",
    'Sleuth': "kicked by a Sleuth",
    'Analyst': "kicked by an Analyst",
    'Tracker': "kicked by a Tracker",
    'Boolean': "kicked by a Boolean",
    'Moderator': "kicked by a Moderator",
    'Reinviter': "kicked by the Reinviter",
    'Bomberator': "detonated by a Bomberator",
    'Sentinel': "kicked by a Sentinel",
    'Security Insurance': "counterattacked by Security Insurance",
    'Anti Corrupter': "kicked by an Anti-Corrupter",
    'IP Locker': "kicked by an IP Locker",
    'Account Suspender': "kicked by an Account Suspender",
    'Account Manager': "kicked by an Account Manager",
    'Saboteur': "kicked by the Saboteur",
    'Ping Pong': "ponged by Ping Pong",
    'Black Firewall': "kicked by a Black Firewall",
    'Initiative': "kicked by the Saboteur",
    'Lore': "kicked by Lore",
    'Adwarist': "kicked by an Adwarist",
    'Ultimate Shine': "kicked by the Ultimate Shine",
    'Signal Splitter': "kicked by a Signal Splitter",
    'Terminator': "kicked by a Terminator",
    'Masquerade': "kicked by a Masquerade",
    'Virus': "critically infected by a Virus",
    'Corrupted Moderator': "kicked by a Moderator",
    'Little Timmy': "kicked by Little Timmy",
    'Botnet Alpha': "kicked by a member of the Botnet",
    'Botnet Beta': "kicked by a member of the Botnet",
    'Martyr': "kicked by a Martyr",
    'IP': "kicked by an IP",
    'Clyde': "kicked by Clyde",
    'Troll': "kicked by a Troll",
    'Fisher': "kicked by a Fisher",
    'Nuker': "kicked by the Nuker",
    'Trainer': "kicked by a Trainer",
    'Successor': "sniped by a Successor",
    'Loner': "kicked by a Loner"
}

OFFICIAL_ROLE_LIST = (Administrator, Sleuth, Analyst,
                      Tracker, Boolean, Moderator,
                      Reinviter, Bomberator, Sentinel,
                      SecurityInsurance, AntiCorrupter,
                      IPLocker, AccountSuspender,
                      AccountManager, Saboteur, PingPong,
                      BlackFirewall, Initiative, Lore,
                      Adwarist, UltimateShine, SignalSplitter,
                      Terminator, Masquerade, Virus,
                      CorruptedModerator, LittleTimmy,
                      BotnetAlpha, Martyr, IP,
                      Clyde, Troll, Fisher,
                      Nuker, Trainer, Successor, Loner)

from users import *
from random import choice, shuffle