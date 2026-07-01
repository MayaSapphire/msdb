"""Module containing logic for how the Players in a game interact.
Controller for roles.py.
"""

from game import Game
import roles

class InvalidInput(ValueError):
    """Target selection is not appropriate.
    """
    pass

class Player():
    """A player in the game.
    """
    def __init__(self:Player, number:int, role:roles.Role, name:str, pronouns:list, game: Game, channel=None, discordId:int=None):
        self.convertToRole(role, True)
        self.number = number
        self.name = name
        self.pronouns = pronouns
        self.isIngame = True
        self.isCorrupted = False
        self.infectionStage = None # None if not infected, increments by 1 at the end of each infected phase. stage 0 does nothing, stage 1 displays result, stage 2 corrupts 
        self.priority = None # properly set during prepare()
        self.deflecting = False
        self.redirectingTo = []
        self.visitorList = []
        self.investigatorList = []
        self.attackerList = []
        self.protectorList = []
        self.kickedCauses = []
        self.roleblocked = False
        self.target = None
        self.pinged = False
        self.kickedThisPhase = False
        self.reinvitedThisPhase = False
        self.bombDetonationPhase = None
        self.lastNote = None
        self.pins = []
        self.pin = None
        self.voting = []
        self.voters = []
        self.kickedByTrial = False
        self.kickers = []
        self.results = []
        self.channel = channel
        self.discordId = discordId
        self.game = game

    def __lt__(self, other):
        if self.priority < other.priority:
            return True
        else:
            False

    def __str__(self):
        return f"User {self.number} ({self.name})"
    
    def convertToRole(self, role:roles.Role, initializing=False):
        """Converts the user to a given role.
        
        Args:
            role (Role): The role to be converted to.
            initializing (bool): Defaults to False. Set to True if the user is being created. 
            Set to False is the user is CHANGING roles.
            
        Returns: None
        """
        try:
            self.role = role
            self.role.user = self
            self.revealedRole = str(role)
            self.faction = self.role.faction
            self.naturalImmunityLevel = self.role.naturalImmunityLevel # immunity provided no matter what (e.g. initiative has a natural immunity of 1)
            self.effectiveImmunityLevel = self.naturalImmunityLevel # increased if visited by a defensive role (e.g. sentinel grants an effective immunity of 2)
            self.abilitiesRemaining = self.role.abilitiesRemaining
            self.winConditionMet = self.role.winConditionMet
        except AttributeError:
            raise RuntimeError("You might be missing parenthesis after a role.")
        if initializing:
            self.suspiciousToAdmin = self.role.suspiciousToAdmin
            self.revealedRole = str(role)
            return
        oldRoleSuspicious = self.suspiciousToAdmin
        if self.suspiciousToAdmin == oldRoleSuspicious: 
            self.suspiciousToAdmin = self.role.suspiciousToAdmin
        oldRevealedRole = self.revealedRole
        if self.revealedRole == oldRevealedRole:
            self.revealedRole = str(role)
        self.role.result(f"You were converted to {self.role.roleName}.")
        


    def parseInput(self, target:list):
        """Sets this user's target(s) for this phase.
        
        Args:
            target (list): The desired target(s).
        
        Returns: None

        Raises:
            ValueError if target is invalid.
            """
        self.role.submitAction(target)

    def setLastNote(self, newNote:str) -> None:
        """Sets the player's last note, to be announced when they're kicked
        (assuming they're not corrupted).
        
        Args:
            newNote (str): The new last note.
            
        Returns: None"""
        if newNote == '':
            self.lastNote = None
            return
        self.lastNote = newNote
    
    def setPin(self, newPin:str) -> None:
        """Sets the player's pin, to be anonymously announced when they kick someone.
        
        Args:
            newPin (str): The new pin.
            
        Returns: None"""
        if newPin == '':
            self.pin = None
            return
        self.pin = newPin

    def act(self):
        """"""
        if self.kickedByTrial == True:
            self.role.result("You were kicked by trial.")
            self.role.result("Your action failed to complete.")
            return
        if self.roleblocked == True:
            if not self.faction == "Network Moderator":
                self.role.result("Another user prevented your action from being completed. You were roleblocked.")
            self.role.result("Your action failed to complete.")
            return
        actingOn = [self.target]
        for target in actingOn:
            self.target = target
            if self.deflecting and self.target[0].deflecting:
                if self.faction != "Network Moderator":
                    self.role.result("You created an infinite loop. Your action was terminated.")
                self.role.result("Your action failed to complete.")
                continue
            self.role.act()

    def prepare(self): # run before processing begins, basically initializes everything
        self.deflecting = False
        self.redirectingTo = []
        self.visitorList = []
        self.investigatorList = []
        self.attackerList = []
        self.protectorList = []
        self.kickedCauses = []
        self.redirectingTo = []
        self.roleblocked = False
        self.effectiveImmunityLevel = self.naturalImmunityLevel
        #self.kickString = roles.kickedCauses[self.revealedRole]
        self.role.prepare()

    def onVisit(self, visitor, visitType="", redirected=False): # runs when this role is visited
        if self.deflecting == True:
            visitor.onVisit(visitor, visitType, redirected=False)
            return
        if redirected == False and self.redirectingTo != []:
            for target in self.redirectingTo:
                target.onVisit(visitor, visitType, redirected=True)
                visitor.target = target
                return
        self.visitorList.append(visitor)
        if self.infectionStage != None and visitor.infectionStage == None:
            visitor.infectionStage = 0
        if self.infectionStage == None and visitor.infectionStage != None:
            self.infectionStage = 0
        if 'investigate' in visitType:
            self.investigatorList.append(visitor)
        if 'attack' in visitType:
            self.attackerList.append(visitor)
        if 'protect' in visitType:
            self.protectorList.append(visitor)
        self.role.onVisit(visitor, visitType)

    def kick(self, kickStrength:int, kickedCause:str, kicker=None, corruption=False, pin=None, result=True) -> bool:
        if self.deflecting == True:
            kicker.kick(kickStrength, kickedCause, kicker, corruption, pin, result)
            return
        self.attackerList.append(kicker)
        self.role.onKickAttempt(kicker)
        if kickStrength > self.effectiveImmunityLevel: # kick successful
            self.isIngame = False
            self.kickedCauses.append(kickedCause)
            if kicker != None and result == True:
                kicker.role.result("You successfully kicked your target.")
            self.role.results.append("You have been kicked.")
            self.kickedThisPhase = True
            self.kickers.append(kicker)
            if corruption:
                self.isCorrupted = True
            if pin != None:
                self.pins.append(pin)
            return True
        else:
            if kicker != None and result == True:
                if kicker.faction != "Network Moderator":
                    kicker.role.result("Your target was immune and couldn't be kicked.")
                kicker.role.result("Your action failed to complete.")
            self.role.result("Someone tried to kick you but you were immune.")
            return False
        
    def getPrivateResults(self):
        results = ""
        if self.voting != []:
            votedPlayers = []
            for player in self.voting:
                votedPlayers.append(str(player))
            self.role.result(f"You accused: {', '.join(votedPlayers)}.")
        if len(self.role.results) == 0:
            self.role.results.append("No results.")
        results += f"Results for {self}:\n"
        for result in self.role.results:
            results += f"- {result}\n"
        return results

    def getPublicResults(self):
        results = ""
        if self.reinvitedThisPhase:
            results += f"- **{self}** was reinvited to the server.\n"
            return results
        if self.kickedThisPhase == False:
            return results
        if self.isCorrupted == True:
            self.revealedRole = 'unknown'
        if self.kickedByTrial == True:
            accusers = []
            for player in self.voters:
                accusers.append(str(player))
            results += f"- The server has voted to kick **{self}**. {self.pronouns[2].capitalize()} role was **{self.revealedRole}**.\n"
            results += f"    - Accusers: {', '.join(accusers)}\n"
        elif len(self.kickedCauses) == 1:
            results += f"- **{self}** was {self.kickedCauses[0]}. {self.pronouns[2].capitalize()} role was **{self.revealedRole}**.\n"
        elif len(self.kickedCauses) == 2:
            results += f"- **{self}** was brutally banned. {self.pronouns[2].capitalize()} role was **{self.revealedRole}**.\n"
            results += f"    - {self.pronouns[0].capitalize()} was {self.kickedCauses[0]}. {self.pronouns[0].capitalize()} was also {self.kickedCauses[1]}.\n"
        elif len(self.kickedCauses) == 3:
            results += f"- **{self}** was utterly demolished. {self.pronouns[2].capitalize()} role was **{self.revealedRole}**.\n"
            results += f"    - {self.pronouns[0].capitalize()} was {self.kickedCauses[0]}. {self.pronouns[0].capitalize()} was also {self.kickedCauses[1]}. {self.pronouns[0].capitalize()} was also {self.kickedCauses[2]}.\n"
        elif len(self.kickedCauses) >= 4:
            results += f"- **{self}** was the victim of a massive conspiracy. {self.pronouns[2].capitalize()} role was **{self.revealedRole}**.\n"
            pendingMessage = f"    - {self.pronouns[0].capitalize()} was {self.kickedCauses[0]}. "
            for kickCause in self.kickedCauses[1:]:
                pendingMessage = pendingMessage + f"{self.pronouns[0].capitalize()} was also {kickCause}. "
            results += pendingMessage
        if self.lastNote != None and self.isCorrupted == False:
            results += f"    - A last note was found on {self.pronouns[2]} account:\n"
            results += f"```\n{self.lastNote}```\n"
        for pin in self.pins:
            results += f"    - A pin was attached:\n"
            results += f"```\n{pin}```\n"
        return results

    def finalize(self):
        if self.game.phase == self.bombDetonationPhase:
            self.kick(3, "detonated by a Bomberator", None, corruption=True)
            for user in self.visitorList:
                user.kick(3, "detonated by a Bomberator", None, corruption=True)
        if self.infectionStage != None:
            if self.infectionStage == 0:
                self.infectionStage = self.infectionStage + 1
            elif self.infectionStage == 1:
                self.role.result(f"You discovered a virus on your account. The payload will activate at the end of Phase {self.game.phase+1} if no action is taken.")
                self.infectionStage = self.infectionStage + 1
            elif self.infectionStage == 2:
                self.kick(3, "critically infected by a Virus", None, corruption=True)
                for user in self.visitorList:
                    user.kick(3, "critically infected by a Virus", None, corruption=True)

    def endOfPhase(self):
        self.role.endOfPhase()
    def cleanup(self):
        self.effectiveImmunityLevel = self.naturalImmunityLevel
        self.roleblocked = False
        self.target = None
        self.kickedThisPhase = False
        self.role.cleanup()
        self.voters = []
        self.voting = []

    def vote(self, target):
        """
        Vote against a target.
        
        Args:
            target: The user to vote against.
       
        Raises:
            InvalidInput: If voting is not allowed in the current phase."""
        if self.game.phase == 1:
            raise InvalidInput("Voting on Phase 1 is not allowed.")
        if target in self.voting:
            # unvote
            self.voting.remove(target)
            target.voters.remove(self)
            return
        self.voting.append(target)
        target.voters.append(self)
