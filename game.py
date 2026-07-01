"""Module containing logic for how games run.
Controls users.py, but also utilizes roles.py.
"""

from queue import PriorityQueue
from users import *
from roles import InvalidInput
import roles


class Game():
    """A game of MSDB.
    """
    def __init__(self, name:str="MSDB"):
        self.name = name
        self.playerList = []
        self.ingamePlayerList = self.playerList
        self.phase = 1
        self.lastKickPhase = 0
        self.gameOver = None
        self.gameStarted = False
    
    def startGame(self):
        if self.gameStarted:
            raise RuntimeError("Game is already started.")
        raise NotImplementedError

    def addPlayer(self, 
                  role:roles.Role=roles.UndefinedRole(), 
                  name:str="Player", 
                  pronouns:list=["they", "them", "their"]):
        """Add a new player to the game.

        Args:
            role (Role): The role of the player. Remember the ()!
            name (str): The player's name.
            pronouns (list): The player's pronouns. Example: ["they", "them", "their"]

        Returns: None

        Raises:
            roles.InvalidInput if a unique role already exists.
        """
        newPlayer = Player(number=len(self.playerList), 
                           role=role, 
                           name=name, 
                           pronouns=pronouns, 
                           game=self)
        if newPlayer.role.unique:
            for player in self.playerList:
                if player.role.roleName == newPlayer.role.roleName:
                    raise InvalidInput(f"Unique role already exists: {role}.")
        self.playerList.append(newPlayer)
        self.playerList[len(self.playerList)-1].game = self

    def endPhase(self):
        """Ends the current phase of the game.

        Args: None

        Returns: None

        Raises: 
            RuntimeError if game is already over.
        """
        if self.gameOver:
            raise RuntimeError("Cannot end the phase of a concluded game.")
        print(f"=====STARTING PHASE {self.phase} PROCESSING=====")

        # check to see if anyone has a majority of votes against them
        if len(self.ingamePlayerList) > 1: # the following code crashes if only 1 player is in the game. this skips if thats the case
            self.votingMajority = round(len(self.ingamePlayerList)/2)
            self.ingamePlayerListSorted = sorted(self.ingamePlayerList, key=lambda player: len(player.voters), reverse=True)
            if len(self.ingamePlayerListSorted[0].voters) > len(self.ingamePlayerListSorted[1].voters): # if there's not a tie for 1st
                if len(self.ingamePlayerListSorted[0].voters) > self.votingMajority: # if they've got more votes than a majority
                    # KICK THEM!!
                    self.ingamePlayerListSorted[0].roleblocked = True
                    self.ingamePlayerListSorted[0].isIngame = False
                    self.ingamePlayerListSorted[0].kickedThisPhase = True
                    self.ingamePlayerListSorted[0].kickedByTrial = True

        # have each player perform pre-phase work
        # this needs to be before the list is sorted by priority
        # because this is when roles with multiple priorities (e.g. ping pong) will determine what prio they have
        for player in self.ingamePlayerList:
            player.results = []
            player.publicResults = []
            player.prepare()

        # make a priority queue of players that is sorted by priority, and doesn't include results with None priority
        self.playerQueue = PriorityQueue()
        for player in self.ingamePlayerList:
            if player.priority != None and player.target != None:
                self.playerQueue.put(player)

        # have each player perform their actions
        while self.playerQueue.qsize() > 0: # at risk of being unreliable due to race conditions
            self.playerQueue.get(timeout=10).act() # process the next player

        for player in self.playerList:
            player.finalize()

        # run each player's final processing
        # needs to be before results because some roles use this to post "You have x abilities remaining" results
        for player in self.playerList:
            player.endOfPhase()

        

        # print each player's (private) results
        for player in self.playerList:
            print(player.getPrivateResults(), end="")

        # print each player's public results if they have any
        print("Public results:")
        for player in self.playerList:
            print(player.getPublicResults(), end="")
        print("EOF")

        for player in self.playerList:
            player.cleanup()

        # reupdate all internal variables
        ingamePlayerListCopy = self.ingamePlayerList
        self.ingamePlayerList = []
        for player in self.playerList:
            if player.isIngame:
                self.ingamePlayerList.append(player)
        if self.ingamePlayerList != ingamePlayerListCopy:
            self.lastKickPhase = self.phase

        # check to see if any faction won
        self.gameOver = self.checkForGameEnd()

        if self.gameOver != None:
            print(self.getGameState())
            print(f"=====GAME OVER=====")
        
        print(f"=====PHASE {self.phase} PROCESSING COMPLETE=====")
        self.phase = self.phase + 1

    def checkForGameEnd(self) -> str:
        """Checks to see if anyone's won. Returns a string if the game is over, returns None otherwise.
        """
        if self.phase == 4:
            for player in self.ingamePlayerList:
                if player.role.roleName == "Nuker":
                    self.gameOver = True
                    return "The Nuker survived to the end of the fourth phase. **Nuker Wins!**"
                    
        if len(self.ingamePlayerList) == 0:
            return "The server has been destroyed. **The game has ended in a draw.**"
        if all((player.infectionStage != None or player.role.roleName == "Virus") for player in self.ingamePlayerList):
            return "All users are infected. **Virus wins!**"
        if self.lastKickPhase + 3 == self.phase:
            return "No users have been kicked in 3 phases. **The game has ended in a draw.**"
        aliveFactions = []
        for user in self.ingamePlayerList:
            if user.faction != "Neutral":
                aliveFactions.append(user.faction)
        if len(set(aliveFactions)) >= 2:
            return None
        if len(set(aliveFactions)) == 0:
            return "All non-neutral roles have been kicked. **Game over!**"
        if len(set(aliveFactions)) == 1:
            winningTeam = aliveFactions[0]
            if winningTeam == "Network Moderator":
                return "The Network Moderators succesfully secured the server. **Network Moderators win!**"
            elif winningTeam == "Data Breacher":
                return "The Data Breachers have gained control over the server. **Data Breachers win!**"
            elif winningTeam == "Corrupted Moderator":
                return "The Corrupted Moderator took control of the server. **Corrupted Moderator wins!**" 
            elif winningTeam == "Virus":
                return "The Virus took control of the server. **Virus wins!**"
            elif winningTeam == "Botnet":
                return "The Botnet took control of the server. **Botnet wins!**"
            elif winningTeam == "Little Timmy":
                return "Little Timmy took control of the server. **Little Timmy wins!**"
            
    def getGameState(self) -> str:
        """Returns a string representation of the current game state.
        """
        gameState = f"Game Name: {self.name}\n"
        gameState += f"Game Status: {self.gameOver if self.gameOver else 'In Progress'}\n"
        gameState += f"Phase: {self.phase}\n"
        for player in self.playerList:
            gameState += f"Player {player.number}: {player.name} ({player.role.roleName}). {player.kickedCauses if player.kickedCauses else 'Ingame.'} {'Infection stage: ' + str(player.infectionStage) if player.infectionStage else 'Not infected'}\n"
        return gameState
